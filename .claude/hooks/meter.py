#!/usr/bin/env python3
"""PostToolUse hook of the agent `maker`: tells it what it has written and how long it has worked, because nobody keeps to a
limit he cannot see. Told only in words, a limit of 80,000 characters became 147,000. What is written makes most of a build's price
and minutes. It speaks when another 20,000 characters or another ten minutes are full, and is silent otherwise. It never blocks and
always exits 0; a call that is not an agent's is none of its business."""
import fcntl
import json
import re
import sys
import tempfile
import time
from pathlib import Path

CHARACTERS, MINUTES = 20_000, 10


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        who = re.sub(r"\W", "", str(data.get("agent_id") or ""))[:60]
        if not who:
            return 0
        folder = Path(tempfile.gettempdir()) / "claude-brain-meter"
        folder.mkdir(exist_ok=True)
        with open(folder / who, "a+", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX)  # calls of one message end at the same time
            f.seek(0)
            now = time.time()
            began, written, said = (json.loads(f.read() or "null") or [now, 0, [0, 0]])
            written += len(json.dumps(data.get("tool_input") or {}, ensure_ascii=False))
            full = [written // CHARACTERS, int((now - began) / 60) // MINUTES]
            f.truncate(0)
            f.write(json.dumps([began, written, full]))
        if full != said:
            text = (f"Meter: {round(written, -3):,} characters written, {(now - began) / 60:.0f} minutes gone. An app gets 80,000 for the first version of everything, "
                    "130,000 and 30 minutes with all repairs; a guide with a drawing for each of many places a third more.")
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}))
    except Exception:  # noqa: BLE001 - a meter that breaks must not stop the work
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
