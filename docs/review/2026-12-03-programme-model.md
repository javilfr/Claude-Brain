# Lead, builders and a coordinator: what worked and what did not (2026-12-03)

The owner, 3 December: "for very comprehensive projects I think the model of lead chat and then specific chats building stuff with a coordinator chat ensuring perfect communication between them has been working great and should be the default for projects of large scope. Look at everything we did this way and learn from it what worked and what did not."

This is the review. The default itself is decision D-31 and `method/streams.md`.

## What was read

The first large project (the game), read-only, at the tips its branches had on 3 December 04:52 UTC:

- the coordinator's branch `claude/catnip-co1`: its brief and round-by-round log (`.brain/streams/CO1.md`, 2 December 02:15 to 3 December 04:45 UTC), its handoff note for a second coordinator, its first audit, and its 143 commits;
- the log two leads kept between two accounts (`.brain/streams/TWO_ACCOUNTS.md`);
- the release branch's history of builds offered to the owner;
- the earlier audit memo on how the project organised itself from 24 November (`.brain/reviews/2026-12-03-brain-audit/B-organisation.md` in the game's repository), which covers the stages before the coordinator.

Not read: the chats' transcripts. So what each role cost in tokens is not measured here; the earlier audit gives the only figures (a stream chat cost about $75 to $105 at list price; re-reading the conversation was 43% of the project's cost).

## The three shapes the project tried

| Shape | When | What reached the owner |
|---|---|---|
| A lead and about 15 chats, no owned folders, no board | 26 November, overnight | Nothing from that night was in a build the next morning; weekly usage went from 35% to 71% |
| A lead and 1 to 5 builder chats, each owning folders, accepted commits, gates on a clean copy | 26 November to 1 December | Builds 7 to 21: fifteen builds in five and a half days |
| A lead, 7 to 8 builder chats and a coordinator | 2 to 3 December | No build in the 33 hours after Build 21. Every chat was working; usage limits stopped all of them for at least 7.5 of 24 hours on 2 December |

The third row is not a verdict on the coordinator. It shows where the limit moved: with eight builders, the one lane through the lead's merge and the gate (about two hours a round) and the account's usage were the limits, and nothing on the board showed either.

## What worked

1. **Folders with one owner each, and an owner table a script can read.** The coordinator's first audit found one edit outside a builder's folders and one builder editing the lead's files on an assumption. From then on every such edit was flagged within the hour: a builder that edited another's file had reverted it 13 minutes after the round that flagged it.
2. **A board rebuilt from git.** Behind counts, stalls, patches and merge state came from the branches, so they stayed true. Every table kept by hand before it (stream register, branch register, ownership table) was wrong within two days.
3. **Every failing check gets an owner, and stale ones are closed.** Two "failures" were found to predate a fix and were closed instead of worked on. A hang that blocked every gate went from first report to cause in 24 minutes and to a delivered patch in an hour, because the coordinator put three builders' observations side by side.
4. **Successor checks.** At least seven builder chats were replaced by successors in one day. The coordinator checked the handoffs; the first check caught a successor told to start from a commit that lacked two sections of its predecessor's notes.
5. **Requests answered.** The first audit found 7 unanswered requests, 5 of them to the lead, the oldest 7 hours old. The hourly digest carried "decisions needed", and by the handoff the list of open decisions was empty.
6. **Merge rounds.** Accepted items were merged and tested in batches, and items that depend on each other went in one round (a collision layer, the camera fix that needed it, and the furniture that used it).
7. **A lean lead.** The lead decided, merged, gated and offered builds; it did not build or read at length. Rulings took minutes (asked at 21:48, ruled and with the builder by 21:50).
8. **A warning passed to everyone at once.** A bad commit on the lead's branch was announced to all seven builders within minutes; none had merged it.
9. **Standing down.** A builder that ran out of items pushed its Progress and stopped, instead of waiting in an open chat.
10. **A handoff note for the coordinator itself.** A second coordinator on another account took over from one file in a single round.

## What did not work

1. **The coordinator became a relay.** 143 commits in 26 hours, many one to three minutes apart: "XR4 merged the lead", "XL5 item 2 accepted", "MP2 merged the lead". Each was a message from a builder, a turn in the coordinator, a commit, and often a message on to the lead: three paid turns for a fact git already showed.
2. **The integration lane was invisible.** At one round "the queue holds 7 clean accepted items, none on the lead". A builder sat "idle by design until round 5". One merge batch was never pushed before a usage limit and was lost for hours. No line anywhere said how long accepted work had waited or when the owner last got a build.
3. **More chats than the usage allowed.** Ten chats ran into the account's limit at least three times in one day. After each pause the scheduled restarts fired while the limit still held, so chats sat idle until the coordinator woke them by hand, and every chat looked stalled.
4. **Part of the board was still kept by hand.** The failing checks, the decisions and the team table lived in a file edited each round; a successor needed five edits in a script. Alerts lingered for two hours after the cause was fixed, and the lead's own patch applications were flagged as a builder's edits.
5. **Builders fell far behind the lead.** 49 to 146 commits behind, again and again, each time needing a reminder by message.
6. **Two clocks.** The coordinator's notes used the owner's time and everything else UTC; one promised time was an hour wrong and had to be corrected.
7. **Messages crossed.** A builder's reply crossed a priority note and the note had to be sent again. Between two accounts no message was possible at all, and a shared log file was the only channel.
8. **The lead's branch changed again.** After a standing rule that the integration branch never changes, the move to a second account changed it, and every tool that named it had to be repointed.
9. **The lead owned "everything else".** Dozens of small patches to files only the lead may change queued for the lead to apply and test, which fed the lane in point 2.
10. **The coordinator ran without the brain.** It worked from git and its own file, so nothing it learned reached the brain until this review.

## What the brain does about each

| Finding | Now |
|---|---|
| Relay (1), behind counts (5) | Git is the status channel. Builder briefs say a merge, a push or an accepted item needs no message; the coordinator's brief says not to ask for or pass on what the board shows. `brain stream board --digest` gives the lead at most six lines, all read from git |
| Invisible lane (2) | The board and the digest carry a lane line: how many accepted items wait, the oldest wait, and how long since the last release. `brain boot` shows it |
| Too many chats (3) | The cap stays at four builder chats unless the owner raises it; the coordinator does not count against it and is suggested from the third builder. After a pause the rule is to wake chats, not chase them (`method/streams.md`) |
| Hand-kept parts (4) | Ownership, merge state, requests, patches and staleness all come from the registry and git; nothing on the board is typed. A failing check's owner is the owner of the file, from `brain stream owner` |
| Two clocks (6) | Briefs say to write times in UTC |
| Crossed messages (7) | Requests and rulings live in the stream's brief on its branch, which the board reads; a message is for a decision, a conflict or a change that breaks others |
| Branch change (8) | `brain stream init` refuses to rename the integration branch without `--force`, and rewrites every open brief when it is forced |
| Successor checks (worked, 4) | `brain stream set <ID> --session <new>` prints a handoff check: commits since the last Progress line, unanswered requests, patches waiting, how far behind |
| Coordinator role (worked, 1 to 5 and 8) | `brain stream add <ID> --role coordinator`: one per programme, owns no path, flagged by the board if it changes a product file, with its rules in its brief |

Not solved here: the lead as the only integrator (9) is unchanged, because a second integrator was never tried and there is no evidence for how to do it safely; the lane line makes the cost visible so the lead can batch rounds or the owner can decide. What each role costs in tokens is unmeasured (ticket CB-317 covers cost across all chats of a project).
