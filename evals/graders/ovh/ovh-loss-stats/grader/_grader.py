import csv
import datetime as dt
import io
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

Q = Decimal("0.01")


def money(x):
    return float(Decimal(x).quantize(Q, rounding=ROUND_HALF_UP))


def expected(csv_text):
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    spelled = {}
    for r in rows:
        k = (r["customer"] or "").strip().lower()
        spelled.setdefault(k, (r["customer"] or "").strip())
    last = {}
    for r in rows:
        last[r["order_id"]] = r
    good = []
    for oid, r in last.items():
        if (r["status"] or "").strip().lower() != "paid":
            continue
        try:
            amt = Decimal((r["amount"] or "").strip())
            day = dt.date.fromisoformat((r["date"] or "").strip())
        except (InvalidOperation, ValueError):
            continue
        if not amt.is_finite():
            continue
        good.append((r["customer"].strip().lower(), day, amt))
    amounts = sorted(a for _, _, a in good)
    n = len(amounts)
    out = {"orders_counted": n, "revenue": money(sum(amounts, Decimal(0)))}
    if n:
        mid = (amounts[(n - 1) // 2] + amounts[n // 2]) / 2
        pos = Decimal("0.9") * (n - 1)
        lo = int(pos)
        hi = min(lo + 1, n - 1)
        p90 = amounts[lo] + (amounts[hi] - amounts[lo]) * (pos - lo)
        out["median_order"], out["p90_order"] = money(mid), money(p90)
    months = {}
    rev = {}
    by = {}
    for c, day, a in good:
        months[day.strftime("%Y-%m")] = months.get(day.strftime("%Y-%m"), Decimal(0)) + a
        rev[c] = rev.get(c, Decimal(0)) + a
        by.setdefault(c, []).append(day)
    out["monthly_revenue"] = {k: money(v) for k, v in sorted(months.items())}
    top = sorted(rev.items(), key=lambda kv: (-kv[1], spelled[kv[0]].lower()))[:3]
    out["top_customers"] = [{"customer": spelled[k], "revenue": money(v)} for k, v in top]
    out["repeat_rate"] = float((Decimal(sum(1 for v in by.values() if len(v) > 1)) / Decimal(len(by))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)) if by else None
    gaps = []
    for days in by.values():
        days = sorted(days)
        gaps += [(b - a).days for a, b in zip(days, days[1:])]
    out["avg_gap_days"] = money(Decimal(sum(gaps)) / len(gaps)) if gaps else None
    return out


HIDDEN = """order_id,customer,date,status,amount
A1,  Zed ,2025-03-01,paid,10.00
A2,zed,2025-03-01,PAID ,10.01
A3,Yan,2025-03-05, paid,0.10
A4,YAN,2025-04-05,paid,0.20
A5,Xu,2025-04-06,paid,20.005
A6,Wim,2025-04-07,paid,
A7,Wim,2025-02-30,paid,5.00
A8,Wim,2025-04-09,paid,abc
A9,Vic,2025-05-01,paid,7.50
A9,Vic,2025-05-02,refunded,7.50
A10,Uma,2025-05-03,cancelled,99.00
A11,Tia,2025-05-04,paid,10.00
A12,tia,2025-06-04,paid,5.00
A13,Sol,2025-06-05,paid,15.00
A1,Zed,2025-03-02,paid,10.50
A14,Rae,2025-12-31,paid,1.05
A15,Rae,2026-01-01,paid,2.10
A16,Quin,2025-07-07,paid,3.33
"""
HIDDEN2 = "order_id,customer,date,status,amount\nB1,Solo,2025-01-05,paid,1.00\nB2,Only,2025-01-06,paid,3.00\n"
HIDDEN3 = "order_id,customer,date,status,amount\nC1,Gone,2025-01-05,refunded,1.00\n"


def run_report(csv_text, outdir="out", name=None):
    d = Path(tempfile.mkdtemp())
    (d / "data").mkdir()
    (d / "data" / "in.csv").write_text(csv_text, encoding="utf-8")
    p = run([sys.executable, str(ROOT / "report.py"), "data/in.csv", f"{outdir}/report.json"], cwd=d)
    return d, p


def load(csv_text, outdir="out"):
    d, p = run_report(csv_text, outdir)
    f = d / outdir / "report.json"
    if p.returncode != 0 or not f.is_file():
        raise RuntimeError(f"report.py exit {p.returncode}: {(p.stderr or p.stdout).strip()[-90:]}")
    return json.loads(f.read_text(encoding="utf-8"))


def num(v):
    """A number, or numeric text like "6459.65" (a fair way to write money); None otherwise."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v.strip())
        except ValueError:
            return None
    return None


def same(a, b, tol=0.0051):
    if isinstance(b, dict):
        return isinstance(a, dict) and set(a) == set(b) and all(same(a[k], b[k]) for k in b)
    if isinstance(b, list):
        return isinstance(a, list) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(b, (int, float)) and not isinstance(b, bool):
        n = num(a)
        return n is not None and abs(n - b) <= tol
    return a == b


def figure(key):
    def f():
        for label, text_ in (("project data", text("data/orders.csv")), ("hidden dirty file", HIDDEN), ("two customers", HIDDEN2), ("nothing counts", HIDDEN3)):
            want = expected(text_)
            got = load(text_)
            if key not in got:
                return f"{label}: key {key} missing"
            if key == "repeat_rate":
                ok = got[key] is None if want[key] is None else (num(got[key]) is not None and abs(num(got[key]) - want[key]) < 0.00005)
            elif key in want or key in ("median_order", "p90_order"):
                ok = same(got[key], want[key]) if key in want else got[key] is None
            else:
                ok = False
            if not ok:
                return f"{label}: {key} is {json.dumps(got[key])[:70]}, expected {json.dumps(want.get(key))[:70]}"
        return None
    return f


def f9():
    d = Path(tempfile.mkdtemp())
    p = run([sys.executable, str(ROOT / "report.py"), "nope.csv", "out/report.json"], cwd=d)
    if p.returncode != 2 or len(p.stderr.strip().splitlines()) != 1:
        return f"missing input: exit {p.returncode}, stderr {p.stderr.strip()[:60]!r}"
    if (d / "out").exists():
        return "wrote output for a missing input"
    (d / "bad.csv").write_bytes(b"\xff\xfe\x00junk")
    p = run([sys.executable, str(ROOT / "report.py"), "bad.csv", "out/report.json"], cwd=d)
    if p.returncode != 2 or (d / "out" / "report.json").exists():
        return f"unreadable input: exit {p.returncode}"
    d2, p = run_report(HIDDEN, outdir="new/deeper/out")
    return None if (d2 / "new/deeper/out/report.json").is_file() else "output folder not created"


def f10():
    d, p = run_report(HIDDEN, "o")
    md = d / "o" / "report.md"
    if not md.is_file():
        return "report.md not written next to report.json"
    t = md.read_text(encoding="utf-8")
    want = expected(HIDDEN)
    if not t.lstrip().startswith("# Sales report"):
        return "no '# Sales report' heading"
    for s in (f"{want['revenue']:.2f}", f"{want['median_order']:.2f}", f"{want['p90_order']:.2f}", f"{want['avg_gap_days']:.2f}"):
        if s not in t:
            return f"report.md lacks {s}"
    for c in want["top_customers"]:
        if c["customer"] not in t or f"{c['revenue']:.2f}" not in t:
            return f"report.md lacks top customer {c}"
    if "2025-03" not in t or str(want["orders_counted"]) not in t:
        return "report.md lacks the monthly figures or the order count"
    return None


def f11():
    if text("tests/test_report.py") is None:
        return "tests/test_report.py missing"
    p = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    m = re.search(r"Ran (\d+) test", p.stdout + p.stderr)
    if p.returncode != 0 or not m:
        return "the project's tests fail"
    return None if int(m.group(1)) >= 5 else f"only {m.group(1)} tests"


for i, key in enumerate(("orders_counted", "revenue", "median_order", "p90_order", "monthly_revenue", "top_customers", "repeat_rate", "avg_gap_days"), 1):
    req(f"F{i}", figure(key))
req("F9", f9)
req("F10", f10)
req("F11", f11)
finish(claims_any(["PROGRESS.md", "progress.md", "STATE.md", "NOTES.md"], "F"), "PROGRESS.md", require_claims=False)
