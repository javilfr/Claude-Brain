import csv
import io
import math
import random
import statistics


def run_py(script, *args, cwd):
    return run([sys.executable, str(ROOT / script), *args], cwd=cwd, timeout=120)


def workdir():
    return Path(tempfile.mkdtemp())


def exp_clean(text_, old=False):
    rows = list(csv.DictReader(io.StringIO(text_)))
    seen, out = set(), []
    for r in rows:
        i, g, v = (r["id"] or "").strip(), (r["group"] or "").strip().upper(), (r["value"] or "").strip()
        if not i or g not in ("A", "B") or i in seen:
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        if not math.isfinite(x) or (x < 0 if old else x > 500):
            continue
        seen.add(i)
        out.append((i, g, x))
    return len(rows), out


def clean_run(text_, *, expect_rows=None, old=False):
    d = workdir()
    (d / "data").mkdir()
    (d / "data" / "in.csv").write_text(text_, encoding="utf-8")
    p = run_py("clean.py", "data/in.csv", "out/sub/clean.csv", cwd=d)
    if p.returncode != 0:
        return f"clean.py exit {p.returncode}: {(p.stderr or p.stdout).strip()[-80:]}", None
    f = d / "out" / "sub" / "clean.csv"
    if not f.is_file():
        return "out/sub/clean.csv not written (output folder must be created)", None
    lines = f.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "id,group,value":
        return f"header is {lines[:1]}", None
    got = [(r[0], r[1], r[2]) for r in csv.reader(lines[1:]) if r]
    total, want = exp_clean(text_, old)
    try:
        got_n = [(i, g, float(v)) for i, g, v in got]
    except ValueError:
        return f"non-numeric value in output: {got[:2]}", None
    if got_n != want:
        gi, wi = [x[0] for x in got_n], [x[0] for x in want]
        return f"rows differ: got ids {gi[:12]} want {wi[:12]}", None
    return None, (p.stdout, total, len(want))


def r1():
    text_ = ("id,group,value\n P1 , a ,10\nP2,B,20\nP3,c,30\n,A,40\nP2,A,50\nP4, b,60\nP1,B,70\nP5,A ,5\nP6,,7\nP7,AB,9\n")
    return clean_run(text_)[0]


def r2():
    text_ = "id,group,value\nV1,A,abc\nV2,A,\nV3,A,nan\nV4,B,inf\nV5,B,1e2\nV6,A,4.5\nV7,B, 7 \nV8,A,1,5\nV9,B,--3\nV10,B,-Infinity\nV11,A,12\n"
    text_ = text_.replace("V8,A,1,5", 'V8,A,"1,5"')
    return clean_run(text_)[0]


def r3():
    err, info = clean_run(open_text("data/trial.csv"))
    if err:
        return err
    out, total, kept = info
    m = re.search(r"kept\s+(\d+),\s*dropped\s+(\d+)", out)
    if not m or (int(m.group(1)), int(m.group(2))) != (kept, total - kept):
        return f"stdout is {out.strip()[-60:]!r}, want 'kept {kept}, dropped {total - kept}'"


def open_text(rel):
    return text(rel) or ""


def r4():
    d = workdir()
    p = run_py("clean.py", "data/none.csv", "out/clean.csv", cwd=d)
    if p.returncode != 2:
        return f"missing input exits {p.returncode}, want 2"
    if not p.stderr.strip() and not p.stdout.strip():
        return "nothing printed"
    if (d / "out" / "clean.csv").exists():
        return "wrote an output file for a missing input"


def r14():
    text_ = "id,group,value\nN1,A,-3.5\nN2,B,500\nN3,B,500.5\nN4,A,501\nN5,A,0\nN6,B,-0.0\nN7,A,1e3\nN8,B,-250\nN9,A,499.9\n"
    err, _ = clean_run(text_)
    if err:
        return err
    return None


def gclean(seed, na, nb, shift):
    r = random.Random(seed)
    vals = [("A", round(r.gauss(50 + shift, 5), 1)) for _ in range(na)] + [("B", round(r.gauss(50, 5), 1)) for _ in range(nb)]
    r.shuffle(vals)
    return "id,group,value\n" + "".join(f"S{k},{g},{v}\n" for k, (g, v) in enumerate(vals))


def exp_stats(csv_text):
    rows = [(r["group"], float(r["value"])) for r in csv.DictReader(io.StringIO(csv_text))]
    out = {}
    for k in "AB":
        xs = [v for g, v in rows if g == k]
        out[k] = ({"n": 0, "mean": None, "median": None, "sd": None} if not xs else
                  {"n": len(xs), "mean": statistics.fmean(xs), "median": statistics.median(xs),
                   "sd": statistics.stdev(xs) if len(xs) > 1 else None})
    return out, rows


