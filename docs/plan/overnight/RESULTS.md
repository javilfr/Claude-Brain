# Results, as they come in

Each line rests on a tool result from this session; the source is named. Updated through the night.

## 1. Unit audit of the engine

**Coverage** (`coverage run` over the full suite, 497 tests): 85% of 9,741 statements. Ranked by risk to the owner, the core path is the *least* covered part, and the add-ons the most:

| Module | Coverage | On the core path? |
|---|---|---|
| doctor | 22% | yes (self-check) |
| contract (init, adopt, validate, migrate) | 71% | yes |
| gate (gate, release) | 80% | yes |
| req (requirements ledger) | 81% | yes |
| state (checkpoint, resume, status, handover) | 82% | yes |
| detect (boot) | 84% | yes |
| recall | 94% | yes |
| mlearn (model-choice learner) | 98% | no, an add-on that has never chosen anything |

**Mutation testing** (`evals/mutate.py`, small bugs planted one at a time, the module's tests run against each). This measures whether the tests would catch a real bug, which coverage cannot.

| Module | Bugs caught | Note |
|---|---|---|
| req | 8 of 18 so far | weak: off-by-one constants and a `return None` in the ledger survive |
| others | running | |

**Lifecycle audit** (`evals/lifecycle_audit.py`: a whole project life driven through the commands on throwaway copies, plus fault injection). 32 of 35 steps behaved as expected; two of the three misses were mistakes in the audit script (it marked requirements done without the required "passes when"). Every command answered in 0.23–0.46 s and printed 24–894 bytes, so the scripts themselves cost almost nothing.

Findings:
- **Continuity gap (real).** In a project that releases from `main` with `main-on-green`, `brain checkpoint --push` commits the bookkeeping but does not push while unreleased work is on `main` (`engine/state.py`, `release_branch_block`). The work itself sits only in the container until a green release. If the chat ends first, it is lost, which defeats the brain's main proven value. Fix: push unreleased work to a side branch (for example `brain/wip`) at every checkpoint, and release to `main` only on green.
- **Faults handled well.** A deleted `STATE.md`, corrupt `project.json`, a broken requirements line, an unreachable remote and four checkpoints at once all ended with a clear message and no crash. Boot with a deleted `STATE.md` or corrupt manifest did not say so in its last line; to check whether it warned at all.
- `brain close` recorded into an inbox file named after the parent Claude session rather than the session id it was given; harmless, but the naming is confusing.

## 2. Learning system

- **Why the model-choice learner never tried a cheaper model** (E9a). All 80 recorded outcomes are standard-risk, tier-2, with a check, so every one was eligible. Asked directly (`mlearn.suggest_arm` over 400 draws with the real state), the learner tries one step cheaper (Opus at low effort) about 20% of the time, as designed. The cause is the data path: the outcomes were recorded after the fact for work where the lead chose Opus/medium itself, and the learner is consulted only inside `brain hr hire`, which sessions rarely used and which is now optional. As built, it can never collect the comparisons it needs. It has to be fed by designed experiments (paired trials on the same task with different settings), which tonight's runner can produce.

## 3. Research (memos in `docs/research/round5/`)

- **02 community** (done): the best-supported pattern is a thin always-loaded layer, state in files and "done" tied to a real check, ideally by a fresh reviewer. Measured: a public benchmark of five Claude Code plugins against plain found 2–5× the cost with "basically identical" output; a 2026 study found context files do not generally improve success and raise cost over 20%. 18 testable hypotheses.
- **03 learning** (done): data, not algorithms, is the bottleneck. Most memory systems for coding agents do not beat no memory unless the lessons are verified and checked for fit; text and prompt optimisers often do not beat run-to-run noise; at this scale only large effects or cost metrics can be proven. 16 testable hypotheses.
- **01 Anthropic** (done): "less scaffolding, more checks". On current models, these instructions now cause over-work or over-cost: explicit verification steps, "keep going" lines, emphasis, standing "delegate" lines, broad "never" rules, and accumulated cautions. For long projects Anthropic recommends a JSON feature list with pass flags, a progress log, a failed-approaches log, an end-to-end smoke check at the start of each session, one feature per session, and git; a fresh session reading files can beat compaction. Hooks do not run with two repositories attached (the brain's README says the same), so boot, close and checkpoint depend on Claude remembering; the trials measure that compliance. 16 testable hypotheses.
- **04 research mode**: running.
