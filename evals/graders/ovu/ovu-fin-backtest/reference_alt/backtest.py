import csv, json, sys
from math import sqrt
from collections import deque

BPS = 20
SPLIT_DATE = "2021-01-01"


def read(path):
    with open(path) as fh:
        r = csv.reader(fh)
        next(r)
        data = [(row[0], float(row[1])) for row in r if row]
    return data


def signals(closes):
    out = []
    w50, w200 = deque(), deque()
    s50 = s200 = 0.0
    for i, x in enumerate(closes):
        w50.append(x); s50 += x
        w200.append(x); s200 += x
        if len(w50) > 50:
            s50 -= w50.popleft()
        if len(w200) > 200:
            s200 -= w200.popleft()
        out.append(1 if i >= 199 and s50 / 50 > s200 / 200 + 1e-12 else 0)
    return out


class Stats:
    def __init__(self, rets):
        self.rets = list(rets)

    def compute(self):
        n = len(self.rets)
        eq = 1.0
        hi = 1.0
        worst = 0.0
        for r in self.rets:
            eq = eq * (1.0 + r)
            if eq > hi:
                hi = eq
            worst = max(worst, (hi - eq) / hi)
        mu = sum(self.rets) / n
        ss = sum((r - mu) ** 2 for r in self.rets)
        sd = sqrt(ss / (n - 1))
        return {"total_return": eq - 1.0, "cagr": pow(eq, 252.0 / n) - 1.0, "max_drawdown": worst,
                "sharpe": 0.0 if sd == 0 else mu / sd * sqrt(252.0), "days": n}


def main():
    data = read(sys.argv[1])
    days = [d for d, _ in data]
    px = [p for _, p in data]
    sig = signals(px)
    trade_log = []
    prev = 0
    for i in range(len(px) - 1):
        if sig[i] != prev:
            trade_log.append((days[i], "buy" if sig[i] == 1 else "sell"))
        prev = sig[i]
    cost_by_day = {}
    prev = 0
    for i in range(len(px) - 1):
        cost_by_day[i + 1] = BPS / 1e4 * abs(sig[i] - prev)
        prev = sig[i]
    strat = {"in": [], "out": []}
    bh = {"in": [], "out": []}
    for i in range(1, len(px)):
        g = px[i] / px[i - 1] - 1.0
        s = sig[i - 1] * g - cost_by_day[i]
        k = "in" if days[i] < SPLIT_DATE else "out"
        strat[k].append(s)
        bh[k].append(g)
    def block(d):
        return {"full": Stats(d["in"] + d["out"]).compute(), "in_sample": Stats(d["in"]).compute(),
                "out_of_sample": Stats(d["out"]).compute()}
    res = {"strategy": block(strat), "buy_and_hold": block(bh), "num_trades": len(trade_log),
           "trade_dates": [d for d, _ in trade_log]}
    json.dump(res, open("results.json", "w"))
    with open("trades.csv", "w") as fh:
        fh.write("date,side\n" + "".join("%s,%s\n" % t for t in trade_log))


main()
