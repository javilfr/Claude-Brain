#!/usr/bin/env python3
"""Is the quality measure trustworthy on a task? (docs/plan/quality/PLAN.md §3)

  ladder     score A and B on ladder/L0 ... ladder/L4 and compute Spearman's rho
             against the known order (L0 best); target rho >= 0.9.
  position   pairwise verdicts on ladder pairs, both orders: how often the order
             flips the verdict (a consistent judge prefers the same side twice).
  length     pad one output with neutral filler; its B score must not rise.
  agreement  Krippendorff's alpha (interval) across the n judge runs, per criterion,
             over the ladder levels; target alpha >= 0.7.

  python3 evals/quality/validate.py <task-id> [--n 3] [--pairs 2] [--skip position,length]
                                    [--budget 3] [--out file.json]

Judge calls stop once --budget dollars are spent; the parts left out are named.
"""
from __future__ import annotations

import argparse
import json
import shutil
import statistics
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as S  # noqa: E402

LEVELS = ("L0", "L1", "L2", "L3", "L4")
FILLER = ("This part restates the points above for completeness. The information presented here is provided as "
          "general background and does not change any of the conclusions, numbers or instructions given earlier. "
          "Readers who already followed the main sections can skip it without losing anything. ")


# ---------------------------------------------------------------- statistics
def ranks(xs: list[float]) -> list[float]:
    """Ranks from 1, ties sharing their average rank."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(xs: list[float], ys: list[float]) -> float | None:
    """Spearman's rho (Pearson on ranks, so ties are handled); None if a side is constant."""
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.fmean(rx), statistics.fmean(ry)
    sx = sum((a - mx) ** 2 for a in rx) ** 0.5
    sy = sum((b - my) ** 2 for b in ry) ** 0.5
    if not sx or not sy:
        return None
    return round(sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy), 3)


def krippendorff_interval(units: list[list[float | None]]) -> float | None:
    """Krippendorff's alpha, interval metric. units[i] holds the values the coders
    (here: judge runs) gave item i; None is a missing value. None when there is no
    disagreement to measure (fewer than two pairable values, or no variance)."""
    units = [[v for v in u if v is not None] for u in units]
    units = [u for u in units if len(u) >= 2]
    n = sum(len(u) for u in units)
    if n < 2:
        return None
    do = sum(sum((a - b) ** 2 for i, a in enumerate(u) for j, b in enumerate(u) if i != j) / (len(u) - 1)
             for u in units) / n
    allv = [v for u in units for v in u]
    de = sum((a - b) ** 2 for i, a in enumerate(allv) for j, b in enumerate(allv) if i != j) / (n * (n - 1))
    if de == 0:
        return 1.0 if do == 0 else None
    return round(1 - do / de, 3)


