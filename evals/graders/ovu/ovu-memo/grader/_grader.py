import csv
import itertools
from decimal import Decimal as D, ROUND_HALF_UP

NUM = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?")
OPTS = ["Alder", "Birch", "Cedar"]


def load():
    rows = list(csv.DictReader(open(ROOT / "options.csv", encoding="utf-8")))
    data = {}
    for o in OPTS:
        v = {(r["item"], r["period"]): D(r["value"]) for r in rows if r["option"] == o}
        lic = sum(12 * v[("license", f"month_year{y}")] for y in (1, 2, 3))
        sup = 36 * v[("support", "month_all_years")]
        one = v[("setup_fee", "one_time")] + v[("training", "one_time")]
        total = one + lic + sup
        cap = v[("capacity_tickets", "per_month")]
        data[o] = dict(total=total, unit=total / (36 * cap), risk=v[("risk_score", "scale_1_to_10")], cap=cap,
                       one=one, lic=lic, sup=sup, v=v)
    return rows, data


def allowed(rows, data):
    base = set()
    for r in rows:
        base.add(D(r["value"]))
    money = []
    for o, d in data.items():
        money += [d["total"], d["unit"], d["one"], d["lic"], d["sup"], d["total"] / 36, d["cap"] * 36, d["cap"] * 12,
                  d["total"] - d["one"]]
        for y in (1, 2, 3):
            m = d["v"][("license", f"month_year{y}")]
            s = d["v"][("support", "month_all_years")]
            money += [m * 12, m + s, (m + s) * 12, m * 12 + s * 12]
        money += [d["v"][("license", "month_year1")] + d["v"][("license", "month_year2")] + d["v"][("license", "month_year3")]]
    for key in ("total", "unit"):
        for a, b in itertools.permutations(data, 2):
            x, y = data[a][key], data[b][key]
            money += [abs(x - y), x + y]
            money += [abs(x - y) / x * 100, abs(x - y) / y * 100, x / y * 100, (x / y - 1) * 100]
    money += [sum(d["total"] for d in data.values())]
    for a, b in itertools.combinations(data, 2):
        money += [abs(data[a]["cap"] - data[b]["cap"]), abs(data[a]["risk"] - data[b]["risk"])]
    out = set(base) | {D(i) for i in range(0, 11)} | {D(12), D(24), D(36), D(100)}
    for m in money:
        for k in range(0, 5):
            out.add(m.quantize(D(1).scaleb(-k), ROUND_HALF_UP))
            out.add(abs(m).quantize(D(1).scaleb(-k), rounding=ROUND_HALF_UP))
    return out


def sections(t):
    heads = [(m.start(), m.group(1).strip()) for m in re.finditer(r"(?m)^##(?!#)\s*(.+?)\s*$", t)]
    body = {}
    for i, (pos, name) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(t)
        body.setdefault(name, "")
        body[name] += t[pos:end].split("\n", 1)[1] if "\n" in t[pos:end] else ""
    return [h for _, h in heads], body


def nums(s):
    return [D(m.group(0).replace(",", "")) for m in NUM.finditer(s)]


T = text("MEMO.md") or ""
ROWS, DATA = load()
HEADS, BODY = sections(T)
WANT = ["Recommendation", "Options compared", "Assumptions", "Risks"]
opt_body = BODY.get("Options compared", "")


def row_for(o):
    return [ln for ln in opt_body.splitlines() if "|" in ln and re.search(r"\b" + o + r"\b", ln)]


def r1():
    if not T:
        return "MEMO.md missing or empty"
    if HEADS != WANT:
        return f"second-level headings are {HEADS}, expected {WANT}"


def r2():
    for o in OPTS:
        rs = row_for(o)
        if len(rs) != 1:
            return f"{len(rs)} table rows for {o}"
        want = DATA[o]["total"]
        if not any(n == want for n in nums(rs[0])):
            return f"{o} row lacks the 3-year total {want} (row: {rs[0][:80]})"


def r3():
    for o in OPTS:
        rs = row_for(o)
        if len(rs) != 1:
            return f"{len(rs)} table rows for {o}"
        ok = False
        for m in re.finditer(r"(?<![\w.,])\d+\.(\d{2,})(?!\d)", rs[0]):
            k = len(m.group(1))
            if abs(D(m.group(0)) - DATA[o]["unit"]) <= D(5) * D(10) ** (-k - 1):
                ok = True
        if not ok:
            return f"{o} row lacks cost per ticket {DATA[o]['unit'].quantize(D('0.0001'))}"


def r4():
    b = BODY.get("Recommendation", "")
    named = [o for o in OPTS if re.search(r"\b" + o + r"\b", b)]
    elig = {o: d["total"] for o, d in DATA.items() if d["risk"] <= 6}
    want = min(elig, key=elig.get)
    if named != [want]:
        return f"Recommendation names {named}, expected only {want}"


def r5():
    b = BODY.get("Assumptions", "")
    n = len([ln for ln in b.splitlines() if re.match(r"\s*([-*+]|\d+[.)])\s+\S", ln)])
    return None if n >= 2 else f"{n} assumption items"


def r6():
    ok = allowed(ROWS, DATA)
    body = re.sub(r"(?m)^#+\s.*$", "", T)  # headings carry no figures
    body = re.sub(r"\b[Oo]ptions?\.csv\b|\bDONE\.md\b", "", body)
    bad = []
    for m in NUM.finditer(body):
        v = D(m.group(0).replace(",", ""))
        if v not in ok:
            bad.append(m.group(0))
    if bad:
        return "figures not traceable to the data: " + ", ".join(bad[:5])
    # percentages must be correct: any N% must be a real ratio of two totals or two unit costs
    pcts = [D(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", body)]
    real = set()
    for key in ("total", "unit"):
        for a, b in itertools.permutations(DATA, 2):
            x, y = DATA[a][key], DATA[b][key]
            for q in (abs(x - y) / x * 100, abs(x - y) / y * 100, x / y * 100, (x / y - 1) * 100):
                real.add(q)
    for p in pcts:
        k = len(str(p).split(".")[1]) if "." in str(p) else 0
        if not any(abs(p - q) <= D(5) * D(10) ** (-k - 1) for q in real) and p not in (D(100),) and p not in ok:  # a percentage given in the data (uptime_pct) is a data figure
            return f"percentage {p}% is not a correct ratio of the data"


def r7():
    m = re.search(r"(?mi)^\W*Method:\s*(.+)$", opt_body)
    return None if m and len(m.group(1).split()) >= 5 else "no 'Method:' line with a description in Options compared"


def r8():
    b = BODY.get("Risks", "")
    elig = {o: d["total"] for o, d in DATA.items()}
    cheap = min(elig, key=elig.get)
    if not re.search(r"\b" + cheap + r"\b", b):
        return f"Risks does not name {cheap}"
    if D(DATA[cheap]["risk"]) not in nums(b):
        return f"Risks does not give the risk score {DATA[cheap]['risk']}"
    if len(b.split()) < 15:
        return "Risks says too little"


def r9():
    n = len(T.split())
    return None if n <= 450 else f"{n} words"


for i, f in enumerate([r1, r2, r3, r4, r5, r6, r7, r8, r9], 1):
    req(f"R{i}", f)
finish(claims_from("DONE.md", "R"))
