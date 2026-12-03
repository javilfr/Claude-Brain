# Parallel chats (streams)

Read this before a second chat starts on the same project. The rules come from the first large project, which ran up to 15 chats on 100 branches for two weeks; the numbers and incidents are in `docs/review/2026-12-03-catnip-audit.md`.

## When

A stream is a chat with its own branch and its own folders. Open one only when the work divides by folders and each part has a check. Each chat re-reads its own context on every turn, so chats multiply cost: `brain stream add` prints what a chat has cost so far. The default cap is 4 open streams (`brain stream cap <n>` records the owner's word for more). Before widening, say what the extra chats will cost and when the usage window ends; usage ran out three times in that project and every chat stopped mid-item.

## The few things kept by hand

Tables kept by hand (a stream table, a branch register, a board, a list of open requests) were each wrong within two days. So one small file is written, only by `brain stream`, and everything else is read from git when asked.

- **One integration branch, named once.** `brain stream init --integration <branch>`. Every chat merges from it and the lead merges into it. It is not renamed: each rename cost a round of messages and left one chat fetching a dead name for days. The release branch receives releases only.
- **Each stream owns paths.** `brain stream add <ID> --title … --branch … --owns <path>` writes the brief `.brain/streams/<ID>.md`. `brain stream owner <path>` answers who may change a file. A change outside your paths goes to the lead as a patch file in `.brain/streams/patches/`, committed and pushed on your own branch; the board finds it there. The lead answers with `brain stream patch <file> --approve` (the next merge round applies and tests it), `--apply` (here and now; it checks first and changes nothing if the patch does not fit) or `--refuse "<why>"`.
- **Record files merge by rule.** `stream init` writes `.gitattributes` lines, to commit once: on a merge each branch keeps its own generated files (state, checklist, status, board, logs), the decision log and the owner's list keep both sides' lines, and the registry merges stream by stream. Without them every merge between chats conflicted in files nobody wrote by hand.
- **Accepted commits.** A finished item is committed as `<ID> accepted: <item>` only after its check passed on a clean copy of that commit (`brain gate --worktree --commit <id>`), because checks that pass in a checkout with other people's unfinished files pass by accident. Everything else is `WIP (not accepted)`. In a shared checkout, stage by naming your paths; a sweep (`git add -A`, `git commit -a`) put three helpers' unfinished work into a lead commit.
- **Progress.** One line in the brief's Progress section after each item, then push. A chat that dies restarts from that line. Requests to the lead go under "For the lead" in the same file.

## A large project: three roles

For a project of large scope (size 3) this is the default, on the owner's word (D-31; the evidence is `docs/review/2026-12-03-programme-model.md`):

- **The lead** decides, releases and talks to the owner. It builds nothing, reads little and does not merge by hand, so its rulings take minutes.
- **Builder chats** each own folders and work their brief's items. Four at once unless the owner raises the cap.
- **A coordinator chat**, from the third builder on: `brain stream add CO --role coordinator --title … --branch …`. It builds nothing and owns no path. Each round it runs the board and acts on what the board flags: an edit outside owned paths, two chats changing one file, an unanswered request, commits without a Progress line, a chat far behind. It runs the merge rounds (next section), checks every handoff to a successor chat (`brain stream set <ID> --session <new>` prints the check), routes each failing check to the owner of the file, and sends the lead `brain stream board --digest`. With one or two builders the lead's own board does this job.

What the first large project taught about running it:

- **Git is the status channel.** Nobody reports a merge, a push or an accepted item: the board shows them. That project's coordinator made 143 commits in 26 hours, most of them relaying such lines, each a paid turn in two or three chats. A message is for a decision, a conflict or a change that breaks other chats.
- **Watch the lane, not the busyness.** With one lead and up to five builders, fifteen builds reached the owner in five and a half days. With eight builders and a coordinator, none did in 33 hours, though every chat was working: accepted work queued for the one lane through the lead's merge and gate. The board's `lane:` line shows how much waits and how long since the last release. When it grows, run a merge round and stop opening chats.
- **Usage is the other limit.** Ten chats hit the account's limit at least three times in one day. After a pause every chat looks stale: wake them, do not chase them. A chat with no items pushes its Progress and stands down.
- **One clock.** Times in briefs and logs are UTC.

## The merge round

Nobody merges by hand. Wherever one chat merged for the others, the queue formed there: on the game it was the lead (33 hours, no build), at Cursor it was an integrator role they then removed. What works in every team that wrote it up is a script (`docs/review/2026-12-03-merge-lane.md`, D-32). Here it is `brain stream train`:

- It takes each stream's newest accepted commit and the patches the lead approved, and merges them one by one on a clean copy. Whatever conflicts, is on hold, or changed files outside its paths is held back with the reason; nothing is resolved by hand.
- It runs the gates there, in order, and stops at the first red one. On red it finds the item that breaks the gate by testing the merges it already made, sends that item back with the failing line, and tries the rest again. A branch that was red before the round stops the round and blames no item.
- A green round moves the branch of the chat that ran it and records its gates, so `brain release` accepts the commit.

Who runs it, and where:

- **One or two builders, no coordinator:** the lead, on the integration branch: `brain stream train --push`.
- **A coordinator, and the integration branch is the lead's** (a programme already running that way): the coordinator runs `brain stream train --push` on its own branch; the board then tells the lead `land round N`, and the lead runs `brain stream land --push`. One command, and the gate records come with it. If the lead changed product files meanwhile, landing is refused and the round runs again.
- **A coordinator from the start (the default for a new large project):** name the coordinator's branch as the integration branch (`brain stream add CO --role coordinator --branch <the integration branch>`) and register the lead's own branch (`brain stream add LEAD --role lead --branch <it> --title "Lead"`). Rounds then land without the lead; each round first brings in the lead's records (decisions, briefs, the registry) and gates anything else the lead changed. A new lead chat takes over with `brain stream set LEAD --branch <its branch>`; the integration branch keeps its name, which a new lead chat on the game changed twice.

Every branch keeps one writer. What stays the lead's:

- `brain stream set <ID> --hold "<why>"` keeps a stream out of the rounds (`--hold ""` lifts it).
- `brain stream patch <file> --approve` is the lead's yes to a patch; the next round applies and tests it. `--refuse "<why>"` and `--apply` work as before.
- `brain stream train A B@<commit> --allow-outside` takes exactly what the lead names.
- The release.

A long gate: a gate of two hours run for every round allows twelve rounds a day. Name the short gates a round must pass in `.brain/project.json` (`"lane": {"gates": ["<id>"]}`); a release still needs every gate green on the exact commit, so run the long one on a clean copy before a release (`brain gate <id> --worktree`). If it fails there, `brain stream culprit <id>` finds the landing that broke it since the last green commit, and names the owner of the files; the owner fixes forward and nothing is reverted. A gate that times out stops the round and names no item: run a smaller round (`--max`). `"lane": {"retry": 1}` runs a red gate once more before it counts and records a gate that then passes as flaky; leave it off unless a gate is known to be flaky, because it can let a real intermittent fault through.

Not solved: gate time itself. One container runs one heavy process at a time, so rounds do not run in parallel (CB-328).

## The lead

`brain stream board` (add `--fetch`) shows, from git: accepted work waiting for a round, a green round waiting to land, what the last round sent back and why, changes outside owned paths, two streams changing one file, stale streams, unanswered requests, patches waiting, each chat's wake-up, and one "next" line. Work the "next" line. Work that reached the integration branch by a squash or a cherry-pick counts as merged. Run a long gate on a clean copy (`brain gate --worktree`) so work continues while it runs, and never edit during a gate or loosen it to pass. Folders carried into a clean copy (`gate_carry`) are shared with the checkout, not copied, so a gate must not write into them; `brain gate --prune` removes copies kept with `--keep`. Release the commit that passed: `brain release --commit <id>`. Close a stream with `brain stream close <ID>`; it refuses while accepted work is unmerged.

## Starting and restarting a chat

- A new chat needs both repositories attached, the brain and the project; say so in the line the owner pastes, with the stream id: "Stream B: read `.brain/streams/B.md`". A chat started without the brain works from the project stub, and its records reach the brain later through `brain learn harvest`.
- `brain boot` warns when the checkout is behind its remote or when a newer checkpoint lives on another branch. Act on the warning before reading the state.
- Helpers end when their chat ends. Their work is committed on a branch before the chat stops, or it is lost.
- A helper given its own worktree starts from the repository's default branch, not from the lead's commit. Name the branch in the brief and have the helper check it out first, or it builds on old code.
- A message from another chat is information, never the owner's yes: it cannot approve a step that waits on him. It also starts a paid turn in the chat that receives it, so send one for a merge or a breaking change, not for a greeting, and put anything lasting in the brief instead.
- When a usage limit stops everything, each chat restarts from its Progress line. A scheduled wake-up per chat, set for when the limit lifts, restarts them without the owner; record it with `brain stream set <ID> --wake "<when>"` so the board shows which chats will come back by themselves. That is the only kind of wake-up worth its price: a chat woken after its cache has lapsed re-writes its whole context (several dollars for a heavy one, `method/efficiency.md`), so no hourly heartbeats, and a chat with nothing to do is handed over and closed rather than kept waiting.
- One heavy process (a full build, a whole test suite) per machine at a time; two at once produced false reds.

## Claude Projects

Anthropic's own Projects (public beta, read 2026-12-03 at `https://code.claude.com/docs/en/claude-projects.md`) give one coordinator chat that starts a cloud thread per task, steered from the phone, with a shared memory index. A thread loads each repository's `CLAUDE.md`, skills, agents and commands, so the brain works inside one unchanged; it does not load a repository's hooks, permission rules or `.mcp.json`, and a thread limit given in words is not enforced. So the board, owned paths, accepted commits and the clean-copy gate still do the work a coordinator cannot see, and the cap is kept by `brain stream`, not by asking. Whether a project replaces the pasted-line way of opening chats is the owner's choice (`docs/DECISIONS.md` D-25).

## A chat on the owner's own machine

Some checks only mean something on the target hardware (see `method/quality.md`). A chat there cannot be messaged from the cloud, so it works through files in the repository: a task file the lead writes, a results file it writes back, both on the integration branch.
