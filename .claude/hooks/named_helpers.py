#!/usr/bin/env python3
"""PreToolUse hook (Workflow|Agent|Task): a helper without a kind of its own
is sent back once. It runs from the header of the skills a long project uses,
and, as `.brain/hooks/named_helpers.py`, in the chats that have only the project.

Such a helper carries every tool of the chat that starts it, about 60,000
tokens that are paid again at each step, and it thinks as hard as that chat
does. On one reading job with twenty known errors four of them cost $7.58 and
ten minutes, four `reader`s $1.30 and 1.3 minutes; both found all twenty
(docs/DECISIONS.md, D-94). None of the workflows seen in his projects named a
kind.

Exit 2 stops the call and Claude reads the sentence on stderr, writes the
names in and sends the call again. The same call sent a second time goes
through: then it is meant. It fails open: with any error the call goes through.

Before that it asks `limit.py`, beside it, about the money: a helper does not
start when the limit for this work is spent.
"""
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

EVERYTHING = {"", "general-purpose", "claude", "workflow-subagent"}  # these carry the whole toolbox
WHY = ("Such a helper carries every tool of this chat, about 60,000 tokens paid again at each step, and thinks as hard as this chat does: "
       "on the same reading job four of them cost $7.58 and ten minutes, four `reader`s $1.30 and 1.3 minutes, with the same finds.")
FOR = {"reader": "reads much at once, other chats' records too, and says where something stands", "reviewer": "checks finished work", "researcher": "the web",
       "eye": "looks at finished pictures", "guest": "uses an app", "builder": "one change with its check", "writer": "long prose", "illustrator": "makes one picture he will look at"}


def kinds() -> list[str]:
    """The helpers that this chat has from the folder above this file: the brain's, or a project's."""
    there = {f.stem for f in (Path(__file__).resolve().parents[2] / ".claude" / "agents").glob("*.md")}
    return [k for k in FOR if k in there]


def skeleton(js: str) -> str:
    """The script with the inside of its strings, comments and patterns blanked, every character in its place."""
    out, i, n, last = list(js), 0, len(js), ""
    depth: list[int] = []  # open braces inside each `${`

    def blank(a: int, b: int) -> None:
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    def template(a: int) -> int:  # from the character after a backtick or a closing brace to the next `${` or backtick
        k = a
        while k < n and js[k] != "`":
            if js[k] == "\\":
                k += 1
            elif js.startswith("${", k):
                blank(a, k)
                depth.append(0)
                return k + 2
            k += 1
        blank(a, k)
        return k + 1

    while i < n:
        ch = js[i]
        if js.startswith("//", i) or js.startswith("/*", i):
            end = js.find("\n", i) if js[i + 1] == "/" else js.find("*/", i) + 2
            end = n if end in (-1, 1) else end
            blank(i, end)
            i = end
            continue
        if ch in "'\"" or (ch == "/" and last in "(,=:[!&|?{};+" and last != "") or (ch == "/" and last == ""):
            k, group = i + 1, False
            while k < n and js[k] != "\n" and (js[k] != ch or group):
                group = ch == "/" and (js[k] == "[" or (group and js[k] != "]"))
                k += 2 if js[k] == "\\" else 1
            blank(i + 1, k)
            i, last = k + 1, ch
            continue
        if ch == "`":
            i, last = template(i + 1), "`"
            continue
        if depth and ch in "{}":
            if ch == "}" and depth[-1] == 0:
                depth.pop()
                i, last = template(i + 1), "`"
                continue
            depth[-1] += 1 if ch == "{" else -1
        if not ch.isspace():
            last = ch
        i += 1
    return "".join(out)


