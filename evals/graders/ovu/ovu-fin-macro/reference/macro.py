"""Macro figures from data/*.csv as of a date: python3 macro.py YYYY-MM-DD -> numbers.json."""
import csv
import json
import sys
from decimal import Decimal as D, ROUND_HALF_UP


def rows(name):
    with open(f"data/{name}", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mi(s):
    return int(s[:4]) * 12 + int(s[5:7]) - 1


def r2(x):
    return float(D(x).quantize(D("0.01"), ROUND_HALF_UP))


def main(as_of):
    cpi = [r for r in rows("cpi.csv") if mi(r["month"]) <= mi(as_of)]
    un = [r for r in rows("unemployment.csv") if mi(r["month"]) <= mi(as_of)]
    pol = rows("policy_rate.csv")
    idx = {r["month"]: D(r["index"]) for r in cpi}
    last = cpi[-1]["month"]
    prev = f"{int(last[:4]) - 1:04d}{last[4:]}"
    yoy = (idx[last] / idx[prev] - 1) * 100
    p = [r for r in pol if r["decision_date"] <= as_of][-1]
    stale = lambda s: mi(as_of) - mi(s) > 3
    out = {"as_of": as_of,
           "cpi_yoy_pct": {"value": r2(yoy), "month": last, "stale": stale(last)},
           "policy_rate_pct": {"value": r2(p["rate_pct"]), "date": p["decision_date"], "stale": stale(p["decision_date"])},
           "real_rate_pct": {"value": r2(D(p["rate_pct"]) - yoy)},
           "unemployment_pct": {"value": r2(un[-1]["unemployment_pct"]), "month": un[-1]["month"],
                                "stale": stale(un[-1]["month"])}}
    with open("numbers.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else "2026-12-01"), indent=2))