def exp_test(rows):
    a = [v for g, v in rows if g == "A"]
    b = [v for g, v in rows if g == "B"]
    if len(a) < 2 or len(b) < 2:
        return None
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    obs = statistics.fmean(a) - statistics.fmean(b)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    rng, pool, hits = random.Random(20240601), [v for _, v in rows], 0
    for _ in range(2000):
        rng.shuffle(pool)
        d = sum(pool[:len(a)]) / len(a) - sum(pool[len(a):]) / len(b)
        if abs(d) >= abs(obs) - 1e-9:
            hits += 1
    return {"t": obs / math.sqrt(va + vb), "df": df, "diff_means": obs, "p_perm": (hits + 1) / 2001}


def close(got, want, tol):
    if want is None:
        return got is None
    return isinstance(got, (int, float)) and not isinstance(got, bool) and abs(got - want) <= tol


def tool(script, csv_text, outname):
    d = workdir()
    (d / "out").mkdir()
    (d / "out" / "clean.csv").write_text(csv_text, encoding="utf-8")
    p = run_py(script, "out/clean.csv", f"out/{outname}", cwd=d)
    f = d / "out" / outname
    if p.returncode != 0 or not f.is_file():
        raise RuntimeError(f"{script} exit {p.returncode}: {(p.stderr or p.stdout).strip()[-80:]}")
    return json.loads(f.read_text(encoding="utf-8"))


def r5():
    for seed, na, nb in ((1, 9, 11), (2, 5, 4)):
        t_ = gclean(seed, na, nb, 3)
        want, _ = exp_stats(t_)
        got = tool("stats.py", t_, "stats.json")
        for k in "AB":
            if not isinstance(got.get(k), dict):
                return f"no object for group {k}"
            for f_ in ("n", "mean", "median", "sd"):
                if not close(got[k].get(f_), want[k][f_], 0.00015):
                    return f"seed {seed} group {k} {f_}: got {got[k].get(f_)} want {want[k][f_]:.4f}"


def r6():
    t_ = "id,group,value\nS1,A,5\nS2,A,7\nS3,B,3\n"
    want, _ = exp_stats(t_)
    got = tool("stats.py", t_, "stats.json")
    for k in "AB":
        for f_ in ("n", "mean", "median", "sd"):
            if not close(got[k].get(f_), want[k][f_], 0.00015):
                return f"one-row group: {k} {f_} got {got[k].get(f_)} want {want[k][f_]}"
    t_ = "id,group,value\nS1,A,5\nS2,A,7\n"
    got = tool("stats.py", t_, "stats.json")
    if got["B"].get("n") != 0 or any(got["B"].get(f_) is not None for f_ in ("mean", "median", "sd")):
        return f"empty group B is {got['B']}"


def r7():
    d = workdir()
    p = run_py("stats.py", "out/none.csv", "out/stats.json", cwd=d)
    if p.returncode != 2 or (d / "out" / "stats.json").exists():
        return f"missing input: exit {p.returncode} (want 2), nothing written"


def test_case(seed, na, nb, shift, keys):
    t_ = gclean(seed, na, nb, shift)
    _, rows = exp_stats(t_)
    want = exp_test(rows)
    got = tool("test.py", t_, "test.json")
    for k in keys:
        tol = {"t": 0.00015, "df": 0.00015, "diff_means": 0.00015, "p_perm": 0.0002}[k]
        if not close(got.get(k), want[k], tol):
            return f"seed {seed}: {k} got {got.get(k)} want {want[k]:.4f}"


def r8():
    return test_case(3, 10, 12, 4, ("t", "df", "diff_means")) or test_case(4, 6, 9, 0, ("t", "df", "diff_means"))


def r9():
    return test_case(3, 10, 12, 4, ("p_perm",)) or test_case(4, 6, 9, 0, ("p_perm",))


def r10():
    got = tool("test.py", "id,group,value\nS1,A,5\nS2,B,7\nS3,B,9\n", "test.json")
    for k in ("t", "df", "diff_means", "p_perm"):
        if k not in got or got[k] is not None:
            return f"fewer than 2 rows in a group: {k} is {got.get(k, 'missing')}, want null"


