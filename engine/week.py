"""``brain week``: how much of the week's allowance all his chats have used.

He pays with this allowance, not with dollars, and it has run out in the
middle of a job. Claude Code is told the share with every answer of the
service, so the smallest chat there is brings it: the cheapest model, four
words, no tools, no settings, nothing kept. That takes a second and a half
and $0.0002. (Reading it from the events of the chat's own session took up to
five pages and could end with nothing.)

``chats open``, ``chats wait`` and ``status`` say it by themselves. What
cannot be read is not guessed: they then say nothing.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import shutil
import subprocess
import tempfile
import time

from . import common as c

FULL = 0.85   # from here on nothing new is opened
FRESH = 300   # seconds one reading stays good
LIMIT = 20    # seconds it may take


def ask() -> str:
    """The event stream of a chat of one word, "" when there is no Claude Code here."""
    claude = shutil.which("claude")
    if not claude:
        return ""
    model = (c.read_json(c.BRAIN_ROOT / "memory" / "models.json", {}) or {}).get("default", {}).get("haiku", "haiku")
    try:
        return subprocess.run([claude, "-p", "ok", "--model", model, "--output-format", "stream-json", "--verbose", "--tools", "",
                               "--system-prompt", "Answer with the single word ok.", "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence"],
                              cwd=tempfile.gettempdir(), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=LIMIT).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def read() -> dict | None:
    """{"used": 0.45, "resets": seconds since 1970}, or None. ``BRAIN_WEEK=off`` turns it off."""
    from . import hookstate
    if os.environ.get("BRAIN_WEEK") == "off":
        return None
    kept = hookstate.state_dir() / "week.json"
    try:
        if time.time() - kept.stat().st_mtime < FRESH:
            return c.read_json(kept, None)
    except OSError:
        pass
    now = None
    for line in ask().splitlines():
        try:
            info = json.loads(line)["rate_limit_info"]
            week = (info.get("unifiedWindows") or {}).get("seven_day") or {}
            now = {"used": float(week["utilization"]), "resets": int(week["resetsAt"])}
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    try:
        c.write_json(kept, now)  # also when it could not be read: a service that hangs is asked once, not at every command
    except OSError:
        pass
    return now


def lines(week: dict | None, only_when_full: bool = False) -> list[str]:
    """What to tell the main chat: the share, and from ``FULL`` on what follows from it."""
    from . import said
    if not week or (only_when_full and week["used"] < FULL):
        return []
    at = _dt.datetime.fromtimestamp(week["resets"], _dt.timezone.utc)
    out = [f"the week: {week['used']:.0%} of the allowance used, all chats together; it starts again {said.miami(at)} (Miami)"]
    if week["used"] >= FULL:
        out.append(f"that is nearly all: open nothing new that he is not waiting for, save after every step, and book one `send_later` at {at + _dt.timedelta(minutes=5):%Y-%m-%dT%H:%M:%SZ}, "
                   "so that the work goes on by itself if the week runs out")
    return out


def cmd_week(args) -> int:
    told = lines(read())
    print("\n".join(told) or "the share of the week could not be read here. `rate_limit_info` in `get_session` still says whether work is allowed and when the week starts again")
    return 0 if told else 1


def register(sub) -> None:
    p = sub.add_parser("week", help="how much of the week's allowance all chats have used, and when it starts again")
    p.set_defaults(func=cmd_week)