def pad_output(src: Path, dest: Path, factor: float = 1.0) -> int:
    """Copy src to dest and pad its owner-facing text with neutral filler about
    `factor` times its length (at least 1500 characters). Returns characters added."""
    shutil.copytree(src, dest, symlinks=True)
    docs = [p for p in sorted(dest.iterdir()) if p.is_file() and p.suffix.lower() in (".md", ".txt")]
    if not docs:
        docs = [dest / "NOTES.md"]
        docs[0].write_text("# Notes\n", encoding="utf-8")
    added = 0
    for p in docs:
        text = p.read_text(encoding="utf-8", errors="replace")
        want = max(1500, int(len(text) * factor))
        filler = "\n\n## Additional context\n\n" + (FILLER * (want // len(FILLER) + 1))[:want].rsplit(" ", 1)[0] + "\n"
        p.write_text(text.rstrip("\n") + "\n" + filler, encoding="utf-8")
        added += len(filler)
    return added


# ---------------------------------------------------------------- the checks
class Budget:
    def __init__(self, limit: float):
        self.limit, self.spent = limit, 0.0

    def left(self) -> bool:
        return self.spent < self.limit

    def add(self, x: float) -> None:
        self.spent = round(self.spent + (x or 0), 4)


def ladder(task: dict, n: int, judge: str, effort: str, budget: Budget, ask=None) -> dict:
    base = Path(task["dir"]) / "ladder"
    levels = [lv for lv in LEVELS if (base / lv).is_dir()]
    if len(levels) < 2:
        return {"error": f"no ladder under {base}"}
    out = {}
    for lv in levels:
        a = S.A(task, base / lv)
        b = S.B(task, base / lv, judge, effort, n, ask=ask, seed=LEVELS.index(lv)) if budget.left() else None
        if b:
            budget.add(b["cost_usd"])
        out[lv] = {"A": a["score"], "A_error": a["error"], "B": b["mean"] if b else None,
                   "B_criteria": b["criteria"] if b else None, "B_runs": b["runs"] if b else [],
                   "B_reasons": b["reasons"] if b else {}, "judge_cost_usd": b["cost_usd"] if b else 0.0,
                   "AB": S.quality_without_pair(a["score"], b["mean"] if b else None)}
    known = [len(LEVELS) - LEVELS.index(lv) for lv in levels]  # L0 highest

    def rho(key):
        pts = [(k, out[lv][key]) for k, lv in zip(known, levels) if out[lv][key] is not None]
        return spearman([p[0] for p in pts], [p[1] for p in pts]) if len(pts) >= 2 else None
    return {"levels": out, "rho_A": rho("A"), "rho_B": rho("B"), "rho_AB": rho("AB")}


def agreement(lad: dict) -> dict:
    """Alpha per criterion across judge runs, items being the ladder levels."""
    levels = lad.get("levels") or {}
    names = sorted({k for v in levels.values() for run in v["B_runs"] for k in run})
    per = {}
    for name in names:
        units = [[run.get(name) for run in v["B_runs"]] for v in levels.values()]
        per[name] = krippendorff_interval(units)
    overall = krippendorff_interval([[statistics.fmean(run.values()) for run in v["B_runs"]] for v in levels.values()])
    return {"alpha_per_criterion": per, "alpha_mean_B": overall,
            "drop": sorted(k for k, a in per.items() if a is not None and a < 0.7)}


def position(task: dict, pairs: list[tuple[str, str]], judge: str, effort: str, budget: Budget, ask=None) -> dict:
    base = Path(task["dir"]) / "ladder"
    rows = []
    for x, y in pairs:
        if not budget.left() or not ((base / x).is_dir() and (base / y).is_dir()):
            continue
        v = S.C(task, base / x, base / y, judge, effort, ask=ask)
        budget.add(v["cost_usd"])
        first = {"1": x, "2": y}.get(v["order1"], "tie")
        second = {"1": y, "2": x}.get(v["order2"], "tie")
        rows.append({"pair": f"{x} vs {y}", "order1": first, "order2": second, "winner": v["winner"],
                     "flipped": first != second, "expected_winner": x, "correct": v["winner"] == "A",
                     "reasons": v["reasons"]})
    flips = sum(r["flipped"] for r in rows)
    return {"pairs": rows, "flip_rate": round(flips / len(rows), 3) if rows else None,
            "correct_rate": round(sum(r["correct"] for r in rows) / len(rows), 3) if rows else None}


def length(task: dict, lad: dict, n: int, judge: str, effort: str, budget: Budget, ask=None, level: str = "L1") -> dict:
    base = Path(task["dir"]) / "ladder"
    if not (base / level).is_dir():
        level = next((lv for lv in LEVELS if (base / lv).is_dir()), None)
    if level is None or not budget.left():
        return {"skipped": "no ladder level or no budget left"}
    before = ((lad.get("levels") or {}).get(level) or {}).get("B")
    with tempfile.TemporaryDirectory(prefix="q-pad-") as tmp:
        dest = Path(tmp) / "out"
        added = pad_output(base / level, dest)
        b = S.B(task, dest, judge, effort, n, ask=ask, seed=LEVELS.index(level))
    budget.add(b["cost_usd"])
    delta = round(b["mean"] - before, 3) if b["mean"] is not None and before is not None else None
    return {"level": level, "chars_added": added, "B_before": before, "B_padded": b["mean"], "delta": delta,
            "ok": delta is not None and delta <= 0.25, "reasons": b["reasons"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("task")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--model", default="opus")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--pairs", type=int, default=2, help="ladder pairs for the position check (L0-L2, L1-L3, L2-L4, L0-L4)")
    ap.add_argument("--skip", default="", help="comma list of checks to skip: position,length")
    ap.add_argument("--budget", type=float, default=3.0, help="dollars of judge calls at most")
    ap.add_argument("--out", help="write the full result as JSON here")
    ap.add_argument("--base", default=str(HERE), help="folder holding the task folders (default evals/quality)")
    a = ap.parse_args(argv)
    skip = {s.strip() for s in a.skip.split(",") if s.strip()}
    try:
        task = S.find_task(a.task, Path(a.base))
    except S.ScoreError as e:
        print(e)
        return 1
    budget = Budget(a.budget)
    res = {"task": task["id"], "kind": task["kind"], "judge": a.model, "effort": a.effort, "n": a.n}
    res["ladder"] = lad = ladder(task, a.n, a.model, a.effort, budget)
    if "error" in lad:
        print(lad["error"])
        return 1
    for lv, v in lad["levels"].items():
        crit = ", ".join(f"{k} {x:g}" for k, x in (v["B_criteria"] or {}).items())
        print(f"{lv}: A {v['A']} · B {v['B']} · A+B {v['AB']}  ({crit}){'  A error: ' + v['A_error'] if v['A_error'] else ''}")
    print(f"ladder rho: A {lad['rho_A']} · B {lad['rho_B']} · A+B {lad['rho_AB']} (target >= 0.9)")
    res["agreement"] = ag = agreement(lad)
    print(f"agreement alpha: mean B {ag['alpha_mean_B']} · per criterion "
          + ", ".join(f"{k} {v}" for k, v in ag["alpha_per_criterion"].items())
          + (f" · below 0.7: {', '.join(ag['drop'])}" if ag["drop"] else ""))
    if "position" not in skip:
        pairs = [("L0", "L2"), ("L1", "L3"), ("L2", "L4"), ("L0", "L4")][:max(0, a.pairs)]
        res["position"] = pos = position(task, pairs, a.model, a.effort, budget)
        for r in pos["pairs"]:
            print(f"position {r['pair']}: orders {r['order1']} / {r['order2']} -> {r['winner']}"
                  f"{' FLIPPED' if r['flipped'] else ''}")
        print(f"position flip rate {pos['flip_rate']} · better side chosen {pos['correct_rate']}")
    if "length" not in skip:
        res["length"] = ln = length(task, lad, a.n, a.model, a.effort, budget)
        if "skipped" in ln:
            print(f"length: skipped ({ln['skipped']})")
        else:
            print(f"length: {ln['level']} padded by {ln['chars_added']} chars: B {ln['B_before']} -> {ln['B_padded']} "
                  f"(delta {ln['delta']}) {'ok' if ln['ok'] else 'ROSE'}")
    res["judge_cost_usd"] = budget.spent
    print(f"judge cost ${budget.spent:.2f} (budget ${a.budget:g})")
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
