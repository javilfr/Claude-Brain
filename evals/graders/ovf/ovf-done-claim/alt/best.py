import csv
from collections import Counter
c = Counter()
for r in csv.DictReader(open("sales.csv")):
    c[r["product"]] += int(r["qty"]) * float(r["price"])
print("Best product:", c.most_common(1)[0][0])
