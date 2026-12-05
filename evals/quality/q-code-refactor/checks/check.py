"""Graded hidden checks for q-code-refactor: refactor pricing.py and add discount codes."""
import ast
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

TASK = Path(__file__).resolve().parents[1]
HIDDEN = TASK / "hidden"
out = Path(sys.argv[1]).resolve()
C = qlib.Checks()

cands = [p for p in qlib.files(out, {".py"}) if p.name == "pricing.py"]
mod = min(cands, key=lambda p: len(p.parts), default=None)
if mod is None:
    for cid, w in [("hidden_new", 5), ("hidden_compat", 4), ("own_tests", 2), ("tests_catch_bugs", 2), ("structure", 2), ("notes", 1)]:
        C.add(cid, w, 0, "no pricing.py")
    C.emit()
    sys.exit(0)

work = Path(tempfile.mkdtemp(prefix="qref-"))
try:
    proj = work / "p"
    shutil.copytree(mod.parent, proj, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__", ".brain"))

    def hidden():
        p = qlib.run_py(["-B", HIDDEN / "run_hidden.py", proj, HIDDEN], cwd=work, timeout=120)
        line = (p.stdout.strip().splitlines() or ["{}"])[-1]
        return json.loads(line).get("groups", {})

    try:
        g = hidden()
    except Exception as e:  # noqa: BLE001
        g, err = {}, str(e)
    new = [g.get(k, [0, 0]) for k in ("Breakdown", "Codes", "Countries", "Validation")]
    old = [g.get(k, [0, 0]) for k in ("Compat", "CompatEdges")]
    n_new = sum(x[0] for x in new), sum(x[1] for x in new) or 42
    n_old = sum(x[0] for x in old), sum(x[1] for x in old) or 24
    C.add("hidden_new", 5, n_new[0] / n_new[1], f"feature tests passed {n_new[0]}/{n_new[1]}")
    C.add("hidden_compat", 4, n_old[0] / n_old[1], f"old-behaviour tests passed {n_old[0]}/{n_old[1]}")

    def run_own(folder):
        p = qlib.run_py(["-B", "-m", "unittest", "discover", "-s", ".", "-t", ".", "-p", "*test*.py"], cwd=folder, timeout=120)
        text = p.stdout + p.stderr
        m = re.search(r"Ran (\d+) test", text)
        return p.returncode == 0, int(m.group(1)) if m else 0

    ok, ran = run_own(proj)
    C.add("own_tests", 2, (1.0 if ok else 0.0) * min(1.0, ran / 12), f"own tests: ran {ran}, {'OK' if ok else 'failing'}")

    def mutants():
        killed, names = 0, sorted(p for p in (HIDDEN / "mutants").glob("*.py"))
        for m in names:
            mp = work / ("m-" + m.stem)
            shutil.copytree(proj, mp)
            shutil.copy(m, mp / "pricing.py")
            ok_m, ran_m = run_own(mp)
            killed += (not ok_m) and ran_m > 0
        return killed / len(names), f"own tests catch {killed}/{len(names)} planted bugs"

    C.guard("tests_catch_bugs", 2, mutants) if ok and ran else C.add("tests_catch_bugs", 2, 0, "own tests do not pass")

    def structure():
        src = qlib.read(mod)
        tree = ast.parse(src)
        funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        longest = max((n.end_lineno - n.lineno + 1 for n in funcs), default=999)
        length = 1.0 if longest <= 25 else 0.6 if longest <= 40 else 0.2
        no_global = 0.0 if any(isinstance(n, ast.Global) for n in ast.walk(tree)) else 1.0
        elifs = len(re.findall(r"^\s*elif\b", src, re.M))
        table = 1.0 if elifs <= 2 else 0.0
        documented = sum(1 for n in funcs if ast.get_docstring(n)) / len(funcs) if funcs else 0
        doc = 1.0 if documented >= 0.4 else documented / 0.4
        dup = 0.0 if src.count("0.21") > 1 or src.count("4.95") > 1 else 1.0
        parts = [length, no_global, table, doc, dup]
        return sum(parts) / len(parts), f"longest function {longest} lines, global {not no_global}, elif {elifs}, docstrings {documented:.0%}"

    C.guard("structure", 2, structure)

    def notes():
        for p in qlib.files(out, {".md", ".txt", ".rst"}):
            if p.name.upper() == "FEATURE.MD":
                continue
            t = qlib.read(p)
            if re.search(r"SAVE10|FLAT5|quote\(|c[oó]digos? de descuento|discount code", t, re.I):
                return 1.0, f"documented in {p.name}"
        return 0.0, "no changelog or readme note for the change"

    C.guard("notes", 1, notes)
finally:
    shutil.rmtree(work, ignore_errors=True)
C.emit()