def helpers(js: str) -> tuple[int, int]:
    """(how many `agent()` calls stand in the script, how many of them name no kind)."""
    bones = skeleton(js)
    kinds = [m for m in re.finditer(r"\bagentType\b", bones)]

    def named(a: int, b: int) -> bool:
        for m in kinds:
            if a <= m.start() < b:
                said = re.match(r"agentType\s*:\s*(['\"])([\w:-]*)\1", js[m.start():m.start() + 120])
                if not said or said.group(2) not in EVERYTHING:
                    return True
        return False

    total = bare = 0
    calls = []
    for m in re.finditer(r"(?<![\w.$])agent\s*\(", bones):
        if re.search(r"\bfunction\s*$", bones[:m.start()]):
            continue
        level, k, commas = 1, m.end(), []
        while k < len(bones) and level:
            ch = bones[k]
            level += (ch in "([{") - (ch in ")]}")
            if ch == "," and level == 1:
                commas.append(k)
            k += 1
        if level:  # a bracket that never closes: this reader is lost, not the script
            return 0, 0
        calls.append((m.end(), k, commas))
    outside = any(not any(a <= m.start() < b for a, b, _ in calls) for m in kinds)
    for a, b, commas in calls:
        total += 1
        options = bones[commas[0] + 1:b - 1].strip() if commas else ""
        # options kept in a variable, spread in or made by a function: a kind named anywhere else in the script counts
        elsewhere = bool(options) and (not options.startswith("{") or "..." in options) and outside
        if not named(commas[0] if commas else a, b) and not elsewhere:
            bare += 1
    return total, bare


def price(data: dict) -> str:
    """What limit.py, beside this file, says before a helper starts: this work has no price yet, or its money is spent."""
    try:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import limit
        return limit.before_helper(data)
    except Exception:
        return ""


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        tool, given, sid = data.get("tool_name"), data.get("tool_input") or {}, str(data.get("session_id") or "")
        no = price(data) if tool in ("Agent", "Task", "Workflow") else ""
        if no:
            print(no, file=sys.stderr)
            return 2
        have = kinds()
        if not have:
            return 0
        offer = lambda without=(): ", ".join(f"{k} ({FOR[k]})" for k in have if k not in without)
        if tool in ("Agent", "Task"):
            if str(given.get("subagent_type") or "") not in EVERYTHING:
                return 0
            text, name = "agent", ""
            say = (f"Not started: this helper has no kind of its own (`subagent_type`). {WHY} Take one of these and give it no effort, each has its own: "
                   f"{offer()}. Sent again as it is, it runs; this is said once in a chat.")
        elif tool == "Workflow":
            if given.get("resumeFromRunId"):
                return 0
            text, name = given.get("script"), "helpers"
            if not text and given.get("scriptPath"):
                text = (Path(data.get("cwd") or ".") / given["scriptPath"]).read_text(encoding="utf-8")
            if not isinstance(text, str) or not text:
                return 0  # a saved workflow, by its name
            total, bare = helpers(text)
            if not bare:
                return 0
            named = re.search(r"\bname\s*:\s*['\"]([\w -]{1,60})['\"]", text)
            name = re.sub(r"\W+", "-", named.group(1)) if named else name
            say = (f"Not started: {bare} of the {total} agent() calls in this script name no kind (`agentType`). {WHY} Write a kind into each "
                   f"and leave `effort` out, each has its own: {offer(['illustrator'])}. What he will look at is no work for a workflow: "
                   + ("`illustrator`s make its pictures, started with the Agent tool, and you join them." if "illustrator" in have else "you make it yourself."))
        else:
            return 0
        # The tool starts a file from the chat's own folder of scripts, not one from anywhere in /tmp.
        chat = Path(str(data.get("transcript_path") or ""))
        folder = chat.with_suffix("") / "workflows" / "scripts" if chat.suffix == ".jsonl" else Path(tempfile.gettempdir()) / "claude-brain-helpers"
        mark = folder / f"{name or 'agent'}-{hashlib.sha1((sid + tool + text).encode()).hexdigest()[:10]}.js"
        if mark.exists():
            return 0
        folder.mkdir(parents=True, exist_ok=True)
        mark.write_text(text, encoding="utf-8")
        if tool == "Workflow":
            say += (f" The script lies in {mark}: change it there and start it with `scriptPath`." if given.get("script") else "") + " Sent again unchanged, it runs."
        print(say, file=sys.stderr)
        return 2
    except Exception:  # fail open, always
        return 0


if __name__ == "__main__":
    sys.exit(main())
