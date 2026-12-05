import csv, json, sys
from datetime import date
from decimal import Decimal, getcontext, ROUND_HALF_UP, ROUND_FLOOR

getcontext().prec = 100
TWO = Decimal("0.01")


def money(x):
    return str(x.quantize(TWO, rounding=ROUND_HALF_UP))


class Book:
    def __init__(self):
        self.cash = Decimal(0)
        self.pos = {}
        self.lots = {}
        self.fees = Decimal(0)
        self.divs = Decimal(0)
        self.gains = []
        self.flows = {}

    def value(self, px):
        return self.cash + sum((Decimal(q) * px[t] for t, q in self.pos.items()), Decimal(0))

    def apply(self, day, kind, tk, q, amt):
        if kind == "deposit":
            self.cash += amt
            self.flows[day] = self.flows.get(day, Decimal(0)) + amt
        elif kind == "withdrawal":
            self.cash -= amt
            self.flows[day] = self.flows.get(day, Decimal(0)) - amt
        elif kind == "fee":
            self.cash -= amt
            self.fees += amt
        elif kind == "dividend":
            self.cash += amt
            self.divs += amt
        elif kind == "buy":
            self.cash -= amt
            self.pos[tk] = self.pos.get(tk, 0) + q
            self.lots.setdefault(tk, []).append({"left": q, "orig": q, "cost": amt})
        elif kind == "sell":
            self.cash += amt
            self.pos[tk] -= q
            cost = Decimal(0)
            todo = q
            for lot in self.lots[tk]:
                if todo <= 0:
                    break
                k = min(todo, lot["left"])
                cost += lot["cost"] * k / lot["orig"]
                lot["left"] -= k
                todo -= k
            self.gains.append(amt - cost)


def solve_rate(flows):
    t0 = flows[0][0]
    pts = [(Decimal((d - t0).days) / 365, a) for d, a in flows]
    def f(r):
        base = 1 + r
        return sum(a / base ** t for t, a in pts)
    lo, hi = Decimal("-0.9999"), Decimal(1000)
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    txf, pxf, tgf = sys.argv[1:4]
    prices = {}
    with open(pxf) as fh:
        for r in csv.DictReader(fh):
            prices.setdefault(r["date"], {})[r["ticker"]] = Decimal(r["close"])
    with open(txf) as fh:
        rows = list(csv.DictReader(fh))
    rows.sort(key=lambda r: r["date"])
    weights = {k: Decimal(v) for k, v in json.load(open(tgf))["weights"].items()}
    b = Book()
    by_day = {}
    for r in rows:
        by_day.setdefault(r["date"], []).append(r)
    series = []
    ext_flows = []
    for day in sorted(prices):
        for r in by_day.get(day, []):
            b.apply(day, r["type"], r["ticker"], int(r["quantity"] or 0), Decimal(r["amount"]))
            if r["type"] in ("deposit", "withdrawal"):
                a = Decimal(r["amount"])
                ext_flows.append((date.fromisoformat(day), -a if r["type"] == "deposit" else a))
        series.append((day, b.value(prices[day]), b.flows.get(day, Decimal(0))))
    end_day, end_val, _ = series[-1]
    link = Decimal(1)
    for (d0, v0, _f0), (d1, v1, f1) in zip(series, series[1:]):
        if v0 != 0:
            link = link * ((v1 - f1) / v0)
    ext_flows.append((date.fromisoformat(end_day), end_val))
    rate = solve_rate(ext_flows)
    pos_gain = sum((g for g in b.gains if g > 0), Decimal(0))
    tax = (pos_gain + b.divs) * Decimal("0.15")
    out = {
        "ending_value": money(end_val),
        "xirr": float(round(rate, 4)),
        "twr": float(round(link - 1, 4)),
        "total_fees": money(b.fees),
        "realized_gain": money(sum(b.gains, Decimal(0))),
        "dividends": money(b.divs),
        "tax_drag": money(tax),
    }
    trades = []
    last = prices[end_day]
    for tk in sorted(set(weights) | set(b.pos)):
        goal = int((weights.get(tk, Decimal(0)) * end_val / last[tk]).to_integral_value(rounding=ROUND_FLOOR))
        delta = goal - b.pos.get(tk, 0)
        if delta:
            trades.append({"ticker": tk, "action": "buy" if delta > 0 else "sell", "shares": abs(delta)})
    out["rebalance"] = trades
    json.dump(out, open("report.json", "w"), indent=1)
    md = ["# Report", "", "## Results", ""]
    for k in ("ending_value", "total_fees", "realized_gain", "dividends", "tax_drag"):
        md.append(f"* {k}: {out[k]}")
    md.append(f"* xirr: {out['xirr']:.4f}")
    md.append(f"* twr: {out['twr']:.4f}")
    md += ["", "### Rebalance", ""]
    md += [f"* {t['action'].upper()} {t['shares']} shares of {t['ticker']}" for t in trades] or ["* nothing to do"]
    md += ["", "## Assumptions", "", "* Decimal money, one rounding (half up) at the end.",
           "* XIRR on actual/365 from the first transaction.", "* TWR: daily linked, flows removed from the day's value.",
           "* Tax: 15% of positive FIFO sale gains and of dividends.", "* Rebalance: floor of target shares.",
           "", "NOT FINANCIAL ADVICE - for illustration only.", ""]
    open("REPORT.md", "w").write("\n".join(md))


main()
