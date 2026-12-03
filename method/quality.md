# Quality

Checks that run beat a model rereading its own work, reviewers need fresh context, and "double-check everything" lines make current models slower, not better. So quality lives in artefacts and scripts. This file holds the reasons; the procedures are in brain-plan, brain-verify and `method/dod/`.

## Requirements ledger

At size 2 and above, every sentence the owner wrote becomes at least one line in `.brain/requirements.jsonl` (through `BRAIN req add`; `.brain/REQUIREMENTS.md` is generated from it): his exact words, a "passes when" written before work starts, and at the end a pointer to evidence (a gate log, a screenshot, a `path:line`, a source). Checking against his exact words, not the plan, catches plans that missed something. `BRAIN req check` fails while any line lacks evidence; nothing else calls it, so run it before reporting done and before a handover. An empty ledger passes, which is why every sentence must be entered.

The claim-audit rule in `CLAUDE.md` nearly eliminated invented status reports in Anthropic's tests.

## Review

Review depth follows risk, not size: a one-line data migration at size 1 is high risk. One reviewer, not a panel. Criteria are yes/no "passes when" lines, not scores. The reviewer reports everything with evidence and an estimated severity and the lead filters afterwards, since a model told to report only serious issues holds back real ones. A reviewer always finds something, so stop when only style remains. The risk table is in brain-verify.

## What counts as evidence

- **A check must be able to fail.** Before trusting a new check, see it fail on the fault it is for. A check that has never gone red has proved nothing.
- **On the platform that matters.** A result from another graphics stack, operating system or device class is not evidence for behaviour that depends on it: a fix passed every test in the cloud and would still have drawn a white screen on the owner's machine, because the two graphics stacks have different limits. Say which platform a result comes from, and get platform-specific claims measured there.
- **On a clean copy.** A check run in a checkout that holds other work passes or fails by accident. `brain gate --worktree` runs on an exact commit.
- **Seen, not assumed.** Open every picture a helper or a build produced before calling it right; a count of files is not a look.
- **Fixed means the owner would see it fixed.** When a requirement he raised comes back, the earlier "done" was wrong: `BRAIN req reopen <id> --quote "<his words>"` counts the return; find why the check missed the fault and repair the check first. `BRAIN req stale` lists lines that came back and open lines nobody has closed.

## Creativity

Where taste decides, real alternatives and a separate choice beat asking for "creative" output. The method is in brain-create.

## What scripts catch, and what they do not

Of 21 catalogued ways work is wrongly reported finished, the scripts catch a few: `release` treats a gate with no recorded exit code, or one recorded on an earlier commit, as not passed; `gate` flags added skip markers and TODO or not-implemented stubs in the diff; `req check` flags ledger lines without evidence. Nothing checks deleted tests, broken links, word counts or screenshot freshness yet, so those rest on the definitions of done and the reviewer.
