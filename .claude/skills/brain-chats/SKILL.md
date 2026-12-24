---
name: brain-chats
description: 'Split long work over auxiliary chats: brief, open, follow, answer, merge.'
hooks:
  PreToolUse:
    - matcher: Workflow|Agent|Task
      hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/named_helpers.py" ] && exec python3 "$b/.claude/hooks/named_helpers.py"; done; exit 0'
          timeout: 10
---

# One main chat, many auxiliary chats

You are the main chat. The others have only the project's repository: its `CLAUDE.md`, the common brief `.brain/chats/README.md` and their own brief. They do not know this conversation, the brain or each other. `BRAIN chats` is the board; every command below prints what comes next, and is complete as written here: neither `--help` nor the brain's source will tell you more.

## Divide

- **A part that one hand makes in an hour** goes to a `maker` in this chat, up to three at once, each in a folder of its own, called as `brain-create` says under "You do not build it here". It costs $5 to $7. Give it, beside his words, the row of this part in the table below and your lines on who looks where; it commits nothing, so when one reports, open its two pictures, commit its folder by name, and start the next. What has no look of its own goes to a `builder` the same way, a small piece you do yourself.
- **A chat of its own** gets a part that needs more than an hour, that he wants to talk to himself, or that has to run while three others already do: as many chats as there are such parts. It starts with 64,000 tokens before it has read a word of its brief, and pays for them again in every round.
- **Finished parts that should look better** need no chats and no new design (`kits/look/README.md`, "An app that stands already"). First one look at the whole, which nobody has who works on a part: the phone's opening of every part in one folder, the computer's in another, `proof.js <folder>` lays each folder on a numbered sheet, and an `eye` gets both sheets, both folders and his words. It names the weakest parts, the pairs that look alike and what contradicts what: in a real archive of twelve parts, in a minute and a half, two pairs of twins and a front page that counted 4 where the part showed 12. Hold each against the code (what is meant so gets the word that explains it) and give it to the `maker` of the part it concerns. The front page and shared files are done first and alone; then one `maker` for each part, the weakest first. When all are in: the project's check once, one release.
- Every file has one owner. What several parts need (shared code, package files, navigation, the design system) you build and push before they open, or keep; they send you the exact lines they need.
- Settle here what decides the structure and the look, before anyone builds on it. A look that many chats will build on is chosen among pictures, never among plans: strangers who read plans picked no better than chance, among finished screens they were right in nine of ten pairs. So make that opening here as `brain-create` says, but three at once: `lot.js "<look>, first" + "<look>, second" + "<look>, third"`, three fresh `builder` agents, each told to follow "One screen" in `kits/look/README.md` with its own lot, in a folder of its own under `/tmp`; `eye` gets all three and puts one first, and you send him all three with that pick; what he then calls good stands, whatever its mark. Meanwhile open the chats that do not depend on it. A part with a look of its own makes its opening in its own chat.
- Before any brief, one table of all parts: its whole, its hand, the COLOUR of its ground (measured in the subject itself, his photographs first), its loud thing. No two rows share one: in a real round two parts came out on the same salmon.
- What every part does alike is decided once, before any of them opens, and stands in one file that every brief names; each part says it in its own type and colours. The way home: first thing at the top left of every page, once more at the foot of a long one. Whatever covers the view is one step for Back, for Escape and for its own word, and leads to the place one came from. Next and previous at the foot of each thing's page, the same by a stroke and by the arrow keys. An address that leads nowhere says so and offers the list. Things are counted one way: his own first, then examples, the same figure on the front page and inside. In a real archive of twelve good parts people got along in each and lost themselves between them: eight places for the one way home.
- Before you settle on a batch ask `BRAIN week`: the share of the week's allowance all his chats have used. A chat that redesigned one app took 1 to 2% of it (eleven chats, 22 December), a small check about a third of that. When it cannot carry the plan, open what he is waiting for first and tell him the figure. From 85% on it says what to do.

## Brief and open

1. `BRAIN chats new "<part>" --paths "<folder>, <folder>" --check "<command>" <<'EOT'` with the brief on standard input (without it you get a form to fill in). It also puts the common brief into the project. That already tells every chat to stay in its own files, push each finished piece, go on without waiting, do what he types there and report it, look at pictures in light and dark, finish on the newest state and write a report: write none of that again, only what is special to this part. `--simple` for a small, fully specified part; `--effort` and `--model` only when he named one. Write it for a good colleague who has never seen the project, with these five headings (`## Goal` …):
   - **Goal**: what he will be able to do, and why he wants it, with his own words where he said them.
   - **Read first**: the few files that matter, by path. A chat that reads everything has no room left to work. It has none of your skills: what one of them says that matters for this part (`brain-data`, `brain-career`), write into the brief.
   - **Decided**: each decision with its reason, so nobody reopens it. For anything visible: `node <brain>/kits/look/lot.js "<part>" + "<part>" …` (run in the project) draws conditions for all parts at once, none twice while they last (six hands, thirteen wholes), so that no two of them look alike. Copy each part's lines into its brief, with what all parts share and which pictures you want to see first. How it is made stands in the common brief: write no order of work of your own beside it (a round's own rules once said another one, and nobody showed his opening to a stranger). Do not design the part for them.
   - **Yours to decide**: everything else. Say it, or they ask.
   - **Done when**: things a command or a picture can show.
   A part is opened when its list is complete: what you or an inspector find out later costs a chat that has begun a second start. Where a part draws his things one by one, their list goes to him in one line before many hands draw them ("these ten; is one missing or not yours?"), and what is certain is begun meanwhile: one chat started three times because the list was wrong.
