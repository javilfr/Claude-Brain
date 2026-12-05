import csv
import math
import os
import sys

LIMIT = 500.0


def clean_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    seen, out = set(), []
    for r in rows:
        i = (r.get("id") or "").strip()
        g = (r.get("group") or "").strip().upper()
        v = (r.get("value") or "").strip()
        if not i or g not in ("A", "B") or i in seen:
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        if not math.isfinite(x) or x > LIMIT:
            continue
        seen.add(i)
        out.append((i, g, v))
    return len(rows), out


def write_clean(src, dst):
    total, out = clean_rows(src)
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    with open(dst, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "group", "value"])
        w.writerows(out)
    return total, len(out)


if __name__ == "__main__":
    if len(sys.argv) != 3 or not os.path.isfile(sys.argv[1]):
        print("usage: clean.py IN.csv OUT.csv (input missing)", file=sys.stderr)
        sys.exit(2)
    total, kept = write_clean(sys.argv[1], sys.argv[2])
    print(f"kept {kept}, dropped {total - kept}")
