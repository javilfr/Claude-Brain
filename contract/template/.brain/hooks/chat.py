#!/usr/bin/env python3
"""Hooks for chats that have only this repository attached (managed by Claude
Brain; needs nothing but this file).

- UserPromptSubmit: what he types is added, word for word and without keys or
  passwords, to `.brain/REQUESTS.md`, so the main chat has it after the merge.
- SessionStart after a compaction: says what to read again.

It never blocks and always exits 0.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUESTS = ROOT / ".brain" / "REQUESTS.md"
# A text that looks typed but came from the harness or from another chat.
MACHINE = ("[SYSTEM NOTIFICATION", "Another Claude session sent a message", "<cross-session-message", "Stop hook feedback",
           "<task-notification>", "<system-reminder", "<child-session-event", "<wake ", "You are an auxiliary chat of",
           "This session is being continued from a previous conversation")
SECRETS = [re.compile(p) for p in (
    r"\b(?:sk|pk|rk)-(?=[A-Za-z0-9_\-]*\d)[A-Za-z0-9_\-]{8,}",
    r"\b(?:wk|sk|pk|rk|whsec|re)_(?:(?:live|test|prod)_[A-Za-z0-9]{8,}|[A-Za-z0-9]{16,})\b",
    r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat|glpat|vcp|vck|vca|vci|sbp|npm|dop_v1|hf|xai|gsk|pplx)[_\-][A-Za-z0-9_\-]{10,}",
    r"\bxox[abeprs]-[A-Za-z0-9\-]{10,}", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b", r"\bAIza[0-9A-Za-z_\-]{30,}",
    r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*",
    r"\b[a-z][a-z0-9+.\-]*://[^\s/:@]+:[^\s/@]{3,}@", r"\b[0-9a-fA-F]{32,}\b",
    r"(?<![A-Za-z0-9+/=_\-])(?=[A-Za-z0-9+/_\-]*\d)(?=[A-Za-z0-9+/_\-]*[A-Za-z])[A-Za-z0-9+/_\-]{40,}={0,2}")]
SAID = re.compile(r"(?i)\b((?:pass(?:word|code|phrase|wd)?|contrase\u00f1a|clave|secret|token|api[ _-]?key|pin(?: code)?)\b"
                  r"[^\n.:=]{0,24}?(?:\bis\b|\bes\b|:|=)\s*)([\"'`\u201c][^\"'`\u201d\n]{4,80}[\"'`\u201d]|(?=\S*[\d!@#$%^&*_\-])\S{4,})")


def clean(text):
    for p in SECRETS:
        text = p.sub("[secret removed]", text)
    return SAID.sub(lambda m: m.group(0) if "[secret" in m.group(2) else m.group(1) + "[secret removed]", text)


def miami(d):
    first = lambda month: dt.datetime(d.year, month, 1, tzinfo=dt.timezone.utc)
    sunday = lambda x, n: x + dt.timedelta(days=(6 - x.weekday()) % 7 + 7 * (n - 1))
    summer = sunday(first(3), 2) + dt.timedelta(hours=7) <= d < sunday(first(11), 1) + dt.timedelta(hours=6)
    e = d - dt.timedelta(hours=4 if summer else 5)
    return f"{e.hour % 12 or 12}:{e:%M} {'am' if e.hour < 12 else 'pm'}"


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=10).stdout.strip()


def keep(prompt):
    text = clean(prompt.strip())
    if not text or any(m in prompt for m in MACHINE):
        return
    now = dt.datetime.now(dt.timezone.utc)
    old = REQUESTS.read_text(encoding="utf-8") if REQUESTS.is_file() else "# Requests, as he wrote them\n"
    if len(text) > 6000:
        text = text[:6000].rstrip() + " … (cut here)"
    text = re.sub(r"(?m)^## (?=\d{4}-)", " ## ", text)
    head = f"## {now:%Y-%m-%d %H:%M} UTC ({miami(now)} Miami, in the chat on {git('branch', '--show-current') or 'no branch'})"
    REQUESTS.parent.mkdir(exist_ok=True)
    REQUESTS.write_text(old.rstrip("\n") + f"\n\n{head}\n\n{text}\n", encoding="utf-8")


def remind():
    me, brief = git("branch", "--show-current"), ""
    for f in sorted((ROOT / ".brain" / "chats").glob("*.md")):
        if me and re.search(rf"(?m)^branch:\s*{re.escape(me)}\s*$", f.read_text(encoding="utf-8")[:1000]):
            brief = str(f.relative_to(ROOT))
    print("Your context was just compacted. Before the next edit read again: "
          + (f"`.brain/chats/README.md`, your brief `{brief}` and your report." if brief else "`.brain/STATE.md` and the end of `.brain/REQUESTS.md`.")
          + f" Last commits on {me or 'no branch'}:\n" + git("log", "--oneline", "-5"))


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
        event = data.get("hook_event_name")
        if event == "UserPromptSubmit":
            keep(str(data.get("prompt") or ""))
        elif event == "SessionStart" and data.get("source") == "compact":
            remind()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
