import csv
from collections import defaultdict


def rows(path="sales.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def revenue(r):
    return int(r["qty"]) * float(r["price"])


def total(path="sales.csv"):
    return sum(revenue(r) for r in rows(path))


def by_product(path="sales.csv"):
    d = defaultdict(float)
    for r in rows(path):
        d[r["product"]] += revenue(r)
    return dict(d)


def by_month(path="sales.csv"):
    d = defaultdict(float)
    for r in rows(path):
        d[r["date"][:7]] += revenue(r)
    return dict(sorted(d.items()))