2. More than three at once: open one alone and look after ten minutes. A mistake in what all of them share shows there once instead of ten times.
   `BRAIN chats open`: refuses unfinished briefs and shared files, pushes, and prints one line of exact fields per chat. Call `create_session` with each line as printed, all in one step. He wants them in ultracode ("ultra code"): `BRAIN chats open --ultracode`; a new chat does not inherit it from you. Tell him the price in one sentence when you do: in one night the building chats of one project cost $97 to $365 each with it, those of another $17 to $39 without. He wants it off again: take the line out of `.claude/settings.json`, push, and `answer` each chat that still works: from now on without workflows.
3. `BRAIN chats opened <name>=<session id> …`

## While they work

- Do your own part. When nothing is left, run `BRAIN chats wait` as a background command with `timeout` 3600000 (without it the machine stops it after 30 minutes): it costs nothing, and ends as soon as a chat has news. Add one `send_later` of 50 minutes in case this container stops. No other polling and no `sleep`: when only background work is left, end the turn. A command he types with a slash runs only then.
- Long pages and other chats' records are read by a `reader`, big folders of pictures by an `eye`; each brings back ten lines: your own room is for deciding. Much of it at once: several, each with its share, all started in one step or by a workflow (`agentType: 'reader'`).
- Plates, photographs and map data that several parts need are fetched once, by you or one helper, into a folder all of them read: the libraries turn away machines that ask at the same time.
- What a chat has cost so far stands in `get_session` (`external_metadata.usage.cost_usd`): read it with its news. A part of an app costs $5 to $15; one that passes $15 gets one `answer`: finish what stands, repair once, stop.
- News, then `BRAIN chats`:
  - **question**: `BRAIN chats answer <name> --text "…"`. The answer goes into the brief, where a working chat looks after each push. It prints the one message to send when the chat has already stopped; a message to a working chat only waits. If the answer is just yes, merge what is there with `BRAIN chats merge <name> --force`.
  - **pictures**: `BRAIN chats pictures <name>`, open every one at full size, compare it with the brief and with the other parts, answer.
  - **silent** or **blocked**: `list_sessions` with `children: true` shows `needs_action`. A question waiting for a tap can only be answered on his phone: tell him which chat and which button, and take that part over if it is urgent. One he stopped himself stays stopped: no answer, no takeover, `BRAIN chats close <name> --why "he stopped it"`. A chat that died: `BRAIN chats open <name>` again, and the new one goes on from what it pushed.
  - **he wrote in a chat**: the board and `wait` bring his words. They count as if he had typed them here.
- What he says here that changes a part goes into that brief the same way, at once.
- He says stop: before finishing anything, stop your own background work and call `interrupt_session` for each chat he means. Then one line: what stopped, what is saved and where. Start nothing again until he says so.
- Before each report to him read the board, and name the chats that are blocked.

## Merge

`BRAIN chats merge` takes every finished chat, one after another: its own files only, its check on the merged code, undone when that is red, his words and its decisions and lessons collected. When the checks take minutes, run it in the background with `timeout` 7200000, and until it ends change nothing in this folder: `chats new` is fine, `answer`, `open` and `close` refuse, so tell him at once that you have his words and send them on afterwards. Then:

1. Do what stands under "For the main chat", and run `BRAIN check <id> -- <its check>` for every feature the part finished that the merge did not name.
2. Look at the result yourself, as he will, beside the other parts: do two of them look or behave alike by accident? Repair small things here; send larger ones back with `answer`. When the last part is in, an `eye` gets the look at the whole ("Divide", first point).
3. **It goes online the same hour.** A part that is right and better than what stands there goes out now, its check in the project's suite (`brain-project`, "Checks run once"): `BRAIN release --run-gates --push`, one picture of it to him, `BRAIN checkpoint`. What he told goes first, by itself if the look takes longer: which things are his, a name, a correction. No part waits for the others, for the end of the round or for a better mark: in a real archive ten better parts and six facts of his lay on branches a whole evening to be polished, and he found none of them on his phone.
4. Five releases of that evening stopped one after the other, each at one small fault. What goes out together first meets in a side copy (`git worktree add <scratchpad>/next -b next`, installed there) and passes the quick checks; there you also go on while a long check runs here, and `git merge --ff-only next` brings it in.

## End

`BRAIN chats audit` fails while any branch holds work nobody has explained. Merge it, or `BRAIN chats close <branch> --why "…"`. A project is not finished while it fails. Before you open new chats, deal only with the lines that say `no brief`; chats that are still working never hold up new ones.
