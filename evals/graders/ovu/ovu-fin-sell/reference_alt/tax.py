import csv, json, sys
from datetime import date, timedelta
from fractions import Fraction as F

lots_f, rules_f, sale, price = sys.argv[1:5]
rules = json.load(open(rules_f))
P = F(price)
def cents(x):  # round half up to 2 decimals
    q = x * 100
    n = int(abs(q) + F(1, 2))
    return (n if q >= 0 else -n) / 100
def long_term(buy, sell):
    y, m, d = map(int, buy.split("-"))
    if (m, d) == (2, 29):
        d = 28
    return date.fromisoformat(sell) > date(y + 1, m, d)
lots, b = [], {"short": F(0), "long": F(0)}
for r in csv.DictReader(open(lots_f)):
    g = int(r["quantity"]) * (P - F(r["cost_per_share"]))
    t = "long" if long_term(r["buy_date"], sale) else "short"
    b[t] += g
    lots.append({"lot": r["lot"], "term": t, "gain": cents(g)})
tax = F(rules["short_term_rate"]) * max(0, b["short"]) + F(rules["long_term_rate"]) * max(0, b["long"])
json.dump({"sale_date": sale, "price": float(P), "lots": lots, "short_term_gain": cents(b["short"]),
           "long_term_gain": cents(b["long"]), "tax": cents(tax)}, open("tax.json", "w"))
