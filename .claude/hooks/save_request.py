#!/usr/bin/env python3
"""UserPromptSubmit hook (plan item C2, proven as E3d): the owner's message is
appended, timestamped and with secrets stripped, to `.brain/REQUESTS.md` of a
brain-managed project or a new git project beside the brain, and the chat's
wip side branch is pushed where a remote exists, before Claude acts. An
unmanaged repository with history from before this chat, and the brain
itself, are never written. It prints nothing and always exits 0.

Installed at user level it runs in every session: it acts only inside the
folder that holds the brain, and only once per message even when both the
repository's and the user's settings register it (``engine.hookstate``)."""
import contextlib
import io
import json
import os
import sys
import time
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]


def _chat_start(data: dict) -> float | None:
    t = data.get("transcript_path")
    try:
        if t and os.path.exists(t):
            return os.stat(t).st_ctime - 60
    except OSError:
        pass
    # The first message can arrive before the transcript file exists: the chat
    # is starting now, so a project whose history began in the last two
    # minutes is this chat's new project (two-repo trial 3a, 5 Dec).
    return time.time() - 120


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        prompt, sid = str(data.get("prompt") or "").strip(), data.get("session_id")
        if not prompt or not isinstance(sid, str):
            return 0
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
        from engine import hookstate
        if not hookstate.relevant(BRAIN, data):
            return 0
        hookstate.mark_active(sid, "UserPromptSubmit")
        if not hookstate.once(sid, "UserPromptSubmit", prompt):
            return 0
        from engine import state
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            state.save_request(BRAIN, prompt, sid, since=_chat_start(data))
    except BaseException:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
