"""User-level hooks: make the brain's hooks run in two-repository chats.

A chat with two repositories attached loads neither repository's
`.claude/settings.json` hooks (docs/TWO_REPOS.md), but it does load the user's
own `~/.claude/settings.json`. ``brain hooks install --user`` merges this
brain's five hooks into that file with absolute paths to its hook scripts:
other settings and other hooks are kept, running it twice changes nothing,
and ``uninstall`` removes only the entries it added (each command ends with
the tag ``#claude-brain``). ``brain hooks setup-script`` prints the lines for
the cloud environment's setup script, which runs before every new session.

The hook scripts find the brain from their own path and do nothing outside
the folder that holds it, so user-level hooks are safe in other sessions.
"""
from __future__ import annotations

import json
import os
import shlex
from pathlib import Path

from . import common as c

TAG = "#claude-brain"
# (event, matcher, script, timeout in seconds): the same five as .claude/settings.json
HOOKS = (
    ("SessionStart", None, "session_start.py", 30),
    ("UserPromptSubmit", None, "save_request.py", 30),
    ("Stop", None, "session_end.py", 60),
    ("PreCompact", None, "short_summary.py", 60),
    ("PreToolUse", "Edit|Write|MultiEdit", "guard_paths.py", 5),
)


class HooksError(ValueError):
    """An expected problem; its message is the one line the user sees."""


def user_settings_path() -> Path:
    return Path(os.environ.get("HOME") or Path.home()) / ".claude" / "settings.json"


def is_ours(hook: dict) -> bool:
    return isinstance(hook, dict) and TAG in str(hook.get("command", ""))


def command_for(brain: Path | str, script: str) -> str:
    """The hook's command. It first looks whether the script is there: without
    the brain Python would exit with 2, and Claude Code takes that as "block",
    so a chat without the brain could not send a single message."""
    path = shlex.quote(str(Path(brain) / ".claude" / "hooks" / script))
    return f"test -f {path} || exit 0; python3 {path} {TAG}"


