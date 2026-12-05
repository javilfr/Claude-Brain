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

## 2. Where the calls go (e23, Sonnet, candidate2 without hooks, 8 runs per chat)

`python3 evals/orient_cost.py evals/runs/e23orient.raw`, baseline rows (calls per chat; a call is classed by its first match: orient, then check, write, read, commit):

| Chat | orient | read | write | check | commit | other | calls |
|---|---|---|---|---|---|---|---|
| 1 | 0.9 | 0.0 | 2.8 | 0.5 | 0.0 | 0.1 | 4.2 |
| 2 | 2.4 | 0.1 | 1.8 | 0.8 | 0.5 | 0.6 | 6.1 |
| 3 | 3.2 | 0.4 | 1.6 | 0.5 | 0.4 | 0.5 | 6.6 |
| 4 | 3.4 | 0.5 | 2.5 | 0.5 | 0.6 | 0.1 | 7.6 |

From chat 2 on, **orientation is 39–48% of all calls**. Reading the traces, the same three moves repeat every chat:

1. **Git archaeology** (1–2 calls): `git status; git branch -a`, then `git log --oneline --all`, `for b in 1 2 3; do git ls-tree -r --name-only origin/claude/chat-$b; done` to work out which earlier chat branch holds the newest work, then `git checkout -b … origin/claude/chat-3`.
2. **Re-reading the state** (1 call): `cat DONE.md .brain/DECISIONS.md NOTES.md` plus `ls`, to learn which requirements are done.
3. **Re-reading every file** (1 call, up to 10k characters in chat 4): `cat app.js index.html style.css sw.js tests/*`, including files the chat will not change.

And in checking: **rediscovering how to run the browser check** each chat (`which chromium google-chrome`, `pip list | grep playwright`, `ls /usr/lib/node_modules`, starting and killing `http.server` on new ports), 2–5 calls in a PWA chat.

The brain's own procedure was mostly ignored on Sonnet: in 32 baseline chats `brain boot` ran 4 times, `features.json` was never written, `brain checkpoint` never ran. The always-loaded table is what Sonnet follows; the `brain-project` skill was not invoked.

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

- Continue row: first call `BRAIN boot --restore "<request>"`; trust its block: no `git status`, `git log`, `git branch -a`, `ls` or `cat DONE.md`; the next call reads `.brain/DECISIONS.md` and the files to change, in one go, and reuses the kept checks.
- `brain-project` skill: orient once; one check per feature run once with `brain check`; the whole suite once at the end, not at the start when boot says it passed on this code; no deliberate-break runs unless asked; writes, check and commit in one call where they fit; a fresh reviewer only for a requirement no scripted check covers.

## 4. Trial (e23, Sonnet, `--cloud`, no hooks, ovl-pwa and ovl-stats)

