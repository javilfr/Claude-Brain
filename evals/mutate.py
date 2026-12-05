#!/usr/bin/env python3
"""Mutation testing for the brain's engine (standard library only).

Plants one small bug at a time in a module (a flipped comparison, a swapped
boolean operator, a negated condition, an off-by-one constant, a dropped
`not`), runs the tests that cover that module, and records whether the tests
caught it. The share caught is the suite's real strength on that module,
which line coverage cannot show.

Usage: python3 evals/mutate.py <module> [<module> ...] [--per 15] [--seed 1]
       [--tests tests.test_core,tests.test_fixtures] [--out results.jsonl]
Each module is restored after every mutant, even on interrupt.
"""
import argparse
import ast
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The tests that exercise each module. A mutant is run against these only,
# which keeps a run to seconds; the full suite is the release gate.
DEFAULT_TESTS = {
    "req": "tests.test_core tests.test_fixtures tests.test_rehearsal",
    "gate": "tests.test_core tests.test_fixtures tests.test_rehearsal",
    "state": "tests.test_core tests.test_fixtures tests.test_rehearsal tests.test_hygiene",
    "contract": "tests.test_core tests.test_fixtures tests.test_rehearsal",
    "detect": "tests.test_core tests.test_fixtures tests.test_hygiene tests.test_rehearsal",
    "recall": "tests.test_recall",
    "ledger": "tests.test_ledger",
    "learn": "tests.test_learn tests.test_origins",
    "items": "tests.test_learn tests.test_origins tests.test_recall",
    "guard": "tests.test_guard",
    "common": "tests.test_core tests.test_hygiene",
    "outcomes": "tests.test_outcomes",
    "mlearn": "tests.test_mlearn",
    "hr": "tests.test_hr",
}

SWAP_CMP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.GtE, ast.GtE: ast.Lt,
            ast.Gt: ast.LtE, ast.LtE: ast.Gt, ast.In: ast.NotIn, ast.NotIn: ast.In,
            ast.Is: ast.IsNot, ast.IsNot: ast.Is}


def sites(tree):
    """Every place a mutation can go: (kind, node, detail)."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                if type(op) in SWAP_CMP:
                    out.append(("cmp", node, i))
        elif isinstance(node, ast.BoolOp):
            out.append(("boolop", node, None))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            out.append(("drop-not", node, None))
        elif isinstance(node, ast.If):
            out.append(("negate-if", node, None))
        elif isinstance(node, ast.Constant) and type(node.value) is int and not isinstance(node.value, bool):
            out.append(("int", node, None))
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            out.append(("bool", node, None))
        elif isinstance(node, ast.Return) and node.value is not None:
            out.append(("return-none", node, None))
    return out


class Dropper(ast.NodeTransformer):
    def __init__(self, target):
        self.target = target

    def visit_UnaryOp(self, node):
        self.generic_visit(node)
        return node.operand if node is self.target else node


def mutate(src: str, rng: random.Random, used: set):
    """(mutated source, description) or (None, None) when no fresh site is left."""
    tree = ast.parse(src)
    cand = [s for s in sites(tree) if (s[0], s[1].lineno, s[1].col_offset, s[2]) not in used]
    # Skip docstring-adjacent and type-only noise: only code inside functions.
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    spans = [(f.lineno, getattr(f, "end_lineno", f.lineno)) for f in funcs]
    cand = [s for s in cand if any(a < s[1].lineno <= b for a, b in spans)]
    if not cand:
        return None, None
    kind, node, detail = rng.choice(cand)
    used.add((kind, node.lineno, node.col_offset, detail))
    line = node.lineno
    if kind == "cmp":
        old = node.ops[detail]
        node.ops[detail] = SWAP_CMP[type(old)]()
        desc = f"{type(old).__name__}->{type(node.ops[detail]).__name__}"
    elif kind == "boolop":
        node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
        desc = "and<->or"
    elif kind == "drop-not":
        tree = Dropper(node).visit(tree)
        desc = "drop not"
    elif kind == "negate-if":
        node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
        desc = "negate if"
    elif kind == "int":
        node.value = node.value + (1 if node.value <= 1 else -1)
        desc = "int off-by-one"
    elif kind == "bool":
        node.value = not node.value
        desc = "flip bool"
    else:
        node.value = ast.Constant(value=None)
        desc = "return None"
    ast.fix_missing_locations(tree)
    return ast.unparse(tree), f"line {line}: {desc}"


def run_tests(tests: str, timeout: int) -> str:
    env = {"BRAIN_NO_NETWORK": "1", "PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(Path.home())}
    try:
        r = subprocess.run([sys.executable, "-m", "unittest", "-q", *tests.split()], cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "killed-timeout"
    return "survived" if r.returncode == 0 else "killed"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("modules", nargs="+")
    ap.add_argument("--per", type=int, default=15)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tests", default="")
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    out = Path(a.out) if a.out else None
    summary = {}
    for mod in a.modules:
        path = ROOT / "engine" / f"{mod}.py"
        original = path.read_text()
        tests = a.tests.replace(",", " ") or DEFAULT_TESTS.get(mod, "tests")
        base = run_tests(tests, a.timeout)
        if base != "survived":
            print(f"{mod}: the tests fail before any mutation; skipped")
            continue
        rng, used, rows = random.Random(f"{a.seed}-{mod}"), set(), []
        try:
            for _ in range(a.per):
                src, desc = mutate(original, rng, used)
                if src is None:
                    break
                path.write_text(src)
                t0 = time.time()
                verdict = run_tests(tests, a.timeout)
                rows.append({"module": mod, "mutant": desc, "verdict": verdict, "seconds": round(time.time() - t0, 1)})
                if out:
                    with out.open("a") as f:
                        f.write(json.dumps(rows[-1]) + "\n")
        finally:
            path.write_text(original)
        killed = sum(r["verdict"].startswith("killed") for r in rows)
        summary[mod] = (killed, len(rows))
        print(f"{mod}: caught {killed} of {len(rows)} planted bugs"
              + "".join(f"\n  survived {r['mutant']}" for r in rows if r["verdict"] == "survived"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
