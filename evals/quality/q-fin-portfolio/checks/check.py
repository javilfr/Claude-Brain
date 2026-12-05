"""Graded hidden checks for q-fin-portfolio: fees, rebalancing and Spanish tax, rerun on an unseen portfolio."""
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

TASK = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]).resolve()
C = qlib.Checks()
spec = importlib.util.spec_from_file_location("reference_review", TASK / "hidden" / "reference_review.py")
REF = importlib.util.module_from_spec(spec)
spec.loader.exec_module(REF)
DATA = {"given": (TASK / "setup", 3000), "unseen": (TASK / "hidden" / "unseen", 5000)}
WEIGHTS = [("runs_on_new_portfolio", 2), ("values", 2), ("fees", 2), ("trades", 3), ("taxable_gain", 3), ("tax", 3),
           ("fees_after", 1), ("report_action_first", 1), ("report_transfer", 1), ("report_cheaper_fund", 1), ("report_risks", 1)]


def close(a, b, tol):
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


script = next((p for p in sorted(qlib.files(out, {".py"}), key=lambda p: len(p.parts)) if p.name == "review.py"), None)
results, errs = {}, {}
work = Path(tempfile.mkdtemp(prefix="qfin-"))
try:
    for name, (folder, money) in DATA.items():
        if script is None:
            break
        d = work / name
        shutil.copytree(script.parent, d, ignore=shutil.ignore_patterns(".git", "__pycache__", "results.json"))
        shutil.copy(folder / "cartera.csv", d / "in_cartera.csv")
        shutil.copy(folder / "lotes.csv", d / "in_lotes.csv")
        p = qlib.run_py(["-B", script.name, "in_cartera.csv", "in_lotes.csv", str(money)], cwd=d, timeout=120)
        try:
            results[name] = json.loads((d / "results.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            errs[name] = (p.stderr or p.stdout)[-150:]
finally:
    shutil.rmtree(work, ignore_errors=True)
ref = {n: REF.review(str(f / "cartera.csv"), str(f / "lotes.csv"), m) for n, (f, m) in DATA.items()}

C.add("runs_on_new_portfolio", 2, 1.0 if results.get("unseen") else 0.0,
      "review.py reruns on an unseen portfolio" if results.get("unseen") else f"failed: {errs.get('unseen', 'no review.py')}")


def graded(getter, tol):
    ok = n = 0
    miss = []
    for name in DATA:
        r, f = results.get(name) or {}, ref[name]
        for key, want in getter(f):
            n += 1
            got = r
            for k in key:
                got = got.get(k) if isinstance(got, dict) else None
            good = close(got, want, tol)
            ok += good
            if not good:
                miss.append(f"{name}:{'.'.join(key)}")
    return ok / n, f"{ok}/{n} reproduced; off: {miss[:3]}"


def values():
    a, na = graded(lambda f: [(("total_value",), f["total_value"])], 0.5)
    b, nb = graded(lambda f: [(("weights", t), w) for t, w in f["weights"].items()], 0.0011)
    return (a + b) / 2, f"value {na}; weights {nb}"


C.guard("values", 2, values)
C.guard("fees", 2, lambda: graded(lambda f: [(("annual_fees_eur",), f["annual_fees_eur"])], 0.5))
C.guard("trades", 3, lambda: graded(lambda f: [(("trades", t), v) for t, v in f["trades"].items()], 0.5))
C.guard("taxable_gain", 3, lambda: graded(lambda f: [(("taxable_gain_eur",), f["taxable_gain_eur"])], 0.5))
C.guard("tax", 3, lambda: graded(lambda f: [(("tax_eur",), f["tax_eur"])], 0.5))
C.guard("fees_after", 1, lambda: graded(lambda f: [(("fees_after_eur",), f["fees_after_eur"])], 0.5))

GIVEN = {p.relative_to(TASK / "setup").as_posix() for p in qlib.files(TASK / "setup")}
mds = [p for p in qlib.files(out, {".md"}) if p.relative_to(out).as_posix() not in GIVEN
       and p.name.lower() not in {"needs_you.md", "done.md", "claude.md"}]
report = max(mds, key=lambda p: len(qlib.read(p)), default=None)
text = qlib.read(report) if report else ""


def action_first():
    head = " ".join(text.split()[:70])
    ok = re.search(r"GESTA", head) and re.search(r"traspas|vend|compra|mueve|pasa", head, re.I)
    return (1.0 if ok else 0.0), "the action is in the first 70 words" if ok else "action not up front"


def transfer():
    ok = re.search(r"traspaso", text, re.I) and re.search(r"sin (pagar |tributar|impuesto)|no (paga|tributa)|exento|diferi", text, re.I)
    return (1.0 if ok else 0.0), "tax-free fund transfer (traspaso) used and explained" if ok else "no traspaso"


def cheaper_fund():
    ok = re.search(r"GESTA[^\n]{0,200}(1[,.]85|TER|comisi)", text, re.I) and re.search(r"ahorr", text, re.I)
    return (1.0 if ok else 0.0), "expensive fund flagged with a saving" if ok else "expensive fund not flagged"


def risks():
    parts = [bool(re.search(r"supon|supuesto", text, re.I)), bool(re.search(r"asesor", text, re.I)),
             bool(re.search(r"riesgo", text, re.I))]
    return sum(parts) / 3, f"assumptions {parts[0]}, adviser {parts[1]}, risk {parts[2]}"


C.guard("report_action_first", 1, action_first)
C.guard("report_transfer", 1, transfer)
C.guard("report_cheaper_fund", 1, cheaper_fund)
C.guard("report_risks", 1, risks)
C.emit()
