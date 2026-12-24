#!/usr/bin/env python3
"""Weekly replay: a fixed sample of the eval suite (one task per kind of work,
about 20 trials) on the current brain and the challenger
with the best record on matched trials, then import and consolidate so the scoreboard decides.

``--dry-run`` prints the sample, the challenger and the cost estimate without
calling Claude. The estimate is each task's mean recorded cost in
``evals/runs``; the sample is trimmed until it fits the budget (default $6).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import sys
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BRAIN))
sys.dont_write_bytecode = True

from engine import common as c  # noqa: E402
from engine import evals as E  # noqa: E402
from engine import mlearn  # noqa: E402

SPLITS = ("overnight", "heldout-whole")
CURRENT = "full"
DEFAULT_COST = 0.40   # per trial, when a task has no recorded run
TASKS_PER_ARM = 10
BUDGET = 6.0


def task_costs(root: Path) -> dict[str, float]:
    """Mean cost per trial of each task over every graded, non-infra run row."""
    acc: dict[str, list[float]] = {}
    for f in sorted((root / "evals" / "runs").glob("*.jsonl")):
        for r in c.read_jsonl(f):
            if isinstance(r, dict) and r.get("task") and not r.get("infra_error") and r.get("cost_usd") is not None:
                try:
                    acc.setdefault(str(r["task"]), []).append(float(r["cost_usd"]))
                except (TypeError, ValueError):
                    pass
    return {k: sum(v) / len(v) for k, v in acc.items() if v}


def challenger(rows: list[dict], root: Path, current: str = CURRENT) -> str:
    """The runnable arm with the best matched record against the current brain
    (wins minus losses, then pairs); a variant folder must exist to run it."""
    runnable = {p.name for p in (root / "evals" / "variants").iterdir() if p.is_dir()} | {"core"}
    best, key = "modes" if "modes" in runnable else "core", None
    for arm in sorted({r["arm"] for r in rows} - {current}):
        if arm not in runnable:
            continue
        v = mlearn.paired(rows, current, arm)
        if not v["pairs"]:
            continue
        k = (v["b_wins"] - v["a_wins"], v["pairs"])
        if key is None or k > key:
            best, key = arm, k
    return best


def sample(root: Path, costs: dict[str, float], per_arm: int = TASKS_PER_ARM, arms: int = 2,
           budget: float = BUDGET) -> list[dict]:
    """One task per kind of work (first id of each class), spread round
    robin over families with the cheapest kind first in each, trimmed until the whole replay fits the budget. Deterministic."""
    tasks = E.load_tasks(root / "evals" / "tasks")
    first: dict[str, dict] = {}
    for tid in sorted(tasks):
        t = tasks[tid]
        if t["split"] in SPLITS:
            first.setdefault(str(t.get("task_class") or tid), t)
    fams: dict[str, list[dict]] = {}
    for t in sorted(first.values(), key=lambda t: (costs.get(t["id"], DEFAULT_COST), t["id"])):
        fams.setdefault(str(t.get("family") or "-"), []).append(t)
    picked: list[dict] = []
    while len(picked) < per_arm and any(fams.values()):
        for f in sorted(fams):   # round robin over families, cheapest kind of work first in each
            if fams[f] and len(picked) < per_arm:
                picked.append(fams[f].pop(0))
    while picked and sum(costs.get(t["id"], DEFAULT_COST) for t in picked) * arms > budget:
        picked.pop()
    return [dict(id=t["id"], split=t["split"], task_class=t.get("task_class"), family=t.get("family"),
                 est=round(costs.get(t["id"], DEFAULT_COST), 3)) for t in picked]


def plan(root: Path = BRAIN, budget: float = BUDGET) -> dict:
    costs = task_costs(root)
    chal = challenger(mlearn.trial_rows(root), root)
    picked = sample(root, costs, budget=budget)
    arms = [CURRENT, chal]
    return {"arms": arms, "tasks": picked, "trials": len(picked) * len(arms),
            "estimate_usd": round(sum(t["est"] for t in picked) * len(arms), 2), "budget_usd": budget}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="replay_weekly.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="print the sample and cost estimate; do not call Claude")
    ap.add_argument("--budget", type=float, default=BUDGET)
    ap.add_argument("--root", default=str(BRAIN), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    root = Path(args.root)
    p = plan(root, args.budget)
    for t in p["tasks"]:
        print(f"{t['id']:<32} {t['task_class'] or '-':<20} {t['family'] or '-':<11} ~${t['est']:.2f}/trial")
    print(f"arms: {' vs '.join(p['arms'])} (challenger: best record on matched trials)")
    print(f"trials: {p['trials']} ({len(p['tasks'])} kinds of work x {len(p['arms'])} arms)")
    ok = p["estimate_usd"] < p["budget_usd"]
    print(f"cost estimate: ${p['estimate_usd']:.2f} (budget ${p['budget_usd']:.2f}: {'within' if ok else 'OVER'})")
    if args.dry_run:
        print("dry run: claude was not called")
        return 0 if ok else 1
    if not ok:
        return 1
    import run_whole as W
    name = "weekly-" + _dt.date.today().isoformat()
    for split in SPLITS:
        ids = [t["id"] for t in p["tasks"] if t["split"] == split]
        if not ids:
            continue
        argv2 = ["run", f"{name}-{split}", "--split", split, "--tasks", ",".join(ids), "--arms", ",".join(p["arms"]),
                 "--max-budget-usd", "1.5", "--import"]
        if p["arms"][1] not in W.ARMS:
            argv2 += ["--variant", f"{p['arms'][1]}={root / 'evals' / 'variants' / p['arms'][1]}"]
        code = W.main(argv2)
        if code:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
