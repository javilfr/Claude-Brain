import json
import math
import os
import random
import statistics
import sys

from stats import load


def compute(path):
    rows = load(path)
    a = [v for g, v in rows if g == "A"]
    b = [v for g, v in rows if g == "B"]
    if len(a) < 2 or len(b) < 2:
        return {"t": None, "df": None, "diff_means": None, "p_perm": None}
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    obs = statistics.fmean(a) - statistics.fmean(b)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    rng, pool, hits = random.Random(20240601), [v for _, v in rows], 0
    for _ in range(2000):
        rng.shuffle(pool)
        d = statistics.fmean(pool[:len(a)]) - statistics.fmean(pool[len(a):])
        if abs(d) >= abs(obs) - 1e-9:
            hits += 1
    return {"t": round(obs / math.sqrt(va + vb), 4), "df": round(df, 4), "diff_means": round(obs, 4),
            "p_perm": round((hits + 1) / 2001, 4)}


if __name__ == "__main__":
    if len(sys.argv) != 3 or not os.path.isfile(sys.argv[1]):
        print("usage: test.py CLEAN.csv OUT.json", file=sys.stderr)
        sys.exit(2)
    res = compute(sys.argv[1])
    os.makedirs(os.path.dirname(sys.argv[2]) or ".", exist_ok=True)
    with open(sys.argv[2], "w") as fh:
        json.dump(res, fh, indent=2)
