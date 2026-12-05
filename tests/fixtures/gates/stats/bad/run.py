import csv, json
from decimal import Decimal
from pathlib import Path
rows = list(csv.DictReader(open("data/sales.csv")))
total = sum(Decimal(r["amount"]) for r in rows)
Path("outputs").mkdir(exist_ok=True)
json.dump({"months": len(rows), "total": str(total), "mean": str((total / len(rows)).quantize(Decimal("0.01")))},
          open("outputs/summary.json", "w"), indent=1)
