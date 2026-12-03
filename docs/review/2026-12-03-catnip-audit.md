# Audit: what the first large project taught the brain

3 December 2026. The brain's first large project, a game, ran from mid November to today: 29 recorded lead sessions, up to 15 chats at once, 100 branches, 21 builds offered to the owner. This audit read all of it (the project's `.brain/`, its git history, its 447 lessons, its owner pages) and asked one question: where did the brain's method fail or go missing, so that every later project starts better.

Three helper memos hold the detail and are kept in the project under `.brain/reviews/2026-12-03-brain-audit/`: A (every lesson classified), B (how the work was organised, stage by stage, with 30 incidents) and C (what the owner saw). Numbers below were computed in this session from the project's own records.

## The short version

1. **The brain learned almost nothing from its biggest project.** Records stayed in the project because most chats had no writable brain. Fixed: `brain learn harvest`.
2. **Long chats were the cost.** Re-reading the conversation was 43% of $2,682. Fixed in part: a context meter, one handover mark, measured numbers in the method.
3. **Helper wages were fiction.** 93% of helpers ran over, by a median of 3.4 times. Fixed: wages now learn from real use, and the real model is recorded.
4. **Nothing in the brain knew about more than one chat.** The project invented 34 conventions by hand and they went stale. Fixed: `brain stream`.
5. **A new chat could not tell it was reading an old state.** Fixed: `brain boot` now warns.
6. **The owner's pages stopped being true.** 67 items waiting for him, 15 of them old builds to try. Fixed in part: `brain needs`, `brain decide`, a short checklist.
7. **Green did not always mean working.** Checks ran in dirty checkouts and on the wrong platform. Fixed in part: `brain gate --worktree`, new evidence rules.

## 1. Learning never reached the brain

| In the project | In the brain before this audit |
|---|---|
| 29 session records, $2,682 at list prices | 6 ledger rows |
| 151 helper contracts, 122 settled | 49 hires (30 settled) |
| 447 lessons | 31 learned lessons (of 73 memory items) |

Cause: a session records into the brain only at `close`, and only when the brain is attached and writable. Builder chats were opened with the project alone. The project's own folder was the only durable copy, and nothing read it.

The brain's picture was therefore wrong in ways that mattered. Before: "100% of 30 settled hires stayed within the wage; median use 0.04x". After taking in the project's 122 settled contracts the truth is the opposite (section 3).

Of the 447 lessons: 396 are about the game itself and stay in the project; 46 are about method (grouped into 8 themes, all acted on below); 5 are defects of the brain. The file itself was damaged by hand-writing: 442 lines used `lesson` where the brain reads `text`, none had an id, 20 pairs were exact duplicates. Recall saw none of them.

**Changed:** `brain learn harvest` reads a project's session records, settled hires and gate runs into the inbox, idempotently, keeping numbers and classes and dropping everything that names the project. Recall now reads hand-written lesson lines. The project stub gives chats without the brain a one-line lesson format. Consolidation works in a brain-only session even when a project folder sits beside it.

## 2. Where the money went

| | share of $2,682 |
|---|---|
| Re-reading the conversation (cache reads, 5.82 billion tokens) | 43% |
| Writing new context to the cache | 34% |
| Output, including thinking (23.8 million tokens) | 22% |

- The median turn carried 273,000 tokens of context.
- 11 sessions ran past 800 turns and were 69% of the cost. One ran 84 hours of wall time and cost $425.
- `method/efficiency.md` said cached re-reads were 7% of cost. That was one short session. For long work it pointed the wrong way: it said to attack output first.
- The project used four different handover marks (30, 40, 50 and 60% of the window) in different documents.
- 25 of 29 session records had no size and none had a class, so nothing could be learned per kind of work.
- Cost reporting covered lead sessions only. Sibling chats without the brain were never counted, so the real total is higher.

**Changed:** the method page now shows both measurements and one rule (about 200,000 tokens, then finish the item and hand over); `brain checkpoint` prints the context weight past the mark and what each further turn re-reads; `brain boot` stores the request's size and class so `close` records them.

## 3. Helpers

- 151 contracts: 122 settled, 17 left open, 12 abandoned.
- 146 were recorded as sonnet at medium effort. They ran on larger models. Everything the router learned from them was filed under the wrong model.
- 53 were filed under the class `answer`, because a goal phrased as an outcome was read as a question.
- Median use was 3.37 times the wage; 93% ran over. Medium tasks: 152,000 tokens against a wage of 24,000. Large: 327,000 against 100,000. Actual cost about $1,012 against wages of $132.
- Hiring through the brain stopped on 26 November, when the project moved to sibling chats. The brain has no record of anything after.
- A flaky crash: `hr hire --dry-run` failed whenever the router chose to explore.

**Changed:** a hire is never an answer; `hr hire --model/--effort` lets the lead state the real model and prices the wage on it; `hr settle` records the model the transcript shows; `close` bounds the time it spends re-running helper checks; the crash is fixed and tested. Harvested hires now set the wages (section 9 shows the before and after).

## 4. Many chats, no support

