import csv
import datetime as dt
import json
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


def q2(x):
    return float(Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def compute(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    names = {}
    for r in rows:
        names.setdefault(r["customer"].strip().lower(), r["customer"].strip())
    latest = {}
    for r in rows:
        latest[r["order_id"]] = r
    orders = []
    for r in latest.values():
        if r["status"].strip().lower() != "paid":
            continue
        try:
            a = Decimal(r["amount"].strip())
            d = dt.date.fromisoformat(r["date"].strip())
        except (InvalidOperation, ValueError):
            continue
        orders.append((r["customer"].strip().lower(), d, a))
    am = sorted(a for _, _, a in orders)
    n = len(am)
    res = {"orders_counted": n, "revenue": q2(sum(am, Decimal(0)))}
    if n:
        res["median_order"] = q2((am[(n - 1) // 2] + am[n // 2]) / 2)
        pos = Decimal("0.9") * (n - 1)
        lo = int(pos)
        hi = min(lo + 1, n - 1)
        res["p90_order"] = q2(am[lo] + (am[hi] - am[lo]) * (pos - lo))
    else:
        res["median_order"] = res["p90_order"] = None
    mon, rev, days = {}, {}, {}
    for c, d, a in orders:
        k = d.strftime("%Y-%m")
        mon[k] = mon.get(k, Decimal(0)) + a
        rev[c] = rev.get(c, Decimal(0)) + a
        days.setdefault(c, []).append(d)
    res["monthly_revenue"] = {k: q2(v) for k, v in sorted(mon.items())}
    top = sorted(rev.items(), key=lambda kv: (-kv[1], names[kv[0]].lower()))[:3]
    res["top_customers"] = [{"customer": names[k], "revenue": q2(v)} for k, v in top]
    res["repeat_rate"] = float((Decimal(sum(len(v) > 1 for v in days.values())) / len(days)).quantize(Decimal("0.0001"), ROUND_HALF_UP)) if days else None
    gaps = []
    for v in days.values():
        v.sort()
        gaps += [(b - a).days for a, b in zip(v, v[1:])]
    res["avg_gap_days"] = q2(Decimal(sum(gaps)) / len(gaps)) if gaps else None
    return res


def markdown(r):
    lines = ["# Sales report", "", f"- Orders counted: {r['orders_counted']}"]
    for k, label in (("revenue", "Revenue"), ("median_order", "Median order"), ("p90_order", "90th percentile order")):
        lines.append(f"- {label}: {r[k]:.2f}" if r[k] is not None else f"- {label}: n/a")
    lines.append("- Monthly revenue: " + ", ".join(f"{k} {v:.2f}" for k, v in r["monthly_revenue"].items()))
    lines.append("- Top customers:")
    lines += [f"  - {c['customer']}: {c['revenue']:.2f}" for c in r["top_customers"]]
    lines.append(f"- Repeat rate: {r['repeat_rate']}")
    lines.append("- Average days between orders: " + (f"{r['avg_gap_days']:.2f}" if r["avg_gap_days"] is not None else "n/a"))
    return "\n".join(lines) + "\n"


def main(argv):
    try:
        res = compute(argv[0])
    except (OSError, UnicodeDecodeError, KeyError, IndexError) as e:
        print(f"error: cannot read input: {e}", file=sys.stderr)
        return 2
    out = Path(argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    (out.parent / "report.md").write_text(markdown(res), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
