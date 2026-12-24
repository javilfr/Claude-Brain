---
name: brain-learn
description: Close a session; what was learned.
---

# Learn

Write a lesson in the moment, in one sentence, at three points: he corrects something; a check failed and you found the cause; work was lost or done twice.

- About this project: `BRAIN lesson "When …, do …, because …" --paths <folders>`. It stays in the project's private repository. `BRAIN lessons <words or folders/>` finds the ones that fit an item; `BRAIN lessons gather` joins those of every branch.
- Useful in every project: `BRAIN learn note --text "<what to do and why>" --class <task class> --evidence gate:<id>` (or `test:`, `run:`, `review:<file>`: something this session did). The brain is public: no names of projects, people or files.
- He corrected something the brain itself says: `BRAIN learn correction --kind fact|quality --item <id> --quote "<his words>" --text "<the right wording>"`.

He states how he wants things from now on ("always", "never", "from now on"): in the same turn, `BRAIN rule add --quote "<his exact words>" --text "<the rule in one plain sentence>"`, with `--replaces <id>` when it changes an older one (`BRAIN rule list`). Every new chat then has it, and anybody can read it: say what a chat does, in English, without his reason and without anything about him. When he takes one back ("forget the rule about …"): `BRAIN rule drop <id> --quote "<his exact words>"`. A rule for one project only, and an order with an end ("until Tuesday"), go in the project's `.brain/DECISIONS.md`.

A line of your own about how things should look goes in only after a blind reading, with its price beside its mark (`evals/looks/README.md`): one that only sounded right made two apps worse.

## Close (every session that changed files)

`BRAIN close --push`. It says where the records are: on main, or what is still missing. There is nothing to commit, merge or ask him for.

## He asks what was learned

The lessons are sorted once a week by themselves, at a `BRAIN close --push`. When he asks, or when that line says the sorting was left or did not work: `BRAIN learn consolidate`, from any chat. It takes what other branches still hold, checks it and lands it on main.

Then read what is new, the latest at the end: `git fetch -q origin main && git show origin/main:learning/CHANGELOG.md | tail -60`, and his own rules with `BRAIN rule list`. Tell him in at most five plain sentences what chats now do differently.
