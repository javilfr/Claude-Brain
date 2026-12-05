# 500 kinds of use: plan (5 Dec, 05:40 UTC)

Owner's request: "Find 500 most likely uses kinds and ensure brain is prepared for all to provide higher quality work than plain Claude at a good cost."

Sized as a programme (size 3): a list, a measured coverage check, gap filling, and proof by trial.

1. **Evidence** (helper, researcher): what people actually use Claude and Claude Code for, with shares, from Anthropic's published usage reports and other measured sources → `docs/research/uses/01-usage-evidence.md`.
2. **The list** (helper, builder): `evals/uses/kinds.jsonl`, 500 kinds, each with an example request in his style, an estimated share, the mode, size, deliverable, definition of done, the checks that prove it done, what the brain adds over plain Claude Code, risk, cost target, tools needed, and whether the brain is ready today (yes / partial / no, with the gap).
3. **Coverage check** (same helper): `evals/uses/check.py`: schema, every referenced definition of done, skill and playbook exists, the request classifier (`engine/route.py`) gives the expected size and family for every example, and a share-weighted readiness score; `tests/test_uses.py`.
4. **Reweight** (lead): shares adjusted to the evidence memo; the owner's own history (53 of 55 sessions from a phone; apps, games, sites, statistics, research, career, bilingual documents) weighs most.
5. **Fill the gaps** (build phase, from 8 a.m.): missing definitions of done and procedures, router fixes for misclassified examples, each with a test. Learned-zone files (`playbooks/`, `memory/`) change only through `brain learn`.
6. **Prove it** (trials): stratified sample of the most likely kinds with hidden graders, plain vs the candidate brain; new tasks for high-share kinds no current task covers.

Acceptance: `python3 evals/uses/check.py` prints share-weighted readiness ≥ 95% and router agreement ≥ 90%; the trial sample shows the brain ≥ plain on every sampled kind at ≤ 1.3× cost (quick kinds ≤ plain + half a cent).
