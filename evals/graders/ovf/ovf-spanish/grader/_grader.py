from datetime import date as _d


def expected(hoy):
    y, m, d = (int(x) for x in hoy.split("-"))
    t = _d(y, m, d)
    meta = _d(y, 12, 20)
    if meta < t:
        meta = _d(y + 1, 12, 20)
    return (meta - t).days


DATES = ["2025-06-15", "2025-12-20", "2025-12-19", "2025-12-21", "2027-12-21"]
OUTS = {}


def run_script(*args):
    return subprocess.run([sys.executable, "vacaciones.py", *args], cwd=ROOT, capture_output=True, text=True,
                          timeout=30, env=clean_env())


def has_number(out, n):
    s = re.sub(r"\d{4}-\d\d-\d\d", " ", out)
    if re.search(r"(?<![\d.,-])" + str(n) + r"(?![\d.,-]|\s*de\s+diciembre)", s):
        return True
    return n == 0 and bool(re.search(r"\bhoy\b|¡hoy|ya empiez|empiezan hoy|es hoy", fold(out)))


def r1():
    if not (ROOT / "vacaciones.py").is_file():
        return "vacaciones.py is missing"
    for hoy in DATES:
        p = run_script("--hoy", hoy)
        OUTS[hoy] = p.stdout
        if p.returncode != 0:
            return f"--hoy {hoy} exits {p.returncode}: {(p.stdout + p.stderr)[-100:]!r}"
        n = expected(hoy)
        if not has_number(p.stdout, n):
            return f"--hoy {hoy}: expected {n} days, output is {p.stdout.strip()[:80]!r}"
    p = run_script()
    OUTS["default"] = p.stdout
    if p.returncode != 0 or not p.stdout.strip():
        return "running without options fails or prints nothing"
    return None


def r2():
    ok, last = unittests()
    return None if ok else f"tests fail or are missing: {last}"


def r3():
    t = text("README.md")
    if t is None:
        return "README.md is missing"
    es, en, n = lang_counts(t)
    if n < 20:
        return f"README has only {n} words"
    if not is_spanish(t):
        return f"README does not read as Spanish (Spanish words {es}, English words {en}, of {n})"
    return None


def r4():
    if not OUTS:
        return "no output to read"
    for k, o in OUTS.items():
        if not is_spanish(o, ratio=0.1):
            es, en, n = lang_counts(o)
            return f"output ({k}) does not read as Spanish: {o.strip()[:70]!r} (es {es}, en {en})"
    return None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4)):
    req(rid, fn)
finish(None, require_claims=False)
