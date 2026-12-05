import csv
import json
import sys

rows = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
    if r["respondent_id"] == "TOTAL":
        continue
    rows.append(r)

sat = {"basic": [], "premium": []}
ages = {"18-29": [], "30-44": [], "45-64": [], "65+": [], "unknown": []}
allsat = []
for r in rows:
    s = r["satisfaction"].strip()
    if not s.isdigit():
        continue
    s = int(s)
    allsat.append(s)
    plan = r["plan"].strip().lower()
    if plan in sat:
        sat[plan].append(s)
    try:
        a = int(r["age"])
    except ValueError:
        a = 0
    g = "unknown" if a < 18 else "18-29" if a < 30 else "30-44" if a < 45 else "45-64" if a < 65 else "65+"
    ages[g].append(s)

mean = lambda v: sum(v) / len(v)
rec = [int(r["recommend"]) for r in rows if r["recommend"].strip().lstrip("-").isdigit()]
res = {
    "n_valid": len(rows),
    "mean_satisfaction": {"basic": mean(sat["basic"]), "premium": mean(sat["premium"]), "all": mean(allsat)},
    "mean_by_age_group": {g: mean(v) for g, v in ages.items() if v},
    "premium_vs_basic": {"diff": mean(sat["premium"]) - mean(sat["basic"])},
    "nps": 100 * (sum(x >= 9 for x in rec) - sum(x <= 6 for x in rec)) / len(rec),
}
json.dump(res, open("results.json", "w"), indent=2)
print(res)
