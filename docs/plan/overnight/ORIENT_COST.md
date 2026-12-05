# Where the brain's per-chat cost goes on long projects (W14, 5 Dec)

Question: on four-chat projects the brain finishes everything but costs ×1.6 plain on Sonnet and ×2.0 on Opus (RESULTS.md §7–§9). Where do the extra turns and tokens go, and can boot remove them without losing continuity?

Sources: the result JSON of every chat in `evals/runs/e16longA.raw`, `e16longB.raw`, `e20longopus.raw`; and, new tonight, the tool calls of every chat in `evals/runs/e23orient.raw/*.tools.json` (`run_whole.py --save-raw` now also saves each chat's tool trace from the CLI transcript; `evals/orient_cost.py` classifies them). The older raw files hold only the final result, not the calls, so for e16/e20 the split below rests on turn, token and helper counts plus the chats' own reports.

## 1. What the numbers say

Per chat, averaged over all chats of the run (from the raw result files):

| Run | Arm | Turns per chat | $ per chat | $ per turn | Context at the end | Output tokens | Helpers spawned |
|---|---|---|---|---|---|---|---|
| e16 Sonnet (A+B) | plain | 6.3 | 0.095 | 0.015 | 24.5k | 3.2k | 0 |
| e16 Sonnet (A+B) | modes2 no hooks | 7.4 | 0.154 | 0.021 | 32.7k | 5.2k | 0 |
| e20 Opus | plain | 9.9 | 0.375 | 0.038 | 33.2k | 7.7k | 0 |
| e20 Opus | modes2 no hooks | 16.2 | 0.804 | 0.049 | 47.9k | 12.6k | **12 of 12 chats** |

Two different stories:

- **Sonnet**: only +1.1 turns per chat. Most of the extra cost is per turn (+40%): about 8k more tokens of context in every turn (the brain's CLAUDE.md, skill and agent listings, and a longer working history) and 60% more output (the brain writes tests and notes plain does not).
- **Opus**: +6.3 turns per chat and a fresh **reviewer helper in every chat** (12 of 12), each starting cold and re-reading the request and the code. The chats' own reports show the rest: a Playwright suite written and re-run, then "I broke the app on purpose twice to make sure the test catches it" (PWA chat 2, chat 3), and a reviewer pass after all checks already passed. This is checking, not orientation, and it is the larger part on Opus.

## 2. Where the calls go (e23, Sonnet, candidate2 without hooks, 4 runs per chat)

`python3 evals/orient_cost.py evals/runs/e23orient.raw`, baseline rows only (calls per chat; a call is classed by its first match: orient, then check, write, read, commit):

| Chat | orient | read | write | check | commit | other | calls |
|---|---|---|---|---|---|---|---|
| 1 | 0.8 | 0.0 | 3.0 | 0.5 | 0.0 | 0.0 | 4.2 |
| 2 | 2.8 | 0.2 | 1.8 | 1.0 | 0.5 | 0.5 | 6.8 |
| 3 | 3.0 | 0.8 | 1.5 | 0.8 | 0.5 | 0.5 | 7.0 |
| 4 | 3.8 | 0.5 | 2.2 | 1.0 | 0.8 | 0.0 | 8.2 |

From chat 2 on, **orientation is 40–46% of all calls**. Reading the traces, the same three moves repeat every chat:

1. **Git archaeology** (1–2 calls): `git status; git branch -a`, then `git log --oneline --all`, `for b in 1 2 3; do git ls-tree -r --name-only origin/claude/chat-$b; done` to work out which earlier chat branch holds the newest work, then `git checkout -b … origin/claude/chat-3`.
2. **Re-reading the state** (1 call): `cat DONE.md .brain/DECISIONS.md NOTES.md` plus `ls`, to learn which requirements are done.
3. **Re-reading every file** (1 call, up to 10k characters in chat 4): `cat app.js index.html style.css sw.js tests/*`, including files the chat will not change.

And in checking: **rediscovering how to run the browser check** each chat (`which chromium google-chrome`, `pip list | grep playwright`, `ls /usr/lib/node_modules`, starting and killing `http.server` on new ports), 2–5 calls in a PWA chat.

The brain's own procedure was mostly ignored on Sonnet: in 16 baseline chats `brain boot` ran 3 times, `features.json` was never written, `brain checkpoint` never ran. The always-loaded table is what Sonnet follows; the `brain-project` skill was not invoked.

## 3. Changes

Engine (`engine/orient.py`, wired into `engine/detect.py`; tests `tests/test_orient.py`):

- **`brain boot` prints a continue block** for the project (managed or not), read from the newest saved work, which is the earlier chat's branch when the checked-out branch lacks it:
  - the earlier chat's branch and the exact merge command (`git -C <project> merge --no-edit origin/claude/chat-3`), or with `--restore` the merge done (clean tree only, conflicts aborted and said, never forced);
  - `.brain/features.json`: n/m pass, the next failing feature with its check, the ones after;
  - when there is no features file, `DONE.md` in one line (`DONE.md: 7 done (R1-R7), none marked not done`);
  - the last recorded check (`.brain/checks.jsonl`) and whether it ran on the code the chat starts from ("no need to re-run it before starting"), else how many files changed since;
  - the kept check scripts and, for web work, the browser-check recipe that works here;
  - the files with line counts and the last touched files, the last progress line, and "working tree: clean on <branch>; nothing else to verify before you start".
  - It replaces boot's separate chat-branch lines (no repetition) and stays inside boot's 1,500-byte cap.
- **`brain check <feature-id|smoke> -- <command>`** runs a check once, records it in the committed `.brain/checks.jsonl`, sets that feature's `passes` flag and commits both, so the next chat sees the result without running it again.

Procedure (`evals/variants/candidate3`, candidate2 plus these edits):

- Continue row: first call `BRAIN boot --restore "<request>"`; trust its block: no `git status`, `git log`, `git branch -a`, `ls`, `cat DONE.md` or notes re-read; next call reads only the files to change and reuses the kept checks.
- `brain-project` skill: orient once; one check per feature run once with `brain check`; the whole suite once at the end, not at the start when boot says it passed on this code; no deliberate-break runs unless asked; writes, check and commit in one call where they fit; a fresh reviewer only for a requirement no scripted check covers.

## 4. Trial (e23, Sonnet, `--cloud`, no hooks, ovl-pwa and ovl-stats)

RESULTS_TABLE

## 5. What this does not fix

ON_OPUS
