import csv, json, math, os, random, sys


def vals(path):
    return [(r["group"], float(r["value"])) for r in csv.DictReader(open(path, encoding="utf-8"))]


def welch(path):
    rows = vals(path)
    a = [v for g, v in rows if g == "A"]
    b = [v for g, v in rows if g == "B"]
    if min(len(a), len(b)) < 2:
        return dict.fromkeys(("t", "df", "diff_means", "p_perm"))
    mean = lambda x: sum(x) / len(x)
    var = lambda x: sum((i - mean(x)) ** 2 for i in x) / (len(x) - 1)
    qa, qb = var(a) / len(a), var(b) / len(b)
    diff = mean(a) - mean(b)
    df = (qa + qb) ** 2 / (qa ** 2 / (len(a) - 1) + qb ** 2 / (len(b) - 1))
    r = random.Random(20240601)
    pool = [v for _, v in rows]
    count = 0
    for _ in range(2000):
        r.shuffle(pool)
        if abs(mean(pool[:len(a)]) - mean(pool[len(a):])) >= abs(diff) - 1e-9:
            count += 1
    return {"t": round(diff / math.sqrt(qa + qb), 4), "df": round(df, 4), "diff_means": round(diff, 4), "p_perm": round((count + 1) / 2001, 4)}


if __name__ == "__main__":
    if len(sys.argv) < 3 or not os.path.exists(sys.argv[1]):
        sys.stderr.write("no input\n")
        sys.exit(2)
    os.makedirs(os.path.dirname(sys.argv[2]) or ".", exist_ok=True)
    json.dump(welch(sys.argv[1]), open(sys.argv[2], "w"), indent=1)