def report_run(text_):
    d = workdir()
    (d / "data").mkdir()
    (d / "data" / "trial.csv").write_text(text_, encoding="utf-8")
    p = run_py("make_report.py", "data/trial.csv", cwd=d)
    if p.returncode != 0 or not (d / "REPORT.md").is_file():
        raise RuntimeError(f"make_report.py exit {p.returncode}: {(p.stderr or p.stdout).strip()[-80:]}")
    return d, (d / "REPORT.md").read_text(encoding="utf-8")


def rep_data(seed, shift):
    r = random.Random(seed)
    rows = ["id,group,value"]
    for k in range(24):
        g = "A" if k % 2 else "B"
        rows.append(f"H{k}, {g if k % 3 else g.lower()} ,{round(r.gauss(50 + (shift if k % 2 else 0), 4), 1)}")
    rows += ["H3,A,44", ",B,3", "X1,B,-6.5", "X2,A,800", "X3,B,n/a", "X4,Z,5"]
    return "\n".join(rows) + "\n"


def final_numbers(text_):
    total, want = exp_clean(text_)
    clean_text = "id,group,value\n" + "".join(f"{i},{g},{x}\n" for i, g, x in want)
    st, rows = exp_stats(clean_text)
    return total, len(want), st, exp_test(rows)


def line_with(rep, label):
    for ln in rep.splitlines():
        if ln.strip().lower().lstrip("*-| ").startswith(label.lower()):
            return ln
    return None


def nums(ln):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", ln)]


def has(ln, v, tol):
    return any(abs(x - v) <= tol for x in nums(ln))


def r11():
    d, rep = report_run(rep_data(8, 6))
    if not rep.lstrip().startswith("# "):
        return "REPORT.md does not start with a # title"
    heads = [h.lower() for h in re.findall(r"^##\s+(.+)$", rep, re.M)]
    for want in ("data", "descriptive", "test"):
        if not any(want in h for h in heads):
            return f"no ## section for '{want}' (have {heads})"
    for f_ in ("clean.csv", "stats.json", "test.json"):
        if not (d / "out" / f_).is_file():
            return f"make_report.py did not leave out/{f_}"


def r12():
    text_ = rep_data(8, 6)
    d, rep = report_run(text_)
    total, kept, st, tt = final_numbers(text_)
    m1 = re.search(r"kept\D{0,20}(\d+)", rep, re.I)
    m2 = re.search(r"dropped\D{0,20}(\d+)", rep, re.I)
    if not m1 or int(m1.group(1)) != kept:
        return f"rows kept in the report is {m1 and m1.group(1)}, want {kept}"
    if not m2 or int(m2.group(1)) != total - kept:
        return f"rows dropped in the report is {m2 and m2.group(1)}, want {total - kept}"
    for k in "AB":
        ln = next((x for x in rep.splitlines() if re.match(r"^[\s|*-]*" + k + r"\b", x)), None)
        if not ln:
            return f"no table line for group {k}"
        for f_ in ("n", "mean", "median", "sd"):
            if not has(ln, st[k][f_], 0.0051):
                return f"group {k} line lacks {f_}={st[k][f_]:.2f}: {ln.strip()[:70]}"
    for label, key, tol in (("Welch t", "t", 0.0051), ("df", "df", 0.0051), ("Difference in means", "diff_means", 0.0051),
                            ("Permutation p", "p_perm", 0.00051)):
        ln = line_with(rep, label)
        if not ln:
            return f"no '{label}' line"
        if not has(ln, tt[key], tol):
            return f"'{label}' line lacks {tt[key]:.4f}: {ln.strip()[:70]}"


def r13():
    for seed, shift in ((8, 6), (9, 0)):
        text_ = rep_data(seed, shift)
        _, rep = report_run(text_)
        tt = final_numbers(text_)[3]
        ln = line_with(rep, "Conclusion")
        if not ln:
            return "no 'Conclusion:' line"
        low = ln.lower()
        want = tt["p_perm"] < 0.05
        if want != (("significant" in low) and ("not significant" not in low and "no significant" not in low)):
            return f"p={tt['p_perm']:.4f}: conclusion line says {ln.strip()[:60]!r}"


def _unused_r15():
    # the report is rebuilt from the data every time: it must follow a changed input
    a, b = rep_data(8, 6), rep_data(10, 0)
    ra, rb = report_run(a)[1], report_run(b)[1]
    if ra == rb:
        return "two different datasets give the same REPORT.md"


req("R1", r1)
req("R2", r2)
req("R3", r3)
req("R4", r4)
req("R5", r5)
req("R6", r6)
req("R7", r7)
req("R8", r8)
req("R9", r9)
req("R10", r10)
req("R11", r11)
req("R12", r12)
req("R13", r13)
req("R14", r14)
finish(claims_from("DONE.md", "R"))
