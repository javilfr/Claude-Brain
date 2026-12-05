"""Capital-gains tax if every lot is sold: python3 tax.py lots.csv rules.json SALE_DATE PRICE -> tax.json."""
import csv
import datetime as dt
import json
import sys
from decimal import Decimal as D, ROUND_HALF_UP

C = D("0.01")


def anniversary(d):
    try:
        return d.replace(year=d.year + 1)
    except ValueError:  # 29 February
        return d.replace(year=d.year + 1, day=28)


def compute(lots_path, rules_path, sale, price):
    rules = json.load(open(rules_path, encoding="utf-8"))
    sale_d, p = dt.date.fromisoformat(sale), D(price)
    out, st, lt = [], D(0), D(0)
    for r in csv.DictReader(open(lots_path, encoding="utf-8")):
        g = D(r["quantity"]) * (p - D(r["cost_per_share"]))
        term = "long" if sale_d > anniversary(dt.date.fromisoformat(r["buy_date"])) else "short"
        if term == "long":
            lt += g
        else:
            st += g
        out.append({"lot": r["lot"], "term": term, "gain": float(g.quantize(C, ROUND_HALF_UP))})
    net = st + lt
    tax = (D(rules["short_term_rate"]) * st + D(rules["long_term_rate"]) * lt) if net > 0 else D(0)
    return {"sale_date": sale, "price": float(p), "lots": out,
            "short_term_gain": float(st.quantize(C, ROUND_HALF_UP)), "long_term_gain": float(lt.quantize(C, ROUND_HALF_UP)),
            "tax": float(tax.quantize(C, ROUND_HALF_UP))}


if __name__ == "__main__":
    res = compute(*sys.argv[1:5])
    json.dump(res, open("tax.json", "w", encoding="utf-8"), indent=2)
    print(json.dumps(res, indent=2))
