---
name: brain-project
description: Long-project memory for Build and Continue: features list with pass flags, each check run once and recorded with `brain check`, progress line, browser check for visual work. Use whenever building or continuing a project or feature.
---

# Long-project memory (Build and Continue)

A chat can end at any moment and the next one sees only files. The next chat learns where things stand from `BRAIN boot --restore`, which reads these files for it, so keep them current and keep turns few.

In the project's `.brain/`:
- `features.json`: every requirement as `{"id", "description", "check", "passes"}`, all false at first. Add the new request's requirements at the start of a chat. Never reword a feature to make it pass.
- `PROGRESS.md`: one dated line per chat: what was done, what is next.
- `DEAD_ENDS.md`: only when something failed and why.

**Orient once.** On Continue the first call is `BRAIN boot --restore "<request>"` (from the brain folder). Its block is the state: the merge is done, the next failing feature, the last check and the files are named. Do not re-derive any of it with `git log`, `git branch -a` or `ls`. In one call read `.brain/DECISIONS.md` (earlier choices bind this chat) and the files the next feature touches, nothing else.

**Check once per feature.** Write one small check per feature (a script for logic, a Playwright script for anything visual). Run it once with `BRAIN check <id> -- <command>` from the project: it records the result in `.brain/checks.jsonl`, sets `passes` and commits both. Fix and re-run only on a failure. Run the whole suite once at the end with `BRAIN check smoke -- <command>`, not after every step; if boot says the last smoke check passed on the code you start from, do not run it at the start. No deliberate-break runs unless asked.

**Few turns.** Put a step's writes, its check and its commit in one shell call where they fit. End the chat with one call that updates `DONE.md` and `PROGRESS.md`, commits and pushes.

**Visual work** (game, web page, phone screen): the check is a short Playwright script (installed: `require('playwright')`, `chromium.launch()`) that loads the page at 390 px wide, checks it is not blank and has no sideways scroll, and drives the main interaction and sees the state change. Keep it in the repo; extend the same script for later features rather than writing new ones.

**Review.** A fresh reviewer only for a requirement no scripted check covers (wording, layout taste, a document); give it that requirement and the changed files only. Scripted checks that map one to one to requirements are the review.

Deployable work ends merged in `main` with `BRAIN release --run-gates --push`, which pushes only on a green gate and never forces. Never skip or disable a test to get green.
