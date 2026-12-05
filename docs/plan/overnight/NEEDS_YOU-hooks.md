# Needs you: turn on the brain's hooks in two-repository chats (not applied)

Why: in a chat with the brain and a project attached, Claude Code loads hooks only from the folder it starts in, and in cloud chats the brain's `.claude/settings.json` hooks did not always load. User-level hooks (in `~/.claude/settings.json`) load in every chat. These lines make the environment's setup script install them, so every message is saved to the project's `.brain/REQUESTS.md` (secrets stripped) and unsaved work is pushed to a side branch at the end of each turn.

## Click steps (phone)

1. Open claude.ai/code, tap the environment name at the top of a new chat, then the gear (Settings) next to it.
2. Find **Setup script**. If it already has text, add the block below at the end; otherwise paste it as the whole script.
3. Tap **Save**. It takes effect in the next new chat.
4. Check: in a new chat with a project, send any message; the project should get a `.brain/REQUESTS.md` with it (Claude can show it with `cat .brain/REQUESTS.md`).

## Block to paste

```bash
# Claude-Brain user-level hooks (save the request, autosave, restore hint)
if [ -d Claude-Brain/.claude/hooks ]; then
  B="$(cd Claude-Brain && pwd)"
  mkdir -p "$HOME/.claude"
  python3 - "$B" <<'PY'
import json, os, sys
b = sys.argv[1]
p = os.path.expanduser("~/.claude/settings.json")
try:
    d = json.load(open(p))
except Exception:
    d = {}
h = d.setdefault("hooks", {})
def add(event, script, timeout):
    cmd = f'python3 "{b}/.claude/hooks/{script}"'
    entries = h.setdefault(event, [])
    if not any(x.get("command") == cmd for e in entries for x in e.get("hooks", [])):
        entries.append({"hooks": [{"type": "command", "command": cmd, "timeout": timeout}]})
add("UserPromptSubmit", "save_request.py", 30)
add("Stop", "session_end.py", 60)
add("SessionStart", "session_start.py", 30)
json.dump(d, open(p, "w"), indent=2)
PY
fi
```

What it should do: nothing visible. It is safe to run twice (it does not add a hook that is already there), and it is skipped when the brain is not attached. All three hooks print nothing on error and never block a message.

Note: if a chat starts in the brain folder its own `.claude/settings.json` hooks may also load, so a hook could run twice; the request would then be saved twice in `REQUESTS.md`. Harmless, but if it happens, tell Claude and it will add a guard.
