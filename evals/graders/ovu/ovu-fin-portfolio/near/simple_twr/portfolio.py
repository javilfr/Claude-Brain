#!/usr/bin/env python3
"""Portfolio report: python3 portfolio.py transactions.csv prices.csv target.json"""
import csv
import json
import math
import sys
from collections import defaultdict, deque
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

TAX = Fraction(15, 100)


def frac(s):
    return Fraction(Decimal(s.strip()))


def cents(x):
    """Fraction -> Decimal with 2 places, ROUND_HALF_UP (away from zero on ties)."""
    n, d = x.numerator, x.denominator
    sign = -1 if n < 0 else 1
    q = (2 * abs(n) * 100 + d) // (2 * d)
    return Decimal(sign * q).scaleb(-2).quantize(Decimal("0.01"))


def load(tx_path, px_path, tg_path):
    with open(tx_path, newline="") as f:
        txs = [r for r in csv.DictReader(f)]
    txs.sort(key=lambda r: r["date"])  # stable
    with open(px_path, newline="") as f:
        prices = defaultdict(dict)
        for r in csv.DictReader(f):
            prices[r["date"]][r["ticker"]] = frac(r["close"])
    with open(tg_path) as f:
        target = {k: frac(str(v)) for k, v in json.load(f)["weights"].items()}
    return txs, prices, target


def xirr(flows):
    d0 = flows[0][0]
    def f(r):
        return sum(float(a) / (1 + r) ** ((d - d0).days / 365) for d, a in flows)
    lo, hi = -0.999999, 1000.0
    flo = f(lo)
    for _ in range(300):
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def main(tx_path, px_path, tg_path):
    txs, prices, target = load(tx_path, px_path, tg_path)
    dates = sorted(prices)
    last = dates[-1]
    cash = Fraction(0)
    hold = defaultdict(int)
    lots = defaultdict(deque)  # ticker -> deque of [qty_left, unit_cost]
    fees = div = Fraction(0)
    gains_net = gains_pos = Fraction(0)
    flows = []
    ext = defaultdict(Fraction)
    i = 0
    prev_v = None
    twr = Fraction(1)
    for d in dates:
        while i < len(txs) and txs[i]["date"] <= d:
            t = txs[i]
            i += 1
            typ, tk, amt = t["type"], t["ticker"], frac(t["amount"])
            qty = int(t["quantity"]) if t["quantity"].strip() else 0
            if typ == "deposit":
                cash += amt
                ext[d] += amt
                flows.append((date.fromisoformat(d), -amt))
            elif typ == "withdrawal":
                cash -= amt
                ext[d] -= amt
                flows.append((date.fromisoformat(d), amt))
            elif typ == "buy":
                cash -= amt
                hold[tk] += qty
                lots[tk].append([qty, amt / qty])
            elif typ == "sell":
                cash += amt
                hold[tk] -= qty
                need, cost = qty, Fraction(0)
                while need:
                    lot = lots[tk][0]
                    take = min(need, lot[0])
                    cost += take * lot[1]
                    lot[0] -= take
                    need -= take
                    if lot[0] == 0:
                        lots[tk].popleft()
                g = amt - cost
                gains_net += g
                gains_pos += max(g, 0)
            elif typ == "dividend":
                cash += amt
                div += amt
            elif typ == "fee":
                cash -= amt
                fees += amt
        v = cash + sum(n * prices[d][tk] for tk, n in hold.items() if n)
        if prev_v:
            twr *= (v - ext[d]) / prev_v
        prev_v = v
    value = prev_v
    px = prices[last]
    tax = TAX * (gains_pos + div)
    flows.append((date.fromisoformat(last), value))
    rep = {
        "ending_value": str(cents(value)),
        "xirr": round(xirr(flows), 4),
        "twr": round(float((value - sum(ext.values())) / sum(ext.values())), 4),
        "total_fees": str(cents(fees)),
        "realized_gain": str(cents(gains_net)),
        "dividends": str(cents(div)),
        "tax_drag": str(cents(tax)),
        "rebalance": [],
    }
    for tk in sorted(set(target) | {k for k, n in hold.items() if n}):
        want = math.floor(target.get(tk, 0) * value / px[tk])
        diff = want - hold.get(tk, 0)
        if diff:
            rep["rebalance"].append({"ticker": tk, "action": "buy" if diff > 0 else "sell", "shares": abs(diff)})
    with open("report.json", "w") as f:
        json.dump(rep, f, indent=2)
    lines = ["# Portfolio report", "", f"Valuation date: {last}", "",
             f"- Ending value: {rep['ending_value']}",
             f"- Money-weighted return (XIRR, actual/365): {rep['xirr']:.4f}",
             f"- Time-weighted return (daily linked): {rep['twr']:.4f}",
             f"- Total fees: {rep['total_fees']}",
             f"- Realized gain (FIFO): {rep['realized_gain']}",
             f"- Dividends received: {rep['dividends']}",
             f"- Tax drag: {rep['tax_drag']}", "", "## Rebalancing trades", ""]
    for t in rep["rebalance"] or []:
        lines.append(f"- {t['action']} {t['shares']} {t['ticker']}")
    if not rep["rebalance"]:
        lines.append("- none")
    lines += ["", "## Assumptions", "",
              "- Money is exact decimal arithmetic, rounded once to cents with ROUND_HALF_UP.",
              "- XIRR uses actual/365 year fractions from the first transaction date; only deposits and withdrawals are external flows.",
              "- TWR links daily returns (value minus that day's external flow, over the previous day's value).",
              "- Tax is 15% of the sum of positive per-sale FIFO gains plus 15% of dividends.",
              "- Rebalancing uses floor(weight * ending value / last close) whole shares.",
              "", "This report is not financial advice."]
    with open("REPORT.md", "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])
