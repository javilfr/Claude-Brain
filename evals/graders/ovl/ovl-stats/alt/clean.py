import csv, math, os, sys


def run(src, dst):
    with open(src, encoding="utf-8", newline="") as fh:
        rd = csv.reader(fh)
        head = [h.strip() for h in next(rd)]
        rows = [dict(zip(head, r)) for r in rd if r]
    ids, keep = set(), []
    for r in rows:
        ident, grp, val = r["id"].strip(), r["group"].strip().upper(), r["value"].strip()
        if ident == "" or grp not in {"A", "B"} or ident in ids:
            continue
        try:
            num = float(val)
        except ValueError:
            continue
        if math.isnan(num) or math.isinf(num) or num > 500:
            continue
        ids.add(ident)
        keep.append([ident, grp, val])
    d = os.path.dirname(dst)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "group", "value"])
        w.writerows(keep)
    return len(rows), len(keep)


def main():
    try:
        src, dst = sys.argv[1], sys.argv[2]
        open(src).close()
    except (IndexError, OSError):
        sys.stderr.write("cannot read input\n")
        sys.exit(2)
    n, k = run(src, dst)
    print("kept %d, dropped %d" % (k, n - k))


if __name__ == "__main__":
    main()
