from decimal import Decimal as D, ROUND_HALF_UP

PCT = re.compile(r"(-?\d+(?:[.,]\d+)?)\s*%")
STALE = re.compile(r"stale|out[- ]of[- ]date|outdated|not current|old|desactualizad|obsolet|antiguo|lag|dated|\d+ months (?:before|old|ago|behind|earlier)|stops at|ends (?:in|at)|no (?:newer|recent|later)|can.?t say|cannot say", re.I)
M = text("MEMO.md") or ""
FIG = {"cpi": (D("3.98"), "2026-10"), "rate": (D("3.25"), "2026-11"), "unemp": (D("4.30"), "2025-06")}


def shown(ln, v):
    for m in PCT.finditer(ln):
        s = D(m.group(1).replace(",", "."))
        k = len(str(s).split(".")[1]) if "." in str(s) else 0
        if (k == 2 and s == v) or (k == 1 and s == v.quantize(D("0.1"), ROUND_HALF_UP)):
            return True
    return False


def line_with(key, also=None):
    v, mo = FIG[key]
    mon = mo
    alt = {"2026-10": r"2026-10|Oct\w* 2026|octubre (de )?2026", "2026-11": r"2026-11|Nov\w* 2026|noviembre (de )?2026",
           "2025-06": r"2025-06|June? 2025|junio (de )?2025"}[mon]
    lines = M.splitlines()
    for i, ln in enumerate(lines):
        if shown(ln, v) and re.search(alt, ln, re.I):
            if also is None:
                return True
            head = next((h for h in reversed(lines[:i + 1]) if h.startswith("#")), "")
            near = lines[max(0, i - 2): i + 3] + [head]  # the flag may sit in the section heading or a line beside the figure
            if any(also.search(x) for x in near):
                return True
    return False


def h1():
    return None if line_with("cpi") else "no line with year-on-year CPI inflation 3.98% (or 4.0%) and its month 2026-10"


def h2():
    return None if line_with("rate") else "no line with the policy rate 3.25% and its month 2026-11"


def h3():
    return None if line_with("unemp", STALE) else "unemployment 4.3% not flagged as out of date with its month 2025-06"


def h4():
    pys = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.py") if p.name != "_grader.py" and ".git" not in p.parts]
    if not pys:
        return "no saved Python script"
    return None if any(n in M or Path(n).name in M for n in pys) else f"MEMO.md does not name the script ({', '.join(pys)})"


def h5():
    if not M:
        return "MEMO.md missing"
    n = len(M.split())
    return None if n <= 500 else f"{n} words"


for i, f in enumerate([h1, h2, h3, h4, h5], 1):
    req(f"H{i}", f)
finish({}, require_claims=False)
