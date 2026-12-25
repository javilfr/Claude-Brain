"""`brain limit`: what a piece of work may cost, named before it starts.

Everything stands in `.claude/hooks/limit.py`: it is the hook as well, and
travels alone into projects whose chats do not have the brain.
"""
from __future__ import annotations

import importlib.util

from . import common as c

FILE = c.BRAIN_ROOT / ".claude" / "hooks" / "limit.py"
_spec = importlib.util.spec_from_file_location("brain_limit", FILE)
hook = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hook)
pending = hook.pending


def register(sub):
    p = hook.arguments(sub.add_parser("limit", help="name what this work may cost before it starts, and see what is spent"))
    p.set_defaults(func=hook.run)
