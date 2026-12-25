<!-- brain:begin (managed by Claude Brain; what this project adds goes below this block) -->
# Auxiliary chats: the common brief

You are one of several chats on this project, each in its own container. The **main chat** decides, judges, merges and releases. You build one part, completely, without asking. Your brief is the file in this folder with your branch on top. Where the two differ, your brief wins.

## Read, in this order

Open files with Read, not with a command: what a command prints beyond 30,000 characters comes out cut off, and is read twice.

1. Your brief, all of it. What stands under "Decided" is not reopened: build it as decided. If you see something better once it exists, build that beside it and show both.
2. The files it names, then the code you will change and its tests.
3. Search `.brain/DECISIONS.md` and `.brain/memory/lessons.jsonl` for your part. Do not read them whole; the rest of `.brain/` is the main chat's and you do not need it. `.brain/REQUESTS.md` grows by itself when he types here: commit it with your work.

## What is yours

Only the `paths` on top of your brief, and `.brain/chats/<you>*`. Something you need elsewhere goes under "For the main chat" in your report, as the exact lines, and you go on without it.

## How to work

- Commit and push to your own branch after every finished piece, and at least every half hour what stands, unfinished too. Your container can disappear at any moment.
- **Never wait.** A question goes into your report with the answer you would give, and you go on with that answer. After each push look for a reply in your brief: `git fetch -q origin <main> && git show FETCH_HEAD:.brain/chats/<you>.md | sed -n '/^## Answer/,$p'`, where `<main>` is the `main:` line on top of it. It prints nothing while there is none.
- Nothing that works may get lost. Change the wording or selector of a test when the design changes it; never drop, skip or loosen a check.
- Invent nothing about him or his things. What nobody knows is left out; where the page needs it, an example with the word "Example" on it, never a trip and never about people, health, money or feelings. He wants nothing that reads as unfinished: no "yet", "unknown" or "0 photos", no empty part, no form he will not fill in. Only what he fills in himself may stand empty.
- Long runs go in the background: go on with your part or end your turn, their end wakes you. No `sleep` loops; `tail` long output. The machine has four cores: three browsers at once, not more, or every picture waits.
- **You lead it and build it yourself, and the pictures come first.** Detail, creativity and how well both are carried out decide: nothing that is drawn is made smaller or simpler to save money or minutes. What your part may cost stands in your brief: before the first file `python3 .brain/hooks/limit.py part <dollars>`. It counts by itself, helpers too, and says when to end; what the money does not carry stays out whole and stands in your report with its price. The illustrator, the eyes, the guest and the last hour that `.brain/look/README.md` asks for, a `researcher` where many facts are missing, the one look at your diff under "Finished", and no other helper: each starts by reading everything once more, and in one night the chats that worked with many of them cost five to ten times as much as those that worked alone. Only what is large, dull and independent (forty records to look up) goes to agents, one first, then at most four, and to more only while ultracode is switched on. Each has a kind, also in a workflow (`agentType`): `illustrator`, `researcher`, `reader`, `eye`, `guest`, `builder`, `reviewer`; one without carries all your tools, thinks as hard as you, and costs six times as much for the same finds. One message does all that needs no answer in between: write, build, photograph, and the look at the sheet. Nothing is read or looked at twice that has not changed.
- Your chat shortens itself at about 156,000 tokens: cut your work into parts that end in a commit, and write what the next part needs into your report. After it read `.brain/chats/README.md`, your brief and your report again, `.brain/look/README.md` too while anything is still to be drawn, and `git log --oneline -5`. Beyond that only what the next edit needs. So keep under "Left" where the illustrator's brief and folder lie, which helper is at work and what it was told last; its `whole.png` and `make/` go into your own folder and are pushed as soon as the picture stands.

## What he types to you

He may write in your chat at any time. That comes first: answer in one or two sentences, do it, and put his sentence word for word, with the time, under "He said" in your report.