Memo B traces 13 stages, from one chat to a programme of eight builders with a producer, across two accounts. The brain had a lease for "another chat is here" and nothing else, so the project invented its own tools: a chain file, a stream table, stream briefs with a Progress section, a merge driver for bookkeeping files, a branch register, an open-requests file, a patches inbox, a registry and a board, per-chat handover files, decision labels per chat, scheduled restart tasks, a producer chat.

What went wrong, with the count of separate incidents in memo B:

- Work lost: an unanchored ignore rule hid files; helpers died with their chat; a committed symlink overwrote another checkout's data.
- Stale tables: the registry, the board and the branch register were each wrong within two days. The lead branch changed name six times; the chat on the owner's machine kept fetching a dead name.
- False state: a chat started by another chat was a day behind its remote; the default branch showed a checkpoint six days older than the work.
- Accepted commits that carried other people's unfinished files; a sweep-commit that put three helpers' work under a status message.
- Usage ran out three times and every chat stopped mid-item.
- The whole-suite gate hit the one-hour cap and froze merging while it ran.

**Changed:** `brain stream` keeps one small registry (integration branch, cap, streams with owned paths) and derives the board from git on every call: accepted work waiting, changes outside owned paths, overlaps, stale streams, unanswered requests, patches. It refuses to rename the integration branch, to overlap ownership, to exceed the cap, or to close a stream with unmerged accepted work. `method/streams.md` and the `brain-streams` skill hold the working rules.

## 5. Starting from an old state

`brain boot` printed whatever `.brain/STATE.md` said in the checkout it was given. In this very session it reported "Build 10, chat 17" for a project that is on Build 21 with a checkpoint written today on another branch.

**Changed:** boot now says when the checkout is behind its remote branch, when the integration branch or the newest known branch holds a newer checkpoint, and when the checkpoint is days older than the newest work commit. On the project's default branch it now prints: "branch … holds a newer checkpoint (2026-12-03 03:24) than this checkout".

## 6. What the owner saw

- `NEEDS_YOU.md`: 67 items, 67 KB. 14 closed, none marked closed after 29 November. 15 "try build N" items were never retired when the next build came. The brain counted an item as closed only if it contained the word RESOLVED; ANSWERED and DONE stayed open.
- `STATUS.md` is written only at a checkpoint and missed the newest items.
- The requirements ledger took everything in and closed little: 42 done of 400, none closed after 26 November. The generated checklist listed all 358 open lines.
- Some fixes were reported done more than once before they were (a camera, pop-in, door stutter, speed).
- `DECISIONS.md` reached 171 KB with three numbering schemes; handovers told the reader to read its tail.
- The owner's pages on the default branch froze on 26 November. (The code there is the 27 November release; later builds were offered by changing one preview pointer. So the state there matches the code there; what is stale is everything the owner reads.)
- The channel to the chat on his own machine died on 29 November and nobody noticed.

**Changed:** `brain needs` (add at the top, a new build retires the old one by key, close with any of the words used, tidy to an archive, list what is stale); `brain decide` (ids that cannot collide between chats, owner rules marked and listable, tidy to an archive, hand-written rows left alone); the checklist shows the 15 newest open lines and a count.

## 7. Green that was not

- A fix declared safe for the owner's machine passed every cloud test and was not: two prepared builds would have drawn a white screen there. The cloud's graphics stack allows more than his does, so no cloud run could show the fault. It cost a day, and led to a chat on his own machine.
- Two lessons record checks that were trusted before anyone had seen them fail.
- Gates ran in a checkout that other work was changing: reds that were nobody's, and one green that was an accident.
- Twelve gate rows and nine releases were recorded for 21 builds: most builds went out past the brain's release path, because the gate took over an hour and the path did not fit.

**Changed:** `brain gate --worktree [--commit]` runs on a clean copy of one commit, borrowing build products by link, and `brain release --commit` ships the commit that passed while work goes on. `method/quality.md` now says what counts as evidence: a check seen to fail first, on the platform that matters, on a clean copy, pictures opened, and a returning complaint reopens the line.

## 8. What is not done

Open tickets in `docs/plan/tickets.json`:

- CB-312 owner pages on the release branch: publish `STATUS.md` and `NEEDS_YOU.md` there at each checkpoint, so what he opens is current.
- CB-313 requirements: `reopen` with a count, a stale report, and intake that groups a long dictated message instead of one line per sentence.
- CB-314 a usage governor: what the open chats will spend this week against the plan's window, before the limit is hit.
- CB-315 the file channel to a chat on the owner's machine, with a check that it is still alive.
- CB-316 move the game project itself onto `stream`, `needs` and `decide` (done from its own lead chat, not from here).
- CB-317 cost across all chats of a project, not only the ones that closed through the brain.
- CB-318 two `brain run` logs in the same second share a file name.

Not verified here: the clean-copy gate on macOS or Windows; a patch whose apply conflicts; the stream board on a repository as large as the game's.

## 9. Training: before and after

See the end of `docs/BUILD_STATUS.md` for the figures after consolidation.
