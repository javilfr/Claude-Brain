# Definition of done: revert ("go back to the version from yesterday", "deshaz")

1. **Find the commit.** `git log --since="2 days ago" --format='%h %ci %s' main`; pick the last commit before the bad change (for "yesterday": the last commit dated yesterday). Show him the list as a short numbered menu if more than one fits.
2. **Revert, never reset.** `git revert --no-edit <first-bad>^..HEAD` (or `git revert <sha>` for one change). History stays; nothing is force-pushed.
3. **Push** through `BRAIN release --run-gates --push` so the gate runs.
4. **Verify.** Tests pass; for an app, the deployed URL shows the old version; tell him what to look at.
5. Record in `.brain/DECISIONS.md` which commits were reverted and why.

How brain handles the phrase: the router maps "go back / revert / deshaz / versión de ayer" to this file; the item is size 1 unless the revert spans a data migration, which waits for his yes in `NEEDS_YOU.md`.