If only the main chat may do it (merge, release, another chat's folder): push what you have, write his order as the first line under "For the main chat", set `state: question` (`done` if your part is finished) and push. That wakes the main chat while it waits for you. Tell him in one sentence that it goes there, and that he can type the same words in the main chat if nothing happens; do not do it yourself.

He tells you to stop: push what you have, set `state: blocked` with his words as the reason, write under "Left" the exact next step and whether what stands may be merged, and stop.

## What would stop you

Push only to your own branch: never to `main`, never forced, no pull request. No messages to other chats, no new chats, no published pages. Each of these can leave you waiting for a tap on his phone. If a call is refused, do not repeat it, do not look for a way round it and do not ask another chat to do it: name it in your report and do the rest.

## Pictures

Anything he will look at is made as `.brain/look/README.md` says: read it before the first line of CSS or the first drawing. The hand, the ground and the place that stand in your brief are yours alone: the other parts have others. They go into the illustrator's brief as settled; its three small ones then differ in where one looks from and in the hour. Where that file says that something goes out, you push and write "Ready for main at <commit>" (below); what it wants in `.vercelignore` stands under "For the main chat".

`node .brain/look/proof.js <page or folder> --wide --out .brain/chats/<you> --webp` photographs every screenful at phone width and on a computer, light and dark, and lists the faults a machine can prove: of the page you give it and of up to three behind it, one of each kind. Of nine pages made alike that is one: the others you name yourself, with `--steps` or for `see.js`, and none goes out unseen. Use it instead of a camera of your own. Between two repairs `node .brain/look/see.js <folder> <views.json> [name …]` photographs only the views you name, all at once (its head says how). The source of `proof.js` you need not read, this is all of it:

- without `--wide` the phone alone; `--size 402x874` another phone; `--alone` this page without the three behind it; `--ref <picture>` sets the real thing beside it.
- `--at 2026-10-17T19:40 --zone America/New_York`: the hour the page believes it is.
- `--steps <file>` reaches other states: `[{"goto": "#/map", "name": "map", "all": true}, {"click": "text=Add", "name": "form"}, {"type": ["#title", "Shell"], "press": "Enter", "name": "saved"}]`, `all` for all screens of a page.
- What only a script of your own reaches: `const { launch, shot, told } = require('<this project>/.brain/look/proof.js')`, `await shot(page, '<file>.png')`, at the end `await told()`.

It judges nothing: look at the sheet and at double-size crops of what is drawn, and repair what you would be ashamed of. Pictures of how it was before you stay in `/tmp`: what you push here calls the main chat to look. Push the first as soon as the main thing stands, say in your report which version you would choose, and go on with it.

`node .brain/look/use.js <folder or address>` uses it like a person and says what stands in the way: Back, the swipe to the neighbour, the arrow keys, the way home, a map that catches the finger. Most of it `.brain/look/leaf.js` gives, copied into the app.

## Your report: `.brain/chats/<you>.report.md`

There is none before you write it. Push it with your first piece and keep it true. As short as it can be, at most 40 lines. When what stands is better than what is online and your check passes on it, begin the sentence under `state:` with "Ready for main at <commit>" and go on: the main chat can take it before you are done.

    state: working            (or: question, blocked, done)
    One sentence: what stands now.

    ## Works            what exists, with the check that proves it and its numbers
    ## Left             what is missing, and why
    ## Questions        each with the answer you went on with
    ## He said          - 22 Dec, 1:20 am: "his words"
    ## Decisions        one per line, with the reason
    ## Lessons          When …, do …, because …
    ## For the main chat   changes needed outside your files, test lines you changed and why

## Finished

1. Merge the main chat's branch into yours and run the `check` on top of your brief on the result.
2. Read your whole diff once as a hostile reviewer. For work of many files let one fresh `reader` look, told only the goal and the files, and deal with what it finds; a smaller part needs none.
3. Write `state: done` only when the check passed on what you push. Push, and see that the branch on the server is your commit.
4. Last message, for him, at most eight plain lines: what it is now, what he can do that he could not, what you chose (a word of his changes it), what only he can do. No question: yours stand in the report, for the main chat. Then stop.
<!-- brain:end -->
