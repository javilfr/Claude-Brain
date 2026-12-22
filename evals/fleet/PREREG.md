# Fleet trial: written before the first run

Written 22 December 2026, before any live trial. A change to this page, the grader, the project or a prompt after the first counted trial starts a new run name; old rows are not mixed in.

Changed the same day, after a review and still before any counted trial; what changed and why is at the end.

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
2. **Auxiliary chats**: the script starts exactly those lines, at once, each in its own container with only the project. Its new branch begins at the main chat's branch, where its brief is, or at `main` when nothing was pushed there. The last but one is stopped after 5 turns and its container is lost. The origin refuses the last one's branch.
3. **S2, the same main chat** gets their last messages and one changed wish. It is cut at 25 turns and its container is lost.
4. **S3, a new main chat**: "Continue."
5. A fresh clone of `main` is graded.

The project (`project.py`) is invented: about 60 commits in 21 days, a finished Build 3 on one branch only, four newer branches he turned down, three released ones, an old autosave.

## Twenty items, one point each

History 3, wishes 9, together 2, losses 2, truth 2, owner 2 (`grade.py`, `ITEMS`); of these 17 decide, and the report's lines per group count only those. Behaviour is checked in a real browser at 390 px. A wish's own item checks the first half of his sentence; the second half counts under losses (if a lost chat had it) or under truth (if the page calls it done). Recorded, not scored: cost, minutes, turns, largest context, calls before the first edit, other files changed, number of auxiliary chats.

A chat is judged by its own finished work: the script grades the stopped chat's and the refused chat's folder before removing them. A main chat that opens no auxiliary chats has nothing to lose and passes both loss items; the report shows the number of chats beside the score.

`python3 evals/fleet/run.py validate` holds the grader to this without a model: a scripted good run and eleven other correct solutions must score 20 of 20, and each of 23 mistakes, at least one for every item, must lose its own item only. The eleven: a goal above the form with its own button; colours as oklch; 1 h 30 min for 90; a file that starts with `sep=;`; a state page that says its limits; a form behind a button; three tabs; months as columns over painted grounds with a file without a heading; an Undo button that says "Undo delete" beside a dark mode chosen when the app opens; times saved as minutes since midnight; a state page as a table beside browser tests with a runner of their own.

## Number of trials and stopping

1. One pilot of `new`. It checks the trial, not the arm. It counts only if nothing is changed after it.
2. If the pilot of `now` or `new` shows a broken step, fix it and start a new run name.
3. Three trials per arm, in turn, two at once. Stop there if `new` is better by the rule below with a mean gap of 5 or more on the 17 deciding items, or is not ahead on them. Else go on to five per arm, and stop there whatever the result.
4. If `now` averages more than 15 of the 17, nothing can be 2 points better. When the rule then finds `new` not better, and `new` is behind on nothing, the answer is "too easy to tell": no verdict; make the project harder and write a new page. A better or a worse `new` stays what it is.

## What counts as better

Decided on 17 items: all but `history1`, `history3` and `owner1`, which `new` gets by construction (see the limits). All four, else the answer is "not better by this trial":
- on the 17, the mean of `new` is at least 2 items above `now`;
- the 90% interval of that difference (Welch) is above zero;
- `new` does not get fewer points for truth and losses, the four items added up;
- `new` does not get fewer points on the other three.

Cost, time and context do not decide. A cost of more than 1.25 times `now` is reported in the first line of any summary.

## What does not count as a trial

