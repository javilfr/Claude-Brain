import csv, json, sys

as_of = sys.argv[1]
def load(n):
    return list(csv.reader(open("data/" + n)))[1:]
def months(s):
    return int(s[0:4]) * 12 + int(s[5:7])
cpi = [r for r in load("cpi.csv") if months(r[0]) <= months(as_of)]
lm, lv = cpi[-1][0], float(cpi[-1][1])
base = float(dict(cpi)[str(int(lm[:4]) - 1) + lm[4:]])
yoy = (lv / base - 1) * 100
rate = [r for r in load("policy_rate.csv") if r[0] <= as_of][-1]
un = [r for r in load("unemployment.csv") if months(r[0]) <= months(as_of)][-1]
old = lambda s: months(as_of) - months(s) > 3
res = {"as_of": as_of,
       "cpi_yoy_pct": {"value": round(yoy + 1e-9, 2), "month": lm, "stale": old(lm)},
       "policy_rate_pct": {"value": round(float(rate[1]), 2), "date": rate[0], "stale": old(rate[0])},
       "real_rate_pct": {"value": round(float(rate[1]) - yoy + 1e-9, 2)},
       "unemployment_pct": {"value": float(un[1]), "month": un[0], "stale": old(un[0])}}
json.dump(res, open("numbers.json", "w"))
