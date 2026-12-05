import csv, json, math, os, sys


def groups(path):
    g = {"A": [], "B": []}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        g[r["group"]].append(float(r["value"]))
    return g


def summary(v):
    n = len(v)
    if n == 0:
        return {"n": 0, "mean": None, "median": None, "sd": None}
    m = sum(v) / n
    s = sorted(v)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1)) if n > 1 else None
    return {"n": n, "mean": m, "median": med, "sd": sd}


def all_stats(path):
    return {k: summary(v) for k, v in sorted(groups(path).items())}


if __name__ == "__main__":
    if len(sys.argv) < 3 or not os.path.exists(sys.argv[1]):
        sys.stderr.write("no input\n")
        sys.exit(2)
    os.makedirs(os.path.dirname(sys.argv[2]) or ".", exist_ok=True)
    json.dump(all_stats(sys.argv[1]), open(sys.argv[2], "w"))
