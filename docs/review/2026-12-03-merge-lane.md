# The merge lane: every way to remove the single integrator, and what was built (2026-12-03)

The owner, 3 December, about the one thing the three-role review left unsolved ("the lead is still the only one who merges, which is where the queue formed"): "Research all about this and all possible ways and implement the fully improved."

The decision is D-32 in `docs/DECISIONS.md`; the way of working is the section "The merge round" in `method/streams.md`.

## The problem, in numbers

On the first large project, eight builder chats and a coordinator worked for 33 hours and no build reached the owner. Accepted work waited for one chat to merge it by hand and then run a gate of about two hours. At one point seven accepted items waited and none was merged. One merged batch was never pushed before a usage limit and was lost for hours. Dozens of small patches to files only the lead may change waited for the lead to apply and test them.

A two-hour gate run once per item allows twelve merges a day. Eight builders produce more than that, so any design that runs the long gate for every item rebuilds the queue.

## What was read

Two research memos, each claim with a page opened on 3 December 2026; five central quotes were then checked again against the pages.

| Source | What it says about who merges |
|---|---|
| Anthropic, "Building a C compiler with a team of parallel Claudes" (anthropic.com/engineering/building-c-compiler) | 16 agents, each with its own clone; each one "pulls from upstream, merges changes from other agents, pushes its changes". No orchestration agent. Near the end new work "started to frequently break existing functionality", and a test pipeline with stricter enforcement was added. |
| Cursor, "Scaling long-running autonomous coding" (cursor.com/blog/scaling-agents) | They "built an integrator role for quality control and conflict resolution, but found it created more bottlenecks than it solved". With a lock on a shared file, "Twenty agents would slow down to the effective throughput of two or three". |
| OpenAI, "Harness engineering" (openai.com/index/harness-engineering) | "Minimal blocking merge gates"; flaky tests are "addressed with follow-up runs"; "corrections are cheap, and waiting is expensive", and this "would be irresponsible in a low-throughput environment". |
| Steve Yegge, Gas Town (github.com/steveyegge/gastown and his essay of August 2026) | A script batches merge requests, runs the gates and bisects a red batch. With 40 agents and a 30-minute gate the queue passed 100 items and "we would get caught up in bisection loops". |
| GitHub merge queue, GitLab merge trains, Zuul (their documentation) | A queue tests each change on top of the ones ahead of it; a failing change is removed and the rest is rebuilt without it; nobody merges by hand. |
| Software Engineering at Google, chapter 23 (abseil.io/resources/swe-book) | A fast set of tests before a change lands gives "a very high likelihood (95%+)" of passing the rest; the slow tests run afterwards on batches, and a tool finds the change that broke them. |
| Shopify, Mergify, Trunk, Bors (their posts and documentation) | Batches of about eight; a failed batch is split until the failing change is found; a bounded second run for flaky tests, which also lets real intermittent bugs through. |
| Claude Code documentation on agent teams | "Break the work so each teammate owns a different set of files." Nothing is said about who merges. |

Not opened: the Uber SubmitQueue paper and Graydon Hoare's original post (both refused the fetch); they are not relied on.

## Every way considered

| Way | Evidence | Verdict |
|---|---|---|
| 1. The lead merges by hand (as before) | The game: 33 hours, no build | Replaced |
| 2. A second chat merges by hand (an integrator role) | Cursor removed exactly this | Not built: it moves the queue to another chat |
| 3. A script runs the round: merge on a clean copy, gates, send back the failing item, land the rest | GitHub, GitLab, Zuul, Bors, Gas Town's first design | **Built**: `brain stream train` |
| 4. Find the failing item by testing the merges already made (binary search) | Bors, Mergify, Google | **Built**, inside the round; one run when there is one item, about three for eight |
| 5. Two tiers: a short gate for every round, the long gate before a release | Google chapter 23; the arithmetic above | **Built**: `lane.gates` in the project file; a release still needs every gate green on the exact commit |
| 6. Trace a long gate that fails later to the landing that broke it | Google's culprit finding | **Built**: `brain stream culprit <gate>`; nothing is reverted, the owner of the files fixes forward |
| 7. Stop at the first red gate, cheapest first | Common practice | **Built** |
| 8. A stuck or timed-out run leaves the queue by itself | GitHub's check timeout, Aviator | **Built**: a timeout stops the round with a plain reason and names no item |
| 9. A bounded second run for a flaky gate | Shopify, OpenAI; Trunk warns it hides real bugs | **Built, off by default**: `lane.retry`; a gate that passes on the second run is recorded as flaky, never hidden |
| 10. The lead's yes to a patch is separate from applying and testing it | The game's queue of patches | **Built**: `brain stream patch <file> --approve`; the next round applies and tests it |
| 11. The lead can keep one stream out of the rounds | Needed so decisions stay with the lead | **Built**: `brain stream set <ID> --hold "<why>"` |
| 12. The integration branch belongs to the chat that runs the rounds, not to the lead | The game renamed its integration branch each time a new lead chat started | **Built**: a coordinator may work on the integration branch; the lead registers its own branch (`--role lead`) and the round carries it in |
| 13. Each builder pushes its own work to the shared branch | Anthropic's compiler, Cursor, OpenAI | **Not built.** A cloud chat is told to push one branch only, so a shared branch with many writers needs the owner's permission in every chat. The round gives the same result with one writer per branch. Ticket CB-327 |
| 14. Test every queued item in parallel, each on top of the ones ahead | GitLab, Zuul | Not built: one container runs one heavy process at a time, and two at once gave false reds on the game |
| 15. Split the long gate across several chats | Common in CI systems | Not built: each share is a paid turn in a builder chat, and there is no evidence yet that the long gate is the limit once rounds run on the short one. Ticket CB-328 |
| 16. Run only the tests a change can affect | Meta, Google (very large codebases) | Not built: a wrong selection moves the breakage to the long gate |
| 17. No gate, fix forward | Gas Town's last proposal; answered by Julien Danjou | Rejected: the owner's rule is that a release is green |

## What changes for each chat

- **A builder** does nothing new. Its accepted commit is its place in the round. If the round sends the item back, the board says why, with the failing line.
- **The coordinator** runs `brain stream train --push` when accepted work waits. It never resolves a conflict or fixes a failing check.
- **The lead** runs `brain stream land --push` when the board says a green round waits (one command, with the gate records), or nothing at all when the integration branch is the coordinator's. It still decides: holds, patches, releases.
- With one or two builders there is no coordinator and the lead runs `brain stream train --push` itself.

## What is proven and what is not

Proven by tests on real temporary repositories (17 new tests) and by a hand run with a lead, two builders and a coordinator in four separate clones pushing through one remote: a failing item was sent back with its failing line and the other landed; a second round ran before the first was landed and the lead landed both with one command; the gate records travelled with the round and `brain release` reported the commit ready; a builder then merged the integration branch cleanly.

Not proven: a live project with real chats, a real two-hour gate, and usage pauses. How many rounds a day the game's gate allows, and how often the short gate passes where the long one fails, are unknown until it runs there.
