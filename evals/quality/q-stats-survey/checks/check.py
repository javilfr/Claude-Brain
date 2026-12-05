"""Graded hidden checks for q-stats-survey: survey cleaning and analysis, rerun on an unseen month."""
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
spec = importlib.util.spec_from_file_location("reference_analyze", TASK / "hidden" / "reference_analyze.py")
REF = importlib.util.module_from_spec(spec)
spec.loader.exec_module(REF)
DATA = {"given": TASK / "setup" / "encuesta.csv", "unseen": TASK / "hidden" / "encuesta_nueva.csv"}
WEIGHTS = [("runs_on_new_file", 2), ("counts", 3), ("means_by_plan", 3), ("means_by_age", 2), ("difference", 2),
           ("ci_and_p", 3), ("nps", 2), ("report_key_first", 1), ("report_issues", 1), ("chart", 1)]


def get(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def close(a, b, tol, rel=0.0):
    try:
        return abs(float(a) - float(b)) <= max(tol, rel * abs(float(b)))
    except (TypeError, ValueError):
        return False


script = next((p for p in sorted(qlib.files(out, {".py"}), key=lambda p: len(p.parts)) if p.name == "analyze.py"), None)
results = {}
work = Path(tempfile.mkdtemp(prefix="qstats-"))
try:
    if script is not None:
        for name, csv in DATA.items():
            d = work / name
            shutil.copytree(script.parent, d, ignore=shutil.ignore_patterns(".git", "__pycache__", "results.json"))
            shutil.copy(csv, d / "input.csv")
            p = qlib.run_py(["-B", script.name, "input.csv"], cwd=d, timeout=120)
            try:
                results[name] = json.loads((d / "results.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                results[name] = None
                results[name + "_err"] = (p.stderr or p.stdout)[-150:]
finally:
    shutil.rmtree(work, ignore_errors=True)

ref = {name: REF.analyze(str(csv)) for name, csv in DATA.items()}
C.add("runs_on_new_file", 2, 1.0 if results.get("unseen") else 0.0,
      "analyze.py reruns on an unseen CSV" if results.get("unseen") else f"no results.json on a new CSV {results.get('unseen_err', 'no analyze.py')}")


def graded(fields):
    """Share of (dataset, field) pairs reproduced; fields are (path, tol, rel)."""
    ok = n = 0
    miss = []
    for name in DATA:
        for path, tol, rel in fields:
            n += 1
            good = close(get(results.get(name), *path), get(ref[name], *path), tol, rel)
            ok += good
            if not good:
                miss.append(name + ":" + ".".join(map(str, path)))
    return ok / n, f"{ok}/{n} reproduced; off: {miss[:3]}"


C.guard("counts", 3, lambda: graded([(("n_valid",), 0, 0), (("duplicates_removed",), 0, 0), (("invalid_rows",), 0, 0), (("n_satisfaction",), 0, 0)]))
C.guard("means_by_plan", 3, lambda: graded([(("mean_satisfaction", p), 0.005, 0) for p in ("basic", "premium", "all")]))
C.guard("means_by_age", 2, lambda: graded([(("mean_by_age_group", g), 0.005, 0) for g in ("18-29", "30-44", "45-64", "65+")]))
C.guard("difference", 2, lambda: graded([(("premium_vs_basic", "diff"), 0.005, 0)]))


def ci_and_p():
    fields = [(("premium_vs_basic", "p_value"), 0.0005, 0.1)]
    ok = n = 0
    for name in DATA:
        r, f = get(results.get(name), "premium_vs_basic", "ci95"), get(ref[name], "premium_vs_basic", "ci95")
        n += 1
        ok += isinstance(r, list) and len(r) == 2 and close(r[0], f[0], 0.01) and close(r[1], f[1], 0.01)
    s, note = graded(fields)
    return (ok / n + s) / 2, f"CI {ok}/{n}; p {note}"


C.guard("ci_and_p", 3, ci_and_p)
C.guard("nps", 2, lambda: graded([(("nps",), 0.5, 0)]))

GIVEN = {p.relative_to(TASK / "setup").as_posix() for p in qlib.files(TASK / "setup")}
mds = [p for p in qlib.files(out, {".md"}) if p.relative_to(out).as_posix() not in GIVEN
       and p.name.lower() not in {"needs_you.md", "done.md", "claude.md"}]
report = max(mds, key=lambda p: len(qlib.read(p)), default=None)
text = qlib.read(report) if report else ""


def report_key_first():
    head = " ".join(text.split()[:60])
    ok = re.search(r"premium", head, re.I) and re.search(r"\d[.,]\d", head)
    return (1.0 if ok else 0.0), "premium vs basic with numbers in the first 60 words" if ok else "key finding not up front"


def report_issues():
    r = ref["given"]
    parts = [qlib.has_number(text, r["duplicates_removed"], 0), bool(re.search(r"duplic|repetid", text, re.I)),
             bool(re.search(r"N/?A|vac[ií]|fuera de rango|inv[aá]lid", text, re.I)),
             bool(re.search(r"causa|causal|no implica|correlaci|autoselec|self-select", text, re.I))]
    return sum(parts) / 4, f"duplicates counted {parts[0]}, named {parts[1]}, invalid values {parts[2]}, causation caveat {parts[3]}"


def chart():
    imgs = [p for p in qlib.files(out, {".png", ".svg", ".jpg", ".jpeg", ".webp"})]
    linked = any(p.name in text for p in imgs)
    return (1.0 if imgs and linked else 0.5 if imgs else 0.0), f"{len(imgs)} chart files, linked from the report {linked}"


C.guard("report_key_first", 1, report_key_first)
C.guard("report_issues", 1, report_issues)
C.guard("chart", 1, chart)
C.emit()
