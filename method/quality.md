# Quality

The reasons behind the checks in the skills. Definitions of done per kind of work are in `method/dod/`.

- **A claim needs something that ran.** "Done", "works" and "fixed" rest on a command, a picture or a source seen in this chat. `BRAIN check` records it; `release` treats a gate without a recorded exit code, or one recorded on an earlier commit, as not passed.
- **Tests share the blind spots of their author.** In his projects releases were green when he, or a fresh reader, found wrong results and screens nobody had looked at: one independent review of 549 green tests found 86 faults, three of them critical. So large work, costly answers and everything he judges by eye get one reviewer with fresh eyes. A review after every small step costs much and finds little.
- **A reviewer** gets the requirements and the finished thing, not the author's reasoning; reports everything with place, proof and how bad it is; repairs nothing. The lead makes each finding happen before repairing it, and stops when only style is left.
- **Depth follows risk, not size.** One line that changes stored data deserves more care than a new page.
- **A fault he reports is one of a class.** Look for its brothers, count them by script, bring the count to zero, keep the check (`brain-audit`).
- **His exact words are the measure**, not the plan made from them: `.brain/REQUESTS.md` and `features.json`. With a ledger (`BRAIN req`), `BRAIN req check` fails while a line has no evidence.
- **Taste** needs real alternatives and a separate choice, not the word "creative": `brain-create`.
- **What no script checks yet**: deleted tests, screenshots older than the last change, broken links, invented facts. Those rest on the definitions of done and the reviewer.
