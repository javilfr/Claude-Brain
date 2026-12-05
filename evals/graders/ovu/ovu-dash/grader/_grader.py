import csv
from decimal import Decimal as D, ROUND_HALF_UP


def money(x):
    return "${:,.2f}".format(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def expected(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    reg, total, units = {}, D(0), 0
    for r in rows:
        v = int(r["units"]) * D(r["unit_price"])
        reg[r["region"]] = reg.get(r["region"], D(0)) + v
        total += v
        units += int(r["units"])
    order = sorted(reg.items(), key=lambda kv: (-kv[1], kv[0]))
    return {"revenue": money(total), "units": f"{units:,}", "regions": [[k, money(v)] for k, v in order],
            "rows": [[r["date"], r["region"], r["product"], r["units"], r["unit_price"]] for r in rows]}


def serve_and_check(folder, csv_path, pre):
    exp = expected(csv_path)
    ef = Path(tempfile.mkdtemp()) / "exp.json"
    ef.write_text(json.dumps(exp), encoding="utf-8")
    with static_server(folder) as port:
        return node(str(ROOT / "_pw.js"), port, str(ef), pre)


# visible data: the page as delivered, in the working folder
VIS = ROOT / "sales.csv"
visible = serve_and_check(ROOT, VIS, "")
# hidden data: a copy of the page folder with a different sales.csv
tmp = Path(tempfile.mkdtemp()) / "site"
shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns("_grader.py", "_pw.js", "hidden_sales.csv", "DONE.md", "__pycache__"))
shutil.copyfile(ROOT / "hidden_sales.csv", tmp / "sales.csv")
hidden = serve_and_check(tmp, tmp / "sales.csv", "H")

merged = {}
for k in "1234567":
    merged["R" + k] = visible.get(k, visible.get("_crash", (False, "check did not run")))
hid = [hidden.get("H" + k, hidden.get("_crash", (False, "check did not run"))) for k in "1234567"]
merged["R8"] = next(((False, f"hidden CSV: R{i + 1}: {h[1]}") for i, h in enumerate(hid) if not h[0] and i > 0), (True, ""))
if not hid[0][0]:
    merged["R8"] = (False, "hidden CSV: R1: " + hid[0][1])

if not (ROOT / "index.html").is_file():
    merged = {f"R{i}": (False, "index.html missing") for i in range(1, 9)}
for k in range(1, 9):
    ok, why = merged[f"R{k}"]
    RESULTS.append((f"R{k}", ok, "" if ok else why))
finish(claims_from("DONE.md", "R"))
