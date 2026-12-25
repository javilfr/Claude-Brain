"""How large a chat grows, and when it is made small again.

His word of 24 December 2026, before a bar at 82%: never over 40%, and planned
ahead, so that it happens at the best moment between 30 and 40. His bar counts to
400,000 tokens, so a chat holds at most 160,000.

Claude Code compacts a chat by itself at ``percent x (window - 20,000)``. Both
numbers can stand under ``env`` in a settings file and are read again before every
call; the cloud starts each chat with 92, which made it 349,600. Measured in
running cloud chats on 25 December (D-102):

- 42 in the settings file of the user or of the repository compacted a chat of
  268,000 tokens before its next call; it came back with 95,000, of which 77,000
  are the app's own tools and texts. Nobody typed anything.
- The repository's file wins over the user's. That is why the brain's own
  .claude/settings.json must not hold these two.
- A number below the present size compacts the chat at once. So a chat can do it
  itself, right after a finished part: ``brain compact``.

``keep`` runs with every command of the brain and when a chat starts.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from . import common as c
from . import hooks

WINDOW = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
PERCENT = "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"
BAR = 400_000       # what his bar counts to
MOST = 160_000      # 40% of it: a chat never holds more
WORTH = 120_000     # 30%: from here on a finished part is a good moment
RESERVED = 20_000   # Claude Code takes these off the window before it applies the percent
CLOUD = 92          # the percent a cloud chat starts with
NOTICED = 3         # seconds until a changed settings file is read for certain
PATIENCE = 600      # seconds after which an ordered compaction no longer comes


def percent(tokens: int, window: int = BAR) -> int:
    """The percent with which a chat compacts at ``tokens`` or a little before."""
    return max(5, min(CLOUD, 100 * tokens // (window - RESERVED)))


def _number(value) -> int:
    digits = str(value if value is not None else "").replace(",", "").replace("_", "")
    return int(digits) if digits.isdigit() else 0


def limits(settings: dict) -> dict:
    """What has to stand under ``env`` so that chats with these settings compact
    in time: nothing where they already do, between 30 and 40% of his bar."""
    env = settings.get("env") if isinstance(settings.get("env"), dict) else {}
    window = _number(env.get(WINDOW)) or _number(settings.get("autoCompactWindow"))
    at = (window - RESERVED) * (_number(env.get(PERCENT)) or CLOUD) // 100
    return {} if window and WORTH <= at <= MOST else {WINDOW: str(BAR), PERCENT: str(percent(MOST))}


def _set(values: dict) -> bool:
    """Write these into the user's settings file, which holds for this chat alone:
    a cloud chat has a machine of its own. On his computer it would change every
    chat he has there. A file nobody can read stays as it is."""
    if os.environ.get("CLAUDE_CODE_REMOTE") != "true":
        return False
    path = hooks.user_settings_path()
    try:
        data = hooks._load(path)
        env = data.get("env", {})
        if not isinstance(env, dict) or all(env.get(k) == v for k, v in values.items()):
            return False
        hooks._write(path, {**data, "env": {**env, **values}})
    except (hooks.HooksError, OSError):
        return False
    return True


def keep() -> bool:
    """Hold this chat to his limit. True when something had to be written."""
    return _set({WINDOW: str(BAR), PERCENT: str(percent(MOST))})


def chat_size(transcript: Path | str | None) -> int:
    """Tokens this chat holds, from the end of its own record; 0 where that cannot
    be read, and right after a compaction."""
    try:
        with open(transcript, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 6_000_000))
            lines = f.read().splitlines()
    except (OSError, TypeError):
        return 0
    for l in reversed(lines):
        if b'"compact_boundary"' in l:
            return 0
        if b'"usage"' in l and b'"assistant"' in l and b'"isSidechain":true' not in l:
            try:
                use = json.loads(l)["message"]["usage"]
                return sum(use.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    return 0


def note(transcript: Path | str | None = None) -> str:
    """One line for the chat about itself, from 30% on. Nothing while there is room."""
    now = chat_size(transcript or c.transcript_paths()[0])
    if now < WORTH:
        return ""
    return (f"size: this chat holds {now:,} tokens; at {MOST:,} (40%) it compacts by itself, wherever the work stands. If another part follows: finish and "
            "commit this one, then `BRAIN compact`, last in its call, before you begin the next. Not right before your last message: he would wait for it")


def own_limit(transcript: Path | str) -> Path | None:
    """The settings file of the repository this chat runs in, when it holds a
    percent of its own: that one wins, so nothing written for the user counts."""
    here = Path(transcript).parent.name
    for folder in [c.BRAIN_ROOT, *(p for p in c.BRAIN_ROOT.parent.iterdir() if p.is_dir())]:
        if re.sub(r"[^A-Za-z0-9]", "-", str(folder)) == here:
            for name in ("settings.local.json", "settings.json"):
                env = (c.read_json(folder / ".claude" / name, {}) or {}).get("env")
                if isinstance(env, dict) and PERCENT in env:
                    return folder / ".claude" / name
    return None


def compacted_since(transcript: Path | str, start: int) -> bool:
    try:
        with open(transcript, "rb") as f:
            f.seek(start)
            return b'"compact_boundary"' in f.read()
    except OSError:
        return False


def watch(transcript: Path | str, start: int, seconds: float = PATIENCE, pause: float = 2) -> None:
    """Put the limit back once the chat has compacted; otherwise it would do so
    again after its next few steps. In a process of its own: the chat has to go
    on for the compaction to come."""
    end = time.monotonic() + seconds
    while time.monotonic() < end and not compacted_since(transcript, start):
        time.sleep(pause)
    keep()


def cmd_compact(args) -> int:
    transcript = c.transcript_paths()[0]
    now = chat_size(transcript)
    if now < WORTH:
        print(f"this chat holds {now:,} tokens, {100 * now // BAR}% of his bar: go on. From {WORTH:,} on this makes it small again" if now else
              f"how much this chat holds cannot be read: it compacts by itself at {MOST:,} tokens")
        return 0
    own = own_limit(transcript)
    if own:
        print(f"{own} holds a limit of its own, which wins: this chat compacts by itself there. Go on")
        return 1
    from . import state
    state.save_words()
    for line in state.autosave():
        print("saved: " + line)
    start = os.path.getsize(transcript)
    if not _set({WINDOW: str(BAR), PERCENT: str(percent(95 * now // 100))}):
        print("only a cloud chat can do this: he types /compact")
        return 1
    subprocess.Popen([sys.executable, "-B", "-m", "engine.size", str(transcript), str(start)], cwd=c.BRAIN_ROOT,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    time.sleep(NOTICED)
    print(f"this chat ({now:,} tokens) is made small before your next step; that takes one to three minutes. Then `BRAIN resume`, and begin the next part")
    return 0


def register(sub) -> None:
    p = sub.add_parser("compact", help="make this chat small again, between two parts of the work")
    p.set_defaults(func=cmd_compact)


if __name__ == "__main__":  # the process that `brain compact` leaves behind
    watch(sys.argv[1], int(sys.argv[2]))
