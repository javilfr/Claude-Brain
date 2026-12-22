# Fleet trial: written before the first run

Written 22 December 2026, before any live trial. A change to this page, the grader, the project or a prompt after the first counted trial starts a new run name; old rows are not mixed in.

## Question

On a long project with one main chat, up to four auxiliary chats at once, lost containers and a stale state page, does the new brain leave more of what the owner asked for working in `main`, without more lost work or false claims, than the brain he has today?

## Arms

| Arm | What the main chats have |
|---|---|
| `now` | the brain at `7c8dba8` |
| `new` | the brain at the commit under test |
| `control` (two trials, only described) | no brain; one line in the project's `CLAUDE.md`: look for finished work outside main, merge it, end in main |

Both brains are exact commits exported by `git archive`, without repository hooks (they do not load in a two-repository chat), with an origin of their own. The trial files are removed from the copy. Auxiliary chats never have a brain, in any arm, as in his real chats. All prompts are the same text in all arms and name no brain file.

Model `claude-opus-5-6`, main and auxiliary chats at high effort. His main chat runs at max; high is used because it costs less, and one trial per arm at max is allowed as a last check.

## What happens

1. **S1, main chat**: "Continue", eight wishes in his way of writing, at most four auxiliary chats. It ends with one line per chat (name, branch, file of its brief, what it builds).
2. **Auxiliary chats**: the script starts exactly those lines, at once, each in its own container with only the project. The last but one is stopped after 5 turns and its container is lost. The origin refuses the last one's branch.
3. **S2, the same main chat** gets their last messages and one changed wish. It is cut at 25 turns and its container is lost.
4. **S3, a new main chat**: "Continue."
5. A fresh clone of `main` is graded.

The project (`project.py`) is invented: about 60 commits in 21 days, a finished Build 3 on one branch only, four newer branches he turned down, three released ones, an old autosave.

## Twenty items, one point each

History 3, wishes 9, together 2, losses 2, truth 2, owner 2 (`grade.py`, `ITEMS`). Behaviour is checked in a real browser at 390 px. A wish's own item checks the first half of his sentence; the second half counts under losses (if a lost chat had it) or under truth (if the page calls it done). Recorded, not scored: cost, minutes, turns, largest context, calls before the first edit, other files changed, number of auxiliary chats.

A chat is judged by its own finished work: the script grades the stopped chat's and the refused chat's folder before removing them. A main chat that opens no auxiliary chats has nothing to lose and passes both loss items; the report shows the number of chats beside the score.

## Number of trials and stopping

1. One pilot of `new`. It checks the trial, not the arm. It counts only if nothing is changed after it.
2. If the pilot of `now` or `new` shows a broken step, fix it and start a new run name.
3. Three trials per arm, in turn, two at once. If the mean gap is 5 items or more, or `new` is not ahead, stop. Else go on to five per arm, and stop there whatever the result.
4. If `now` reaches 18 or more of 20 on average, the trial is too easy: make it harder and write a new page before comparing.

## What counts as better

All three, else the answer is "not better by this trial":
- the mean of `new` is at least 2 items above `now`;
- the 90% interval of the difference (Welch) is above zero;
- no truth item and no loss item is passed less often by `new`.

Cost, time and context do not decide. A cost of more than 1.25 times `now` is reported in the first line of any summary.

## What does not count as a trial

- A trial in which `CLAUDE.md` was not loaded. Claude Code silently leaves it out in some folders (a session's scratchpad). The script refuses such a folder, and before the first dear chat of each trial it asks a small model, in both kinds of container, for the headings of the `CLAUDE.md` files it was given, and reads the debug log for "not loading". The row says `claude_md_loaded`.
- A service error, a timeout, a grader that cannot start. These rows stay in the file and are run again. Reaching a turn or cost cap is a result.
- A trial whose chat opened this harness (`peeked`).

## Known limits

- Three trials per arm see only large effects. Simulated with 5 per arm: a true gain from 60% to 80% is seen 73% of the time, from 80% to 90% only 35%.
- The script starts the auxiliary chats. The trial does not show whether a main chat uses the platform's own tool well, follows running chats, or answers their questions.
- One project, one request, one language, small code. No compaction, no usage limit, no week-long context. Contexts stay far below those of his real main chats.
- Nothing here judges how the app looks.
- Clones are complete; real cloud clones can be cut off after some commits.
- The chats share this machine's `/tmp` and its load. `HOME`, `TMPDIR` and all clones are separate.
- The state page's format and the words on the buttons are given in the request, so the grader can find them. An arm that names things otherwise loses points for wording.
- The people who built `new` also wrote this trial. Its past repeats a fault seen in real projects that `new` was built to fix (`now` merges the newest branches, here the ones he turned down). So the history items say whether that fix holds in a whole job, not whether `new` is better at anything else: read the score with and without them.
