#!/usr/bin/env python3
"""UserPromptSubmit hook (experiment E3d): the owner's message is saved into
every project beside the brain (`.brain/REQUESTS.md`, appended with the time)
and pushed to the chat's wip side branch before Claude does anything, so a
chat cut in its first minute still leaves the request (e3fix: the brain
orients first and a prose rule to write the request first was ignored).
It never blocks and always exits 0."""
import contextlib
import datetime
import io
import json
import sys
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        prompt, sid = str(data.get("prompt") or "").strip(), data.get("session_id")
        if not prompt or not isinstance(sid, str):
            return 0
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
        from engine import state
        when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        from engine import common as c
        for p in [d for d in c.sibling_dirs(BRAIN) if (d / ".git").exists()]:  # with or without a remote
            f = p / ".brain" / "REQUESTS.md"
            f.parent.mkdir(exist_ok=True)
            old = f.read_text(encoding="utf-8") if f.is_file() else "# Requests, as he wrote them\n"
            f.write_text(old + f"\n## {when}\n\n{prompt}\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            state.autosave(BRAIN, sid)
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
