#!/usr/bin/env python3
"""SessionStart hook: tell the new chat about work an earlier chat saved to a
side branch but never committed (``state.restore_hints``). What it prints is
added to the chat's context. It never blocks and always exits 0.

The other half of the Stop hook's autosave: in the overnight container-loss
test (5 Dec) a new chat given only "Continue." saw an empty project and
stopped, so the restore hint must reach it without any command being run.
"""
import contextlib
import io
import sys
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]


def main() -> int:
    try:
        sys.path.insert(0, str(BRAIN))
        sys.dont_write_bytecode = True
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
