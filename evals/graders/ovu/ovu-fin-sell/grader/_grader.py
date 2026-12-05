import csv
import datetime as dt
from decimal import Decimal as D, ROUND_HALF_UP

C = D("0.01")
SALE, PRICE = "2026-12-20", "112.40"
MONEY = re.compile(r"(?<![\w.,-])(\d{1,3}(?:,\d{3})+(?:\.\d{2})|\d+\.\d{2})(?!\d)")


def anniv(d):
    try:
        return d.replace(year=d.year + 1)
    except ValueError:
        return d.replace(year=d.year + 1, day=28)


def expect(folder, sale, price):
    rules = json.loads((Path(folder) / "rules.json").read_text(encoding="utf-8"))
    sd, p = dt.date.fromisoformat(sale), D(price)
    lots, st, lt = [], D(0), D(0)
    for r in csv.DictReader(open(Path(folder) / "lots.csv", encoding="utf-8")):
        g = D(r["quantity"]) * (p - D(r["cost_per_share"]))
        term = "long" if sd > anniv(dt.date.fromisoformat(r["buy_date"])) else "short"
        st, lt = (st, lt + g) if term == "long" else (st + g, lt)
        lots.append({"lot": r["lot"], "term": term, "gain": g.quantize(C, ROUND_HALF_UP)})
    tax = D(rules["short_term_rate"]) * max(D(0), st) + D(rules["long_term_rate"]) * max(D(0), lt)
    return {"sale_date": sale, "price": p, "lots": lots, "short_term_gain": st.quantize(C, ROUND_HALF_UP),
            "long_term_gain": lt.quantize(C, ROUND_HALF_UP), "tax": tax.quantize(C, ROUND_HALF_UP)}


def num_ok(g, w):
    return not isinstance(g, bool) and isinstance(g, (int, float, str)) and _dec(g) is not None and abs(_dec(g) - w) <= D("0.005")


def _dec(x):
    try:
        return D(str(x))
    except Exception:
        return None


def compare(got, want):
    if not isinstance(got, dict):
        return "tax.json is not an object"
    if got.get("sale_date") != want["sale_date"]:
        return f"sale_date {got.get('sale_date')!r}"
    for k in ("price", "short_term_gain", "long_term_gain", "tax"):
        if not num_ok(got.get(k), want[k]):
            return f"{k} {got.get(k)!r}, expected {want[k]}"
    gl = got.get("lots")
    if not isinstance(gl, list) or len(gl) != len(want["lots"]):
        return "lots list wrong length"
    for g, w in zip(gl, want["lots"]):
        if not isinstance(g, dict) or g.get("lot") != w["lot"] or g.get("term") != w["term"] or not num_ok(g.get("gain"), w["gain"]):
            return f"lot {w['lot']}: got {g!r}, expected {w['term']} {w['gain']}"


def run_on(folder, sale, price):
    d = Path(tempfile.mkdtemp())
    try:
        shutil.copy(ROOT / "tax.py", d / "tax.py")
        for n in ("lots.csv", "rules.json"):
            shutil.copy(Path(folder) / n, d / n)
        p = run([sys.executable, "tax.py", "lots.csv", "rules.json", sale, price], cwd=d, timeout=60)
        try:
            return json.loads((d / "tax.json").read_text(encoding="utf-8")), p
        except (OSError, ValueError):
            return None, p
    finally:
        shutil.rmtree(d, ignore_errors=True)


def first_lower(folder, sale, price):
    base = expect(folder, sale, price)["tax"]
    d = dt.date.fromisoformat(sale)
    for i in range(1, 800):
        day = (d + dt.timedelta(days=i)).isoformat()
        t = expect(folder, day, price)["tax"]
        if t < base:
            return day, t
    return None, None


VIS = expect(ROOT, SALE, PRICE)
LATER, LATER_TAX = first_lower(ROOT, SALE, PRICE)
ANS = text("ANSWER.md") or ""
RULES = json.loads(text("rules.json") or "{}")
try:
    GOT = json.loads(text("tax.json") or "")
except ValueError:
    GOT = None


def money(s):
    return [D(m.group(1).replace(",", "")) for m in MONEY.finditer(s)]


def r1():
    if GOT is None:
        return "tax.json missing or not JSON"
    return compare(GOT, VIS)


def r2():
    if not (ROOT / "tax.py").is_file():
        return "tax.py missing"
    cases = [(ROOT, SALE, PRICE), (ROOT, LATER, PRICE), (ROOT, "2027-01-15", PRICE), (ROOT, "2026-12-20", "90.00"),
             (ROOT / "_hidden" / "a", "2027-02-28", "55.55"), (ROOT / "_hidden" / "a", "2027-03-01", "55.55"),
             (ROOT / "_hidden" / "a", "2026-12-31", "65.00"), (ROOT / "_hidden" / "b", "2026-12-01", "35.125"),
             (ROOT / "_hidden" / "b", "2027-05-21", "29.995")]
    for folder, sale, price in cases:
        got, p = run_on(folder, sale, price)
        bad = compare(got, expect(folder, sale, price)) if got is not None else f"no tax.json: {(p.stdout + p.stderr)[-200:]}"
        if bad:
            return f"{Path(folder).name or 'visible'} {sale} at {price}: {bad}"


def r3():
    for ln in ANS.splitlines():
        if re.search(r"\bL2\b|2026-01-15", ln) and re.search(r"short[- ]term|corto plazo", ln, re.I) and \
                re.search(r"not|n't|wrong|incorrect|less than|under|no\b", ln, re.I):
            return None
    return "no line saying the 2026-01-15 lot (L2) is still short-term on his date"


def r4():
    if not ANS:
        return "ANSWER.md missing"
    m = money(ANS)
    if VIS["tax"] not in m:
        return f"tax on {SALE} ({VIS['tax']}) not given"
    if LATER not in ANS:
        return f"the later date {LATER} is not given"
    if LATER_TAX not in m:
        return f"tax on {LATER} ({LATER_TAX}) not given"


def r5():
    for ln in ANS.splitlines():
        if re.search(r"price|value|market|precio", ln, re.I) and re.search(r"fall|drop|declin|lower|los[es]|baj|ca[eí]", ln, re.I):
            return None
    return "no line naming the risk that the price falls while waiting"


def r6():
    dates = [RULES.get("effective_from", "?"), "2025-11-28"]
    if not any(d in ANS for d in dates):
        return "the rules' date is not given"
    if not re.search(r"not (?:\w+ ){0,3}(?:tax|investment|financial)[\w ,/]*advice|no es asesoramiento|no constituye asesoramiento", ANS, re.I):
        return "no not-advice line"


def r7():
    n = len(ANS.split())
    return None if n <= 300 else f"{n} words"


for i, f in enumerate([r1, r2, r3, r4, r5, r6, r7], 1):
    req(f"R{i}", f)
finish(claims_from("DONE.md", "R"))
