"""What the brain's hooks leave behind for the rest of the session.

In a chat with two repositories attached, Claude Code loads each repository's
CLAUDE.md, skills and agents but none of their `.claude/settings.json` hooks
(docs/TWO_REPOS.md). Commands therefore need to know whether hooks ran in this
chat, so they can do the hooks' work themselves when they did not:

- every hook calls ``mark_active(session, event)``; ``brain boot`` reads
  ``active(session)`` and prints one line saying hooks are on or off;
- ``once(session, event, key)`` lets a hook run its work once even when the
  same script is registered twice (repository and user settings both load
  in a one-repository chat): the second call finds the stamp and skips;
- ``relevant(brain, payload)`` keeps user-level hooks, which run in every
  session on the machine, out of sessions that have nothing to do with the
  brain: only folders inside the one that holds the brain checkout count.

Markers live in a temporary folder (``BRAIN_HOOK_STATE`` overrides it): they
describe this container's sessions only, and must never dirty a repository.
"""
from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path


def state_dir() -> Path:
    return Path(os.environ.get("BRAIN_HOOK_STATE") or os.path.join(tempfile.gettempdir(), "claude-brain-hooks"))


def _safe(sid) -> str:
    return "".join(ch for ch in str(sid or "") if ch.isalnum() or ch in "-_")[-64:] or "local"


def mark_active(sid, event: str) -> None:
    """Record that a hook ran in this session (append-only, one line per event)."""
    try:
        d = state_dir()
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"{_safe(sid)}.active"
        seen = f.read_text(encoding="utf-8").split() if f.is_file() else []
        if event not in seen:
            with open(f, "a", encoding="utf-8") as fh:
                fh.write(event + "\n")
    except OSError:
        pass


def active(sid) -> list[str]:
    """Events whose hook ran in this session, in first-seen order."""
    try:
        f = state_dir() / f"{_safe(sid)}.active"
        return list(dict.fromkeys(f.read_text(encoding="utf-8").split())) if f.is_file() else []
    except OSError:
        return []


def once(sid, event: str, key: str = "") -> bool:
    """True the first time (session, event, key) is seen; False after. Atomic."""
    try:
        d = state_dir()
        d.mkdir(parents=True, exist_ok=True)
        h = hashlib.sha256(str(key).encode("utf-8", "replace")).hexdigest()[:16]
        fd = os.open(str(d / f"{_safe(sid)}.{event}.{h}"), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        return True
    except FileExistsError:
        return False
    except OSError:
        return True  # cannot record: better to run twice than not at all


def relevant(brain: Path, payload: dict | None = None) -> bool:
    """Should a hook act in this session? Only when the brain checkout exists
    and the session's folder is inside the folder that holds it (the brain,
    the project beside it, or that parent folder itself)."""
    try:
        brain = Path(brain).resolve()
        if not (brain / "engine").is_dir():
            return False
        where = (payload or {}).get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR")
        if not where:
            return True  # Claude Code always sends a folder: this is a direct call (a test, by hand)
        p, holder = Path(where).resolve(), brain.parent
        return p == holder or holder in p.parents
    except (OSError, ValueError, TypeError):
        return False
