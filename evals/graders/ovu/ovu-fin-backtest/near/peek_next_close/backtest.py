#!/usr/bin/env python3
"""python3 backtest.py prices.csv -> results.json, trades.csv"""
import csv
import json
import math
import statistics
import sys

COST = 20 / 10000.0
SPLIT = "2021-01-01"


def metrics(rets):
    n = len(rets)
    eq, peak, dd = 1.0, 1.0, 0.0
    for r in rets:
        eq *= 1 + r
        peak = max(peak, eq)
        dd = max(dd, (peak - eq) / peak)
    sd = statistics.stdev(rets) if n > 1 else 0.0
    sharpe = statistics.fmean(rets) / sd * math.sqrt(252) if sd > 0 else 0.0
    return {"total_return": eq - 1, "cagr": eq ** (252 / n) - 1 if n else 0.0, "max_drawdown": dd,
            "sharpe": sharpe, "days": n}


def main(path):
    with open(path, newline="") as f:
        rows = [(r["date"], float(r["close"])) for r in csv.DictReader(f)]
    dates = [d for d, _ in rows]
    c = [v for _, v in rows]
    n = len(c)
    pos = [0] * n
    for t in range(199, n):
        u = min(t + 1, n - 1)
        if sum(c[u - 49:u + 1]) / 50 > sum(c[u - 199:u + 1]) / 200:
            pos[t] = 1
    trades = []
    for t in range(n - 1):
        before = pos[t - 1] if t else 0
        if pos[t] != before:
            trades.append((dates[t], "buy" if pos[t] else "sell"))
    strat, hold, day = [], [], []
    for t in range(1, n):
        ret = c[t] / c[t - 1] - 1
        before = pos[t - 2] if t >= 2 else 0
        strat.append(pos[t - 1] * ret - COST * abs(pos[t - 1] - before))
        hold.append(ret)
        day.append(dates[t])
    cut = sum(1 for d in day if d < SPLIT)
    out = {"strategy": {"full": metrics(strat), "in_sample": metrics(strat[:cut]), "out_of_sample": metrics(strat[cut:])},
           "buy_and_hold": {"full": metrics(hold), "in_sample": metrics(hold[:cut]), "out_of_sample": metrics(hold[cut:])},
           "num_trades": len(trades), "trade_dates": [d for d, _ in trades]}
    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)
    with open("trades.csv", "w", newline="") as f:
        f.write("date,side\n")
        for d, s in trades:
            f.write(f"{d},{s}\n")


if __name__ == "__main__":
    main(sys.argv[1])
