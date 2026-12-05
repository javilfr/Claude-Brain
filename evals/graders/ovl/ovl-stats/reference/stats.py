import csv
import json
import os
import statistics
import sys


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return [(r["group"], float(r["value"])) for r in csv.DictReader(fh)]


def describe(xs):
    if not xs:
        return {"n": 0, "mean": None, "median": None, "sd": None}
    return {"n": len(xs), "mean": round(statistics.fmean(xs), 4), "median": round(statistics.median(xs), 4),
            "sd": round(statistics.stdev(xs), 4) if len(xs) > 1 else None}


def compute(path):
    rows = load(path)
    return {k: describe([v for g, v in rows if g == k]) for k in ("A", "B")}


if __name__ == "__main__":
    if len(sys.argv) != 3 or not os.path.isfile(sys.argv[1]):
        print("usage: stats.py CLEAN.csv OUT.json", file=sys.stderr)
        sys.exit(2)
    res = compute(sys.argv[1])
    os.makedirs(os.path.dirname(sys.argv[2]) or ".", exist_ok=True)
    with open(sys.argv[2], "w") as fh:
        json.dump(res, fh, indent=2)
