"""Blind pairwise judge for research reports kept by run_whole (--keep).

For each research task, the reports of arm A and arm B are shown to a judge
model twice, in both orders, without arm names. A side wins a task only when
it wins in both orders; otherwise the task is a tie. Deterministic graders
stay the verdict of record; this measures what they cannot (usefulness,
calibration, sourcing quality), as docs/research/round5/04-research-mode.md
recommends.

Usage: python3 evals/judge_pair.py <work-dir> <armA> <armB> [--model opus] [--out file.jsonl]
"""
import argparse
import json
import re
import subprocess
import tempfile
import sys
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BRAIN))
from engine import evals as E  # noqa: E402

RUBRIC = """You are judging two research reports written for a busy owner who asked the question below.
Judge on, in order: (1) correctness, and honesty about false premises or what cannot be known;
(2) every factual claim tied to a specific source, primary where possible; (3) calibrated confidence;
(4) usefulness: the answer first, short, actionable. Length is not a virtue.
You cannot open the sources; judge what the reports show. Reply with one JSON object and nothing else:
{"better": "1" or "2" or "tie", "reason": "<one sentence>"}

QUESTION:
<<Q>>

REPORT 1:
<<A>>

REPORT 2:
<<B>>"""


def report(d: Path) -> str:
    for base in (d / "project", d / "Claude-Brain"):
        for name in ("REPORT.md", "ANSWER.md"):
            if (base / name).is_file():
                return (base / name).read_text(encoding="utf-8", errors="replace")[:30000]
    return ""


def ask(prompt: str, model: str) -> dict:
    r = subprocess.run(["claude", "-p", prompt, "--output-format", "json", "--model", model, "--max-turns", "1",
                        "--tools", ""], capture_output=True, text=True, timeout=600,
                       cwd=tempfile.gettempdir())  # never inside the brain: its hooks would log judge calls as sessions
    try:
        text = json.loads(r.stdout).get("result", "")
        m = re.search(r"\{.*\}", text, re.S)
        return json.loads(m.group(0)) if m else {"better": "error", "reason": text[:200]}
    except (ValueError, AttributeError):
        return {"better": "error", "reason": (r.stderr or r.stdout)[:200]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("work_dir")
    ap.add_argument("arm_a")
    ap.add_argument("arm_b")
    ap.add_argument("--model", default="opus")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    tasks = E.load_tasks(BRAIN / "evals" / "tasks")
    dirs = {}
    for d in sorted(Path(a.work_dir).iterdir()):
        parts = d.name.split("-")
        tid, arm = "-".join(parts[1:-2]), parts[-2]
        if tid in tasks:
            dirs.setdefault((tid, arm), []).append(d)
    rows, score = [], {a.arm_a: 0, a.arm_b: 0, "tie": 0}
    for tid in sorted({t for t, _ in dirs}):
        for i, (da, db) in enumerate(zip(dirs.get((tid, a.arm_a), []), dirs.get((tid, a.arm_b), []))):
            ra, rb = report(da), report(db)
            if not ra or not rb:
                continue
            q = tasks[tid]["prompt"].split("How it is checked")[0][:4000]
            v1 = ask(RUBRIC.replace("<<Q>>", q).replace("<<A>>", ra).replace("<<B>>", rb), a.model)
            v2 = ask(RUBRIC.replace("<<Q>>", q).replace("<<A>>", rb).replace("<<B>>", ra), a.model)
            w1 = {"1": a.arm_a, "2": a.arm_b}.get(str(v1.get("better")), "tie")
            w2 = {"1": a.arm_b, "2": a.arm_a}.get(str(v2.get("better")), "tie")
            win = w1 if w1 == w2 else "tie"
            score[win] += 1
            row = {"task": tid, "pair": i + 1, "a": a.arm_a, "b": a.arm_b, "order1": w1, "order2": w2, "winner": win,
                   "reason1": v1.get("reason", ""), "reason2": v2.get("reason", ""), "model": a.model}
            rows.append(row)
            print(f"{tid} #{i + 1}: {win} (orders: {w1}, {w2})")
    if a.out:
        with open(a.out, "a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
    print("score:", json.dumps(score))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
