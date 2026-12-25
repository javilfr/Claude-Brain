#!/usr/bin/env python3
"""PreCompact hook: right before a chat shortens itself, what is unsaved is
saved, because a long turn has no end in between, and the chat is told how short
its summary has to be (Claude Code takes what this prints as instructions).

Measured on 25 December: a chat of 353,000 tokens came back at 151,000, because
the summary alone had 28,000 and the newest messages stay as they are. An empty
chat has 77,000. The same words stand in .brain/hooks/chat.py for chats without
the brain (a test compares them).

It never blocks a compaction and always exits 0.
"""
import contextlib
import io
import json
import sys
import time
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]
SHORT = (
    "Write at most 1,200 words in all, whatever list of sections is asked for, and leave out a section without news. What "
    "stands in files is named by its path, not repeated: his words are in .brain/REQUESTS.md, choices in "
    ".brain/DECISIONS.md, the position in .brain/STATE.md, the parts and their chats in .brain/chats/. Keep: his newest "
    "request word for word; a limit of his that no file holds; what runs in the background, with its id; what is half done "
    "and in which files; the exact next step. No code, no list of finished work, no older messages."
)


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        sid, transcript = data.get("session_id"), data.get("transcript_path")
        if not isinstance(sid, str) or not sid:
            return 0
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
        from engine import hookstate
        if not hookstate.relevant(BRAIN, data):
            return 0
        hookstate.mark_active(sid, "PreCompact")
        there = isinstance(transcript, str) and Path(transcript).is_file()
        if not hookstate.once(sid, "PreCompact", f"{transcript}:{Path(transcript).stat().st_size}" if there else repr(time.time())):
            return 0
        print(SHORT, flush=True)
        from engine import state
        with contextlib.redirect_stdout(io.StringIO()):
            state.save_words(BRAIN, sid)
            state.autosave(BRAIN, sid)
    except Exception:  # a compaction must never fail because of this
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
