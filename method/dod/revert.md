# Definition of done: go back ("go back to the version from yesterday", "deshaz")

1. **Which version.** Without a day he means what `main` held before the version he sees: `BRAIN release --back` takes it, and goes further back when he says it again. When no record says what that was (releases of the brain before December 2026 did not note it, and a scheduled job leaves none), the command changes nothing and prints the versions with their days. For a day or a thing he names ("before the new menu"), find its commit there or with `git log --since="3 days ago" --format='%h %ci %s' origin/main`, and pass it: `BRAIN release --back <commit>`. When two fit, take the later one and say which.
2. **What it does.** It takes in what others released, then puts the project's files back in one new commit on this branch. His words and rules, the decisions, the settings of the chats and the records stay; the features pass or fail as they did in that version; nothing is erased: what was there before keeps its commit, which the command prints. (`git revert` of a range stops at the merges this way of working makes.)
3. **A part only** ("the menu as before, the rest stays"): `git restore --source=<commit> --staged --worktree -- <its files>`, then its check and a commit.
4. **Look at it**, then `BRAIN release --run-gates --push`. For an app, the live address shows the old version before you say so.
5. One line in `.brain/DECISIONS.md`: what was taken back and why, so that nobody builds it again.

Data the newer version has changed (a database, saved entries of users) does not go back with the files: that waits for his yes in `NEEDS_YOU.md`.
