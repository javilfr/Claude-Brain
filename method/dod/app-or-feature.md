# Definition of done: App or feature

For the reviewer, beside the requirements, and for an audit. Includes everything in `code-change.md`.

- [ ] Does it build and run from a clean clone with the one documented command?
- [ ] Does an end-to-end check cover the main journey plus the error and offline states, and the empty one where he fills the app in himself?
- [ ] Where data is stored or transformed, is there a round-trip or run-twice test, and is what the app keeps (scores, progress, entries) still there after a reload?
- [ ] Are the project's budgets met (bundle size, load time), measured on a quiet machine?
- [ ] If data is migrated, was a backup taken and a restore tested first?
- [ ] Has it a web address he can open, or do the clicks of `<brain>/method/clicksteps/hosting-account.md` stand in `NEEDS_YOU.md`?
