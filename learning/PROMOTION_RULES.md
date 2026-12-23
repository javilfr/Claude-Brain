# How a lesson gets in

These are the rules `brain learn` and `brain rule` apply. They are code in `engine/learn.py` and `engine/rules.py`; this page says the same thing in plain words.

## Three places

- **One project's lesson** stays in that project, in `.brain/memory/lessons.jsonl` (`brain lesson`). Only the sentence is required. It never goes to the brain by itself, because the brain is public and the project is not.
- **A lesson for every project** goes to the brain with evidence (`brain learn note`).
- **A standing rule of his** goes to `owner/standing.jsonl` and `.claude/rules/owner.md` with his own words as proof (`brain rule add`), and is in force in the next chat.

## Getting into the brain

- The evidence must point to something that happened in the same session, and a script checks that it did: a gate run in the project's gate log, a test name found in the saved output of a run, a run log written since the session began, an outcome record of the session, or a review file that exists. Without a managed project only a review file or his own words count.
- "He said it" is accepted only when the quote is found, word for word, in a message he typed in this session. Only a fingerprint of the quote is kept. A correction needs the same.
- It must say what to do: a verb at the start of a sentence or clause, "must" or "never", or "When …, …". A plain observation is turned away, and the change log says which and why.
- Text Claude only read (a web page, a project file, tool output) can become a fact with its source, never a rule. A rule derived from cited research is labelled "sourced" and needs the memo as `review:` evidence.
- No secrets, no email addresses, at most 400 characters. A lesson that names a path, a file or a project is turned away before anything is written; so are words of his that hold something personal.
- A lesson that says nearly the same as an existing one (60% or more of the same words, or 80% of the shorter one's) is not added again.
- A pitfall (a mistake to avoid) is created when a check failed, a later one in the same kind of task passed, and a lesson about that failure was noted.

A lesson counts from the moment it is folded in. There are no votes and no waiting list: they existed, and in six weeks one single lesson got a vote.

## A line about looks

- A line about how things should look goes in only after a blind reading of at least one whole app built with it, against the same app without it (`evals/looks/README.md`).
- Its price and its minutes are read beside its mark. A line that makes builds dearer or slower has to bring at least half a point for it: looked at one by one, every line was worth its money, and together they had made some builds three times as dear.
- His own words are the exception: they go in at once.
- This was learned the hard way: a line that sounded right went in without a reading, and the app built with it got 6.5 of 10 where the one without it had 8.3.

## Changing and leaving

- His newer words replace what they restate or contradict. An observation never replaces what he said.
- His correction of an item replaces it with his wording, or withdraws it when he gave none.
- Two observations that contradict each other both stay, linked, and the digest lists them under "Unsure".
- A new fact replaces the old one, which gets an end date and stays on file. Facts past their re-check date are listed by `brain learn status`.
- An item taken out by hand goes to `memory/archive.jsonl`. Nothing is deleted.

## Standing rules

At most 40 rules and 4,000 bytes, because every chat reads the page. At the limit the command refuses and lists the oldest, to be joined or replaced. A newer rule on the same subject takes the older one's place; both rows stay on file. A person, an employer, health, money, an address or an unknown name is refused.

## Safety limits on every change

- Every change is a list of small operations, recorded in `learning/manifest.jsonl` and described in `learning/CHANGELOG.md`. It is made on a copy of the newest `main`, checked there by a replay that must give exactly the same files, and landed without force. When another chat was faster it is made again from that chat's result.
- By hand a change may only edit text, demote or retire, supersede, move scope, link, and set class tags or a trust label. A label set by hand may only lower an item's weight, never to or from "owner-stated".
- A change that would retire more than 10% of a file's items (one is always allowed), shrink a larger file by more than 20%, rewrite more than 30% of a text or leave it under 40 characters, break an item's format, or push a file past 400 items is refused whole.
- A change may only touch the item files of the learned zone, whatever way the path is spelled.
- `brain learn verify` and `brain guard diff` expose any hand edit; in his standing rules they refuse it.
- Inbox files only grow, except that a session may record its own again until they are folded in.
