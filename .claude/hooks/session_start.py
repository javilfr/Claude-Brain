#!/usr/bin/env python3
"""SessionStart hook. What it prints is added to the chat's context.

- A new or resumed chat is told about work an earlier chat saved but this
  checkout lacks (``state.restore_hints``): in the container-loss test (5 Dec)
  a chat given only "Continue." saw an empty project and stopped.
- A chat whose context was just compacted gets the position from disk
  (``state.resume_lines``): a summary drops limits he stated and what the
  other chats are doing (audit, 22 Dec). Chats with two repositories load no
  repository hooks; there CLAUDE.md asks for `brain resume`, and a chat did it
  by itself. The header of a skill cannot do it: Claude Code 2.1.354 registers
  SessionStart and PreCompact from there but never runs them (tried 22 Dec).

It also sets how large the chat may grow (``engine.size``), and leaves a
per-session marker (``engine.hookstate``) so `brain boot` can say whether hooks
run in this chat. It never blocks and always exits 0.
Registered twice it speaks once; it finds the brain from its own path and does
nothing in a session outside the folder that holds the brain.
"""
import contextlib
import io
import json
import os
import sys
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]


def after_compaction(sid: str) -> list[str]:
    from engine import common as c
    from engine import said, state
    out = []
    for project in state._request_targets(BRAIN, None)[:1]:
        said.sync(project, sid)
        out = ["Your context was just compacted. Where the work stands, from disk:", *state.resume_lines(project),
               "Before the next edit read again what you were working from: your brief or .brain/PLAN.md, and the "
               "decisions it rests on. "
               f"Any time: `python3 {c.BRAIN_ROOT / 'bin' / 'brain'} resume`"]
    return out


def main() -> int:
    try:
        try:
            data = json.loads(sys.stdin.read() or "{}") if not sys.stdin.isatty() else {}
        except ValueError:
            data = {}
        data = data if isinstance(data, dict) else {}
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
        from engine import hookstate
        if not hookstate.relevant(BRAIN, data):
            return 0
        sid, source = data.get("session_id") or "", str(data.get("source") or "")
        hookstate.mark_active(sid, "SessionStart")
        key = source
        if source == "compact":  # every compaction counts, a second registration does not
            try:
                key += f":{os.stat(data.get('transcript_path') or '').st_size}"
            except OSError:
                pass
        if not hookstate.once(sid, "SessionStart", key):
            return 0
        from engine import size, state
        with contextlib.redirect_stdout(io.StringIO()):
            size.keep()
            lines = after_compaction(sid) if source == "compact" else state.restore_hints(BRAIN)
        for line in lines:
            print(line)
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
