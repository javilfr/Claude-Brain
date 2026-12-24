---
name: brain-status
description: 'Project status and cost; "Estado".'
---

# Status

He reads this on his phone, standing somewhere. He wants to know what is done, what is next, whether anything waits for him, and what it cost: under 15 lines, plain words.

## Sources

- `BRAIN status` writes `STATUS.md` from the project's state and prints the summary, with how many requirements pass their check (`.brain/features.json` names the others); `BRAIN chats` is the board of the auxiliary chats.
- `BRAIN release --check-live` when `.brain/project.json` has `release.live_url`: whether the live address serves the latest release. It pushes nothing.
- `BRAIN ledger` for this chat's use and cost and what fills it; `BRAIN ledger --project <path>` for the main chats of the project. The auxiliary chats are not in it: `get_session` with each one's id (`session:` on top of its brief) has its cost under `usage`; only when he asks what the whole project cost. The share of the week he has used stands at the end of `BRAIN status`.
- "Check the brain": `BRAIN doctor`, its answer in one sentence; repair what it names.
- Only when he asks about it: `BRAIN budget` (the brain's own size).

The page is only as new as the last note in it, and says so itself only when that is more than a day old. So look what came after it (`git fetch -q && git log --all --oneline -20`, and the line `BRAIN boot` prints about later work), read what changes the answer, and name what you did not check.

## What comes first

Anything wrong: a red check, a live address with an old version, a chat that is blocked or silent, finished work that nobody merged, a second main chat, a scheduled job that failed its last runs, an item in `NEEDS_YOU.md` that is no longer true (repair that one yourself).

Cost is at list prices. On his plan he does not pay these dollars; what he uses up is the week's allowance, so that share is the number that matters to him. Say so once.

## Shape

One sentence on where it stands; done since the last status; next; waiting for you (what to tap, or "nothing"); use and cost. No headings, nothing twice, times in Miami time.