def _load(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8") or "{}")
    except (OSError, ValueError) as e:
        raise HooksError(f"{path} is not valid JSON ({type(e).__name__}); left untouched") from None
    if not isinstance(data, dict):
        raise HooksError(f"{path} does not hold a JSON object; left untouched")
    if "hooks" in data and not isinstance(data["hooks"], dict):
        raise HooksError(f"{path}: 'hooks' is not an object; left untouched")
    return data


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp-brain")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def strip_ours(data: dict) -> int:
    """Remove this brain's entries (any brain path) from a settings object in
    place; drop groups and events left empty. Returns how many were removed."""
    hooks = data.get("hooks")
    if not isinstance(hooks, dict):
        return 0
    removed = 0
    for event in list(hooks):
        groups = hooks[event]
        if not isinstance(groups, list):
            continue
        kept_groups = []
        for g in groups:
            if isinstance(g, dict) and isinstance(g.get("hooks"), list):
                kept = [h for h in g["hooks"] if not is_ours(h)]
                removed += len(g["hooks"]) - len(kept)
                if not kept:
                    continue
                g = dict(g, hooks=kept)
            kept_groups.append(g)
        if kept_groups:
            hooks[event] = kept_groups
        else:
            del hooks[event]
    if not hooks:
        del data["hooks"]
    return removed


def install(brain: Path, settings: Path | None = None) -> tuple[Path, int]:
    """Merge this brain's hooks into the user settings. Returns (path, number of hooks)."""
    brain = Path(brain).resolve()
    for _e, _m, script, _t in HOOKS:
        if not (brain / ".claude" / "hooks" / script).is_file():
            raise HooksError(f"{brain} has no .claude/hooks/{script}: is --brain the brain checkout?")
    path = Path(settings or user_settings_path())
    data = _load(path)
    strip_ours(data)  # a re-install (or a moved brain) replaces, never duplicates
    hooks = data.setdefault("hooks", {})
    for event, matcher, script, timeout in HOOKS:
        group = {"hooks": [{"type": "command", "command": command_for(brain, script), "timeout": timeout}]}
        if matcher:
            group = {"matcher": matcher, **group}
        hooks.setdefault(event, []).append(group)
    _write(path, data)
    return path, len(HOOKS)


def uninstall(settings: Path | None = None) -> tuple[Path, int]:
    path = Path(settings or user_settings_path())
    if not path.is_file():
        return path, 0
    data = _load(path)
    n = strip_ours(data)
    if n:
        _write(path, data)
    return path, n


def installed(settings: Path | None = None) -> list[str]:
    """Commands of this brain's hooks in the user settings."""
    try:
        data = _load(Path(settings or user_settings_path()))
    except HooksError:
        return []
    out = []
    for groups in (data.get("hooks") or {}).values():
        for g in groups if isinstance(groups, list) else []:
            for h in (g.get("hooks") or []) if isinstance(g, dict) else []:
                if is_ours(h):
                    out.append(str(h.get("command")))
    return out


def project_hook(script: str, word: str = "") -> dict:
    path = f'"$CLAUDE_PROJECT_DIR"/.brain/hooks/{script}'
    return {"type": "command", "command": f"test -f {path} || exit 0; python3 {path} {word + ' ' if word else ''}{TAG}", "timeout": 10}


def install_project(project: Path) -> bool:
    """Add the project's own hooks (.brain/hooks/) to its settings, keeping
    everything else; True when the file changed. They load in chats that have
    only this repository attached. A file that is not valid JSON is left alone."""
    path = Path(project) / ".claude" / "settings.json"
    try:
        data = _load(path)
    except HooksError:
        return False
    before = json.dumps(data, sort_keys=True)
    strip_ours(data)
    hooks = data.setdefault("hooks", {})
    run = project_hook("chat.py")
    hooks.setdefault("UserPromptSubmit", []).append({"hooks": [run]})
    hooks.setdefault("SessionStart", []).append({"matcher": "compact", "hooks": [run]})
    hooks.setdefault("PreCompact", []).append({"hooks": [run]})
    hooks.setdefault("PreToolUse", []).append({"matcher": "Workflow|Agent|Task", "hooks": [project_hook("named_helpers.py")]})
    hooks.setdefault("PostToolUse", []).append({"hooks": [project_hook("limit.py", "hook")]})
    if json.dumps(data, sort_keys=True) == before:
        return False
    _write(path, data)
    return True


SETUP = """\
# Claude Brain: its hooks at user level, so that they also run in chats with two
# repositories. Never fails the setup; without the brain attached they do nothing.
python3 - "$PWD/Claude-Brain" <<'PY' || true
import json, os, sys
hooks = {hooks}
path = os.path.expanduser("~/.claude/settings.json")
try:
    data = json.load(open(path))
except FileNotFoundError:
    data = {{}}
groups = data.setdefault("hooks", {{}})
if "{tag}" not in json.dumps(groups):
    for event, matcher, script, timeout in hooks:
        f = "'" + sys.argv[1] + "/.claude/hooks/" + script + "'"
        run = {{"type": "command", "command": f"test -f {{f}} || exit 0; python3 {{f}} {tag}", "timeout": timeout}}
        groups.setdefault(event, []).append(dict({{"matcher": matcher}} if matcher else {{}}, hooks=[run]))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(data, open(path + ".new", "w"), indent=2)
    os.replace(path + ".new", path)
PY"""


def setup_script() -> str:
    """The lines for a cloud environment's setup script. They need no brain on
    disk: the service keeps the result of the first run for days, so a first
    chat without the brain must not decide for all the later ones."""
    return SETUP.format(hooks=json.dumps([list(h) for h in HOOKS]).replace("null", "None"), tag=TAG)


# ---------------------------------------------------------------- cli
def cmd_install(args) -> int:
    if not args.user:
        print("only user-level install is supported: brain hooks install --user")
        return 2
    try:
        path, n = install(Path(args.brain or c.BRAIN_ROOT), args.settings)
    except (HooksError, OSError) as e:
        print(f"not installed: {e}")
        return 1
    print(f"installed {n} brain hooks in {path} (other settings kept; run again any time)")
    return 0


def cmd_uninstall(args) -> int:
    try:
        path, n = uninstall(args.settings)
    except (HooksError, OSError) as e:
        print(f"not changed: {e}")
        return 1
    print(f"removed {n} brain hook(s) from {path}" if n else f"no brain hooks in {path}")
    return 0


def cmd_status(args) -> int:
    from . import hookstate
    cmds = installed(args.settings)
    print(f"user-level brain hooks: {len(cmds)} installed in {Path(args.settings or user_settings_path())}")
    for cmd in cmds:
        print("  " + c.clip(cmd, 160))
    on = hookstate.active(c.session_id())
    print("this chat: hooks " + ("on (" + ", ".join(on) + ")" if on else "off (no hook has run in this session)"))
    return 0


def cmd_setup(args) -> int:
    print(setup_script())
    return 0


def register(sub) -> None:
    p = sub.add_parser("hooks", help="install the brain's hooks at user level (two-repository chats), or print the setup-script lines")
    s = p.add_subparsers(dest="hooks_cmd")
    for name, fn, hlp in (("install", cmd_install, "merge the brain's hooks into ~/.claude/settings.json (idempotent)"),
                          ("uninstall", cmd_uninstall, "remove only the brain's entries from ~/.claude/settings.json")):
        k = s.add_parser(name, help=hlp)
        k.add_argument("--user", action="store_true", help="user settings (~/.claude/settings.json)")
        if name == "install":
            k.add_argument("--brain", help="brain checkout whose hook scripts to use (default: this one)")
        k.add_argument("--settings", type=Path, help=argparse_suppress())
        k.set_defaults(func=fn)
    k = s.add_parser("status", help="are the user-level hooks installed, and did hooks run in this chat?")
    k.add_argument("--settings", type=Path, help=argparse_suppress())
    k.set_defaults(func=cmd_status)
    s.add_parser("setup-script", help="print the lines for the cloud environment's setup script").set_defaults(func=cmd_setup)


def argparse_suppress():
    import argparse
    return argparse.SUPPRESS
