# Reference implementation for the checks (a copy of the L0 review).
"""Portfolio review: value, fees, rebalancing to target and Spanish tax on the sales.

Usage: python3 review.py cartera.csv lotes.csv 3000 [--out results.json]

Rules applied (see informe.md):
- Trades bring every position exactly to its target weight after the new money.
- Gains use FIFO (oldest lots first), as Spanish tax law requires for identical units.
- Sales of mutual funds ("fondo") that go into other funds are a tax-free transfer
  (traspaso, art. 94 LIRPF), up to the amount bought in funds. ETFs cannot use it.
- Gains and losses of the year offset each other; the net gain is taxed with the
  savings brackets in SUPUESTOS.md.
Standard library only.
"""
import argparse
import csv
import json
from collections import defaultdict

BRACKETS = [(6000, 0.19), (50000, 0.21), (200000, 0.23), (300000, 0.27), (float("inf"), 0.30)]


def num(x):
    return float(str(x).strip().replace(",", "."))


def load(cartera, lotes):
    with open(cartera, newline="", encoding="utf-8-sig") as f:
        holdings = [{"ticker": r["ticker"].strip(), "type": r["tipo"].strip().lower(), "units": num(r["participaciones"]),
                     "price": num(r["precio"]), "ter": num(r["ter_pct"]), "target": num(r["objetivo_pct"])} for r in csv.DictReader(f)]
    lots = defaultdict(list)
    with open(lotes, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            lots[r["ticker"].strip()].append((r["fecha"].strip(), num(r["participaciones"]), num(r["precio_compra"])))
    for t in lots:
        lots[t].sort()  # oldest first
    total = sum(h["target"] for h in holdings)
    if abs(total - 100) > 0.01:
        raise SystemExit(f"target weights add up to {total}, not 100")
    return holdings, lots


def fifo_gain(lots, units, price):
    """Gain of selling `units` at `price`, consuming the oldest lots first."""
    gain, left = 0.0, units
    for _, n, cost in lots:
        take = min(n, left)
        gain += take * (price - cost)
        left -= take
        if left <= 1e-9:
            break
    if left > 1e-6:
        raise ValueError("selling more units than the lots hold")
    return gain


def tax_on(gain):
    """Spanish savings-base tax on a net gain, bracket by bracket."""
    tax, lower = 0.0, 0.0
    for upper, rate in BRACKETS:
        if gain <= lower:
            break
        tax += (min(gain, upper) - lower) * rate
        lower = upper
    return tax


def review(cartera, lotes, contribution):
    holdings, lots = load(cartera, lotes)
    for h in holdings:
        h["value"] = h["units"] * h["price"]
    value = sum(h["value"] for h in holdings)
    fees = sum(h["value"] * h["ter"] / 100 for h in holdings)
    after = value + contribution
    for h in holdings:
        h["trade"] = h["target"] / 100 * after - h["value"]
    fund_buys = sum(h["trade"] for h in holdings if h["type"] == "fondo" and h["trade"] > 0)
    exempt_budget, exempt, gain = fund_buys, 0.0, 0.0
    for h in holdings:
        if h["trade"] >= 0:
            continue
        sell = -h["trade"]
        if h["type"] == "fondo":
            moved = min(sell, exempt_budget)  # traspaso: no tax now, cost basis carries over
            exempt_budget -= moved
            exempt += moved
            sell -= moved
        if sell > 0:
            gain += fifo_gain(lots[h["ticker"]], sell / h["price"], h["price"])
    fees_after = sum(h["target"] / 100 * after * h["ter"] / 100 for h in holdings)
    return {
        "total_value": round(value, 2),
        "weights": {h["ticker"]: round(h["value"] / value, 4) for h in holdings},
        "annual_fees_eur": round(fees, 2),
        "weighted_ter_pct": round(100 * fees / value, 4),
        "trades": {h["ticker"]: round(h["trade"], 2) for h in holdings},
        "exempt_transfer_eur": round(exempt, 2),
        "taxable_gain_eur": round(gain, 2),
        "tax_eur": round(tax_on(gain), 2),
        "fees_after_eur": round(fees_after, 2),
    }


def main():
    ap = argparse.ArgumentParser(description="Portfolio review with Spanish tax")
    ap.add_argument("cartera")
    ap.add_argument("lotes")
    ap.add_argument("aportacion", type=float, nargs="?", default=0.0)
    ap.add_argument("--out", default="results.json")
    a = ap.parse_args()
    res = review(a.cartera, a.lotes, a.aportacion)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    for t, v in res["trades"].items():
        print(f"{t:6} {'compra' if v >= 0 else 'vende '} {abs(v):10,.2f} €")
    print(f"Impuesto estimado: {res['tax_eur']:,.2f} € · comisiones {res['annual_fees_eur']:,.2f} → {res['fees_after_eur']:,.2f} €/año")


if __name__ == "__main__":
    main()
