#!/usr/bin/env python3
"""UserPromptSubmit hook (plan item C2, proven as E3d): the owner's message is
appended, timestamped and with secrets stripped, to `.brain/REQUESTS.md` of a
brain-managed project or a new git project beside the brain before Claude
acts; the chat's side branch is pushed after that, by a process of its own, so
that he never waits for the network. An unmanaged repository with history from
before this chat, and the brain itself, are never written. It prints nothing and always exits 0.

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
        prompt, sid, pictures = str(data.get("prompt") or "").strip(), data.get("session_id"), data.get("attachments")
        if not (prompt or pictures) or not isinstance(sid, str):
            return 0
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
        from engine import hookstate
        if not hookstate.relevant(BRAIN, data):
            return 0
        hookstate.mark_active(sid, "UserPromptSubmit")
        if not hookstate.once(sid, "UserPromptSubmit", prompt):
            return 0
        from engine import said, state
        if said.from_a_timer(data):
            return 0
        prompt = said.with_pictures(prompt, len(pictures) if isinstance(pictures, list) else 0)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            state.push_later(state.save_request(BRAIN, prompt, sid, since=_chat_start(data), push=False), sid)
    except BaseException:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
