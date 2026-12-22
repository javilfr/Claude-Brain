#!/usr/bin/env python3
"""Stop hook: save unsaved project work to its side branch, then record this
session's real token use into the brain's inbox (the same capture as
`brain close`), quietly.

Saving comes first and does not depend on the token capture: a container can
be lost after any turn, and the overnight test (5 Dec) showed that a rule to
checkpoint is not followed on its own. Each changed git project beside the
brain gets a snapshot pushed to ``brain/wip/<session>`` (``state.autosave``).

It never blocks and never prints: it always exits 0, and it does nothing when
``stop_hook_active`` is set (Claude is already continuing because of a stop
hook). Capture is keyed by session id, so running after every turn simply
refreshes the same records. Installed at user level it acts only inside the
folder that holds the brain, and once per turn when registered twice.
``BRAIN_NO_CAPTURE=1`` (set by evaluation harnesses for their ``claude -p``
calls) skips the capture; saving still runs.
"""
import contextlib
import io
import json
import os
import sys
import time
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        if not isinstance(data, dict) or data.get("stop_hook_active"):
            return 0
        sid, transcript = data.get("session_id"), data.get("transcript_path")
        if not isinstance(sid, str) or not sid:
            return 0
        if not isinstance(transcript, str) or not Path(transcript).is_file():
            transcript = ""
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
        from engine import hookstate
        if not hookstate.relevant(BRAIN, data):
            return 0
        hookstate.mark_active(sid, "Stop")
        key = f"{transcript}:{Path(transcript).stat().st_size}" if transcript else repr(time.time())
        if not hookstate.once(sid, "Stop", key):
            return 0
        try:
            from engine import state
            with contextlib.redirect_stdout(io.StringIO()):
                state.save_words(BRAIN, sid)  # what he typed while this turn was running
                state.autosave(BRAIN, sid)
        except Exception:  # saving must never block the session or the capture
            pass
        if not transcript or os.environ.get("BRAIN_NO_CAPTURE") == "1":
            return 0  # harness calls (evals, replays) are not working sessions
        from engine import common as c
        from engine import land, ledger
        main_path = Path(transcript)
        subdir = main_path.parent / main_path.stem / "subagents"
        subs = sorted(subdir.rglob("agent-*.jsonl")) if subdir.is_dir() else []  # workflow agents are deeper
        project = c.resolve_project(None, BRAIN)
        if project is not None and not c.is_managed(project):
            project = None
        with contextlib.redirect_stdout(io.StringIO()):
            made = ledger.capture(BRAIN, sid, main_path, subs, project)
        # The next close lands this record. Until then it must not look like unsaved work: in a chat that has only
        # the brain, the cloud's own Stop hook would send Claude round again after every answer.
        land.hide(BRAIN, [Path(made["inbox"]).resolve().relative_to(BRAIN).as_posix()])
    except Exception:  # never block the session
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
