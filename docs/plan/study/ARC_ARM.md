# The ARC arm: what it is and how faithful it is

`evals/variants/arc` rebuilds ARC v0.2 (https://arc-study-self.vercel.app, read 6 Dec 2026) as a study arm. Its `CLAUDE.md` paraphrases the published rules for a general session: principles, the five modes, build scope, rules, runs (P-006 to P-010), usage limits (P-008), the app path (P-011) and the stop report. Every brain file (skills, agents, hooks, engine, memory) is deleted from the arm's copy, so it gets no help from the brain.

Not reproducible from the public pages, and therefore absent:
- the role-agent charters (manager, frontend, audio, content, engagement, release, hr);
- the project's own CLAUDE.md, CODE_STANDARDS.md, SPEC.md and ROADMAP.md, and its check command;
- the lefthook pre-commit hook and CI (layer 0).

ARC's rule "never push without asking" is kept as published, though it differs from the owner's rule that finished work is merged. The judge's owner-fit grade (G8) will show that cost honestly. The comparison is therefore ARC-as-published in a quick, one-chat setting, not ARC's full multi-agent organisation, which needs project-specific charters.
