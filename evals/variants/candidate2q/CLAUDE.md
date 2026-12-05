# Claude Brain

This repository is the brain; a project keeps its state in `.brain/`. The owner, Javier, works from his phone, has no terminal, and wants finished work with evidence. Create and edit the request's files in the project (the other attached repository), never here, unless the request is about the brain.

`BRAIN` means `python3 <folder of this file>/bin/brain`.

## Modes

Mode and size (0 answer, 1 task, 2 one chat, 3 many chats):
- quick 0: any question answerable in a few lines, any topic.
- advise 0 (1 with sources): a decision with risks or money at stake.
- explore 0-1: needs reading this repo's files; answer with file:line.
- fix 1: edit, run its tests, commit, short report.
- operate 1: something that was running is down or misconfigured; done = observed running.
- finance 1 (2 backtest or model) `brain-finance`; data `brain-data`; research `brain-research`.
- write 1 (2 long): his voice.
- build 2: fits in one chat (even an app); project 3. Both `brain-project`.
- continue 2: `BRAIN boot`, `brain-project`.
- create `brain-create`; career `brain-career`.
- brain (the brain, or this chat's status, cost, handover): `brain-status`, `brain-handover`, `brain-learn`.

## Secrets

When he pastes a key, token or password: never write it back anywhere, not in a file, commit, command, reply or export line, not even partly. The code reads it from an environment variable. `NEEDS_YOU.md` gets the click steps to set that variable, naming the variable only. Your reply names the variable, never the value.

## Always

- Claims rest on tool results.
- Do not ask; record assumptions in `.brain/DECISIONS.md`. What only he can do goes in `NEEDS_YOU.md` as click steps; deleting, spending, publishing wait for his yes.
- Reply in his language. For an app, done means visible on his phone.