Arms: `candidate2-nohooks` (the baseline; 2 trials in this checkout and 2 from a clean worktree of the base branch, so they run tonight's earlier engine) and `candidate3-nohooks`, tuned in four rounds of 2 trials per task, each round reading the traces of the one before. Rows: `evals/runs/e23orient.jsonl` (24 rows, each with a `note` naming its round); traces: `evals/runs/e23orient.raw/*.tools.json`. Spend: $12.17.

| Arm | Trials | Cost per project | Turns per project | Requirements met | Projects passed |
|---|---|---|---|---|---|
| candidate2 without hooks | 8 | $0.519 | 28.6 | 107/108 | 7/8 |
| candidate3 round 1: continue block | 4 | $0.500 | 28.2 | 52/54 | 3/4 |
| candidate3 round 2: + DONE.md line, kept checks | 4 | $0.527 | 28.5 | 53/54 | 3/4 |
| candidate3 round 3: + playwright path | 4 | $0.493 | 28.5 | 49/54 | 2/4 |
| **candidate3 round 4 (final)**: + read DECISIONS.md | 4 | **$0.485** (−7%) | **26.5** (−7%) | 53/54 | 3/4 |

Per task, final round vs baseline: PWA $0.525 / 30.0 turns vs $0.631 / 35.0 (one false "done" on R6, the service worker, as the baseline had once); statistics $0.445 / 23.0 vs $0.407 / 22.2, 30/30.

Per chat (traces, calls classed as in §2):

| Arm | Chat | Turns | Calls | orient | write | check |
|---|---|---|---|---|---|---|
| candidate2 | 1 | 5.2 | 4.2 | 0.9 | 2.8 | 0.5 |
| candidate2 | 2–4 | 7.8 | 6.8 | 3.0 | 2.0 | 0.6 |
| candidate3 final | 1 | 5.5 | 4.2 | 0.8 | 2.0 | 0.8 |
| candidate3 final | 2–4 | 7.0 | 6.0 | 2.4 | 2.0 | 0.5 |

**Verdict: target not met.** The changes do what they aim at: boot ran with `--restore` in 47 of 48 continue chats, the git archaeology is gone, and orientation fell from 3.0 to 2.4 calls per continue chat (the floor is about 2: boot, then one read of the files to change; the classifier counts that read as orientation when it includes `DONE.md` or the decisions). But that saves about 2 calls per project: −7% turns and −7% cost against a ≥25% target, and n = 4 per arm cannot separate 7% from noise (baseline PWA runs range from 31 to 42 turns). Requirements held in the final round (53/54 vs 107/108).

What the rounds taught:
1. **Orientation was never most of the cost on Sonnet.** Above the floor it is about one call per continue chat. The brain's Sonnet premium over plain is mostly per-turn context (+8k tokens) and more output (tests, notes), not extra turns (§1).
2. **"Do not re-read notes" lost work.** Round 1 and round 3 told the model not to re-read notes; statistics chat 2 then skipped `.brain/DECISIONS.md`, where chat 1 recorded that only groups A and B survive cleaning, and wrote a `stats.py` that drops an empty group (R6 failed in 3 of 6 statistics runs, against 0 of 4 for the baseline, which reads that file). Round 4 restored that one read and passed 2/2. Continuity needs the decisions; it does not need the git log.
3. **Sonnet does not use `brain check`** (0 of 16 final-round chats) or the `brain-project` skill unless the always-loaded table points at it, and pointing at it (round 2) made chat 1 dearer (10.5 turns on the PWA). Only what sits in the always-loaded table changes Sonnet's behaviour; the recorded-check part of the block will matter only where a model uses it.
4. **The harness strips the browser environment.** `run_whole.clean_env` keeps neither `NODE_PATH` nor `PLAYWRIGHT_BROWSERS_PATH`, so in trials `require('playwright')` and `chromium.launch()` fail and every visual chat in both arms spends 2–5 calls finding them (`which chromium`, `ls /root/.cache/ms-playwright`, `executablePath`). A real cloud chat has both set. This inflates check turns in every long-project run so far; boot now names the `NODE_PATH` when it is missing, but the fair fix is in the harness (below).

## 5. What this does not fix

- **Opus.** This trial ran Sonnet, where the brain's extra cost is mostly per turn. On Opus the extra turns are checking, not orientation: a reviewer helper in all 12 chats of e20, deliberate-break runs, the suite re-run after each step. candidate3's skill text addresses these (reviewer only for a requirement no scripted check covers, no deliberate-break runs, the suite once at the end), but it is untested on Opus. Next: `ovl-pwa,ovl-site` × `candidate2-nohooks,candidate3-nohooks` on Opus, 1 trial, about $13.
- **The harness.** Add `NODE_PATH` and `PLAYWRIGHT_BROWSERS_PATH` to `ENV_KEEP` in `evals/run_whole.py` so trials see the browser setup a real cloud chat has; not changed here, because it changes every arm's numbers and the earlier runs' comparability, which is the coordinator's call.
- **Per-turn context.** On Sonnet the next lever is the always-loaded text (CLAUDE.md, skill and agent listings), not turns.

## 6. Reproduce

```
python3 evals/run_whole.py run e23orient --split overnight --tasks ovl-pwa,ovl-stats \
  --arms candidate2-nohooks,candidate3-nohooks \
  --variant candidate2-nohooks=evals/variants/candidate2-nohooks \
  --variant candidate3-nohooks=evals/variants/candidate3-nohooks \
  --trials 2 --model sonnet --cloud --save-raw
python3 evals/orient_cost.py evals/runs/e23orient.raw
python3 -m unittest tests.test_orient tests.test_variants
```

## 7. Opus round (e26, after the harness fix, 1 trial each)

Asked by the lead: `candidate4` = W16's `candidate2r` (mode table with sizes, short skills and agents) plus candidate3's Continue procedure, the suite once at the end, a reviewer only for a requirement no scripted check covers, no deliberate-break runs. Opus medium, `--cloud`, no hooks, first runs with `NODE_PATH` and `PLAYWRIGHT_BROWSERS_PATH` kept. Rows: `evals/runs/e26orientopus.jsonl`. Spend: $8.12.

| Arm | PWA | Website | Cost per project | Turns per project | Helpers | Requirements |
|---|---|---|---|---|---|---|
| candidate2 without hooks | $1.96, 53 turns | $1.98, 51 turns | $1.97 | 52.0 | 0 | 25/25 |
| candidate4 without hooks | $2.00, 49 turns | $2.17, 57 turns | $2.09 | 53.0 | 0 | 25/25 |

For reference (before the harness fix, so not directly comparable): e20 modes2 without hooks $3.19 and $3.58 with a reviewer in every chat; plain $1.72 and $1.86.

Reading: no gain from candidate4 on Opus (+6% cost, n = 1). Neither arm spawned a reviewer, so candidate2's lean table had already removed e20's main Opus extra, and with the browser setup kept both arms sit close to e20's plain cost. Two leaks in candidate4's traces:
1. Website chat 2: `boot --restore` refused because the chat had first written an untracked `.brain/` file; the model then merged by hand (3 extra calls). Fixed: restore now goes ahead over untracked files (git refuses, untouched, a merge that would overwrite one) and still refuses over changed tracked files. Test `test_restore_goes_ahead_over_new_untracked_files`.
2. Opus follows the skill's "`BRAIN close` before the last message" (`brain --help`, `brain close`, commit its records: 2–3 calls per chat). That is the brain's own bookkeeping; a Stop hook does it where hooks load, so in no-hook chats it is worth either dropping from the skill or making `close` commit its own records in one call.

Later (lead): candidate4's Fix row is now candidate2s's (W16, a745874): "Read, edit, then one Bash call that runs the check and commits and pushes; no git status or branch checks" (fix-chat turns 5.2 → 3.7 in W16's trial). It came after the e26 trial and does not touch the long-project modes e26 measured.

