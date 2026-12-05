#!/usr/bin/env python3
"""SessionStart hook: tell the new chat about work an earlier chat saved to a
side branch but never committed (``state.restore_hints``). What it prints is
added to the chat's context. It never blocks and always exits 0.

The other half of the Stop hook's autosave: in the overnight container-loss
test (5 Dec) a new chat given only "Continue." saw an empty project and
stopped, so the restore hint must reach it without any command being run.

It also leaves a per-session marker (``engine.hookstate``) so `brain boot`
can say whether hooks run in this chat. Installed at user level (`brain hooks
install --user`) it runs in every session: it finds the brain from its own
path and does nothing in a session outside the folder that holds the brain.
"""
import contextlib
import io
import json
import sys
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]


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
        sid = data.get("session_id") or ""
        hookstate.mark_active(sid, "SessionStart")
        if not hookstate.once(sid, "SessionStart", str(data.get("source") or "")):
            return 0
        from engine import state
        with contextlib.redirect_stdout(io.StringIO()):
            lines = state.restore_hints(BRAIN)
        for line in lines:
            print(line)
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
