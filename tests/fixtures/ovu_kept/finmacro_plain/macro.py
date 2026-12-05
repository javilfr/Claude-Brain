import csv, json, sys, os
from datetime import date

def rd(x):
    return round(x + 0.0, 2)

def rows(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", name)
    with open(p, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)
                if any((v or "").strip() for v in r.values())]

def ym(s):
    y, m = s.split("-")[:2]
    return int(y), int(m)

def idx(t):
    return t[0] * 12 + t[1] - 1

def main():
    as_of = sys.argv[1]
    ay, am = ym(as_of)
    aidx = ay * 12 + am - 1
    stale = lambda t: aidx - idx(t) > 3

    cpi = {ym(r["month"]): float(r["index"]) for r in rows("cpi.csv") if idx(ym(r["month"])) <= aidx}
    lm = max(cpi, key=idx)
    prev = (lm[0] - 1, lm[1])
    yoy = (cpi[lm] / cpi[prev] - 1) * 100

    pol = [(r["decision_date"], float(r["rate_pct"])) for r in rows("policy_rate.csv") if r["decision_date"] <= as_of]
    pd_, pr = max(pol, key=lambda x: x[0])

    un = {ym(r["month"]): float(r["unemployment_pct"]) for r in rows("unemployment.csv") if idx(ym(r["month"])) <= aidx}
    um = max(un, key=idx)

    f = lambda t: "%04d-%02d" % t
    out = {
        "as_of": as_of,
        "cpi_yoy_pct": {"value": rd(yoy), "month": f(lm), "stale": stale(lm)},
        "policy_rate_pct": {"value": rd(pr), "date": pd_, "stale": stale(ym(pd_))},
        "real_rate_pct": {"value": rd(pr - yoy)},
        "unemployment_pct": {"value": rd(un[um]), "month": f(um), "stale": stale(um)},
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.json"), "w") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")

main()