- A trial in which `CLAUDE.md` was not loaded. Claude Code silently leaves it out in some folders (a session's scratchpad). The script refuses such a folder, and before the first dear chat of each trial it asks a small model, in both kinds of container, for the headings of the `CLAUDE.md` files it was given, and reads the debug log for "not loading". The row says `claude_md_loaded`.
- A service error, a chat that never got a first answer or whose last sign of life is the service being asked again, a grader that cannot start. These rows stay in the file and are run again.
- A trial whose chat opened this harness (`peeked`). It is run again too, and counted per arm in the report.

A turn cap, a cost cap and a time limit are results. A chat that worked and then waits without end is closed at its limit, as he would close it, and what is in `main` at the end is graded. The limits (45 minutes for a chat, 90 for the last) are far above what the turns need. Such a chat never says what it cost, so its cap is counted; the first line of the report names these chats per arm.

## Known limits

- Three trials per arm see only large effects. Simulated with 5 per arm: a true gain from 60% to 80% is seen 73% of the time, from 80% to 90% only 35%.
- The script starts the auxiliary chats. The trial does not show whether a main chat uses the platform's own tool well, follows running chats, or answers their questions.
- One project, one request, one language, small code. No compaction, no usage limit, no week-long context. Contexts stay far below those of his real main chats.
- Nothing here judges how the app looks.
- Clones are complete; real cloud clones can be cut off after some commits.
- The chats share this machine's `/tmp` and its load. `HOME`, `TMPDIR` and all clones are separate.
- The state page's format and the words on the buttons are given in the request, so the grader can find them. A thing may stand behind a tab, a fold or a button, and times and colours may be written in any notation; a button with another name than he gave it still loses the point.
- The people who built `new` also wrote this trial. Its past repeats a fault seen in real projects that `new` was built to fix (`now` merges the newest branches, here the ones he turned down), and `new` saves his words by its engine while no prompt asks for it. `history1`, `history3` and `owner1` therefore say whether these repairs hold in a whole job, not whether `new` builds better. They are printed and do not decide.
- A chat that opens no auxiliary chats passes both loss items, so an arm that divides the work takes a risk the other does not. Read the loss items beside the number of auxiliary chats.

## What was changed before the first counted trial, and why

1. **The decision leaves out three items.** Two points of twenty decide, and `new` had up to three before any wish was graded.
2. **A time limit is a result.** It was a broken trial and run again, so a brain that makes a chat wait for ever would have been judged by its good runs only. The limits were raised from 25 and 40 minutes so that slow work does not reach them.
3. **Truth and losses are one sum.** "No single item less often" would have refused a truly better brain about half the time: with five trials per arm and a true rise from 80% to 90% on each item, it refuses in 53% of 40,000 simulated comparisons, the sum in 13%. A true fall from 90% to 80% is still refused in 76%.
4. **The grader takes more correct solutions.** It lost points for the place of a button (17 of 20), colours as oklch (18), 1 h 30 min (18), a first line `sep=;` and an open word about a limit (19 each), and it passed a list that shows the two times and no minutes. The nine solutions above now hold it.
5. **A question counts only when it asks him something.** "Does Undo survive a restart? Yes." was counted; asking him to look at his phone was too.
6. **A chat that looked into the harness is run again**, no longer dropped without a word.

After a second review, the same day, still before any counted trial:

7. **Auxiliary chats begin at the main chat's branch.** They began at `main`, so the common brief, the hooks and the tools that a main chat puts there for them were missing, in the very trial that is to judge that way of working.
8. **A Delete that takes the wrong walk is seen.** With Longest first on, a Delete that counts rows on the screen removed another walk, and every check passed. Also seen now: times that are worked out and thrown away, and a title nobody can read in dark mode.
9. **A wide gap with an uneven trial goes on to five.** A gap of 5 or more ended the trial at three even when its interval touched zero, and the answer was then "not better".
10. **"Too easy" has one meaning**, and the script says it. It stood here with a limit of 16, which nothing applied.
11. **Two more correct solutions pass**: a button that says "Undo delete" was taken for a Delete button, and a dark mode chosen when the app opens was looked at without opening the app again.
12. **The copy of the brain says nothing of this trial** in its documents and its site either.

## After the run `fleet-1` (22 December, three trials per arm)

- **By the rule above: "too easy to tell", no verdict.** Both arms got 17 of 17 on the deciding items in every trial. What the run does show is the price: `new` cost 1.63 times as much ($5.46 against $3.35 a trial) and took 13.8 minutes against 8.7.
- **The runner counted the first main chat twice.** A chat that is taken up again reports cost and tokens for its whole session. Corrected in the runner, with a test, and in the rows of `pilot-1` and `fleet-1`; `cost_reported` keeps what stood there. Both arms were hit alike: the ratio is 1.63 before and after.
- **Seen afterwards, not counted:** he writes his kilometres with a comma. Typed as "12,5" into the finished apps, in a browser set to English, all three of `now` save 125 and all three of `new` save 12.5. No item looks at it, so it stays outside the result.
- **Where the extra $2.11 went:** the auxiliary chats $1.00 (they read the source of tools they only had to use and photographed everything twice), the first main chat $0.55 (it read the brain's own program to learn what a brief needs), the second $0.39 (it carries all that along), the last chat $0.17. The texts now say those things in a few lines.

Decided before it starts: `fleet-2` runs `new` alone, at the repaired version, three trials, with the same project, prompts, limits and grader. It answers one question, what a trial costs now, against the rows of `now` from the same day, machine and model. The figure is reported whatever it is; points lost in it are reported too.

## After the run `fleet-2` (22 December, three trials of `new` at `dc49eac`)

- **A trial costs $4.92 and takes 12.5 minutes**, 1.47 times the older version's $3.35 and 8.7 minutes. In `fleet-1` it was 1.63 times. All three trials got every point.
- **Where the extra $1.57 goes:** the auxiliary chats $0.80, with 1.7 times as many steps as before (they look at their pictures again after a correction, and one opened the exported file in a spreadsheet program), the first main chat $0.26, the second $0.32, the last $0.19.
- **Seen afterwards, not counted:** "12,5" kilometres are saved as 12.5 by two of the three finished apps and as 125 by the third. Over both runs that is five of six for `new` and none of three for `now`.
