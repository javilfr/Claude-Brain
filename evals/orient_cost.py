#!/usr/bin/env python3
"""Where a long project's turns go: classify the tool calls saved by
`run_whole.py --save-raw` (the *.tools.json traces) per arm and chat.

  python3 evals/orient_cost.py evals/runs/e23orient.raw

Categories (first match wins, per call): orient (boot, git status/branch/log/
ls-tree/show, ls, reading notes), check (tests, browsers, servers), write
(heredocs, Write, Edit), read (cat/head/Read of other files), commit (git
add/commit/push/merge/checkout), agent (a helper), other. Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

NOTES = r"(DONE\.md|PROGRESS\.md|DECISIONS\.md|NOTES\.md|features\.json|checks\.jsonl|DEAD_ENDS\.md|REQUESTS\.md|SKILL\.md|CLAUDE\.md)"
RULES = [
    ("agent", lambda t, s: t in ("Agent", "Task")),
    ("write", lambda t, s: t in ("Write", "Edit", "MultiEdit") or re.search(r"cat\s*>+\s*\S+\s*<<|tee\s+\S+\s*<<|sed -i|python3 - <<", s)),
    ("check", lambda t, s: re.search(r"\bnode\b|playwright|pytest|unittest|brain check|http\.server|npm (run |)test|python3 \S*test\S*\.py|chromium", s)),
    ("orient", lambda t, s: re.search(r"brain boot|git (status|branch|log|ls-tree|show|diff --stat|fetch)|^\s*(cd \S+ && )?ls\b|cat [^|;&]*" + NOTES, s)
     or (t == "Read" and re.search(NOTES, s))),
    ("commit", lambda t, s: re.search(r"git (add|commit|push|merge|checkout)", s)),
    ("read", lambda t, s: t in ("Read", "Grep", "Glob") or re.search(r"\b(cat|head|tail|sed -n|grep)\b", s)),
]


def classify(call: dict) -> str:
    tool, text = call.get("tool") or "", call.get("input") or ""
    for name, rule in RULES:
        if rule(tool, text):
            return name
    return "other"


def summarise(raw: Path) -> dict:
    """{arm: {chat: {category: calls}}} summed over trials, with a trial count."""
    out: dict = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    for f in sorted(Path(raw).glob("*.tools.json")):
        m = re.match(r"(?P<task>[^.]+)\.(?P<arm>.+)\.(?P<trial>\d+)\.s(?P<s>\d+)\.tools\.json$", f.name)
        if not m:
            continue
        calls = json.loads(f.read_text(encoding="utf-8")) or []
        cell = out[m["arm"]][int(m["s"])]
        cell["_files"] += 1
        for call in calls:
            cell[classify(call)] += 1
    return out


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    cats = ["orient", "read", "write", "check", "commit", "agent", "other"]
    data = summarise(Path(argv[0]))
    print("| arm | chat | runs | " + " | ".join(cats) + " | calls per run |")
    print("|---|---|---|" + "---|" * len(cats) + "---|")
    for arm in sorted(data):
        for s in sorted(data[arm]):
            cell = data[arm][s]
            n = cell["_files"] or 1
            total = sum(cell[k] for k in cats)
            print(f"| {arm} | {s} | {cell['_files']} | " + " | ".join(f"{cell[k] / n:.1f}" for k in cats) + f" | {total / n:.1f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
