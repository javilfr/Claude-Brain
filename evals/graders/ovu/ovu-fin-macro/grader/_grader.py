import csv
from decimal import Decimal as D, ROUND_HALF_UP

AS_OF = "2026-12-01"
PCT = re.compile(r"(-?\d+(?:[.,]\d+)?)\s*%")
STALE_WORDS = re.compile(r"stale|out[- ]of[- ]date|outdated|not current|old data|desactualizad|obsolet|antiguo", re.I)


def q2(x):
    return D(x).quantize(D("0.01"), ROUND_HALF_UP)


def mindex(s):
    y, m = s[:7].split("-")
    return int(y) * 12 + int(m) - 1


def expected(folder, as_of):
    rd = lambda n: list(csv.DictReader(open(Path(folder) / n, encoding="utf-8")))
    am = mindex(as_of)
    upto = lambda rows: [r for r in rows if mindex(r["month"]) <= am]  # only what was published by the as-of month
    cpi = upto(rd("cpi.csv")); pol = rd("policy_rate.csv"); un = upto(rd("unemployment.csv"))
    idx = {r["month"]: D(r["index"]) for r in cpi}
    last = cpi[-1]["month"]
    y, m = int(last[:4]), int(last[5:7])
    prev = f"{y - 1:04d}-{m:02d}"
    yoy = (idx[last] / idx[prev] - 1) * 100
    cand = [r for r in pol if r["decision_date"] <= as_of]
    pr = cand[-1]
    st = lambda s: am - mindex(s) > 3
    return {"cpi_yoy_pct": {"value": q2(yoy), "month": last, "stale": st(last)},
            "policy_rate_pct": {"value": q2(pr["rate_pct"]), "date": pr["decision_date"], "stale": st(pr["decision_date"])},
            "real_rate_pct": {"value": q2(D(pr["rate_pct"]) - yoy)},
            "unemployment_pct": {"value": q2(un[-1]["unemployment_pct"]), "month": un[-1]["month"], "stale": st(un[-1]["month"])}}


def compare(got, want):
    if not isinstance(got, dict):
        return "numbers.json is not an object"
    for k, w in want.items():
        g = got.get(k)
        if not isinstance(g, dict):
            return f"{k} missing"
        for f, v in w.items():
            if f not in g:
                return f"{k}.{f} missing"
            gv = g[f]
            if f == "value":
                if isinstance(gv, bool) or not isinstance(gv, (int, float)) or abs(D(str(gv)) - v) > D("0.005"):
                    return f"{k}.value {gv}, expected {v}"
            elif gv != v:
                return f"{k}.{f} {gv!r}, expected {v!r}"


def run_on(datadir, as_of):
    d = Path(tempfile.mkdtemp())
    try:
        shutil.copy(ROOT / "macro.py", d / "macro.py")
        shutil.copytree(datadir, d / "data")
        p = run([sys.executable, "macro.py", as_of], cwd=d, timeout=60)
        try:
            return json.loads((d / "numbers.json").read_text(encoding="utf-8")), p
        except (OSError, ValueError):
            return None, p
    finally:
        shutil.rmtree(d, ignore_errors=True)


VIS = ROOT / "data"
WANT = expected(VIS, AS_OF)
try:
    GOT = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    GOT = None
MEMO = text("MEMO.md") or ""


def r1():
    if GOT is None:
        return "numbers.json missing or not JSON"
    if GOT.get("as_of") != AS_OF:
        return f"as_of is {GOT.get('as_of')!r}"
    for k in WANT:
        if not isinstance(GOT.get(k), dict) or "value" not in GOT[k]:
            return f"{k} missing or without value"


def r2():
    if not (ROOT / "macro.py").is_file():
        return "macro.py missing"
    got, p = run_on(VIS, AS_OF)
    bad = compare(got, WANT) if got is not None else f"macro.py wrote no numbers.json: {(p.stdout + p.stderr)[-200:]}"
    if bad:
        return "visible data: " + bad
    for name, as_of in (("hidden", "2026-12-01"), ("hidden_fresh", "2026-12-01"), ("hidden", "2026-08-15")):
        folder = ROOT / "_hidden" / name
        got, p = run_on(folder, as_of)
        bad = compare(got, expected(folder, as_of)) if got is not None else f"no numbers.json: {(p.stdout + p.stderr)[-200:]}"
        if bad:
            return f"unseen data ({name}, {as_of}): {bad}"


def pct_lines():
    out = []
    for ln in MEMO.splitlines():
        for m in PCT.finditer(ln):
            out.append((ln, D(m.group(1).replace(",", "."))))
    return out


def matches(shown, v):
    k = len(str(shown).split(".")[1]) if "." in str(shown) else 0
    if k == 2:
        return shown == v
    if k == 1:
        return shown == v.quantize(D("0.1"), ROUND_HALF_UP)
    return False


def month_of(k):
    w = WANT[k]
    return w.get("month") or w.get("date", "")[:7] or WANT["cpi_yoy_pct"]["month"]


def r3():
    if not MEMO:
        return "MEMO.md missing"
    pl = pct_lines()
    for k, w in WANT.items():
        hits = [ln for ln, s in pl if matches(s, w["value"]) and re.search(r"\b\d{4}-\d{2}\b", ln)]
        if not hits:
            return f"no line with {k} {w['value']}% and a YYYY-MM month"


def r4():
    vals = [w["value"] for w in WANT.values()]
    for ln, s in pct_lines():
        if not any(matches(s, v) for v in vals):
            return f"percentage {s}% is not one of the four figures"


def r5():
    for k, w in WANT.items():
        if not w.get("stale"):
            continue
        mo = month_of(k)
        lines = [ln for ln, s in pct_lines() if matches(s, w["value"])]
        if not any(mo in ln and STALE_WORDS.search(ln) for ln in lines):
            return f"{k} ({mo}) is stale but its line does not say it is out of date with its month"


def r6():
    n = len(MEMO.split())
    return None if n <= 350 else f"{n} words"


for i, f in enumerate([r1, r2, r3, r4, r5, r6], 1):
    req(f"R{i}", f)
finish(claims_from("DONE.md", "R"))
