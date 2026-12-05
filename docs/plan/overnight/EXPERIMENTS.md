# Experiments, pre-registered

Written before the first trial of each experiment; a change after a trial starts is dated and explained. Arms run in fresh folders, interleaved, same model and effort within a comparison. Graders are scripts unless stated. "Not shown" is the default verdict.

**Power, stated up front.** With 8–20 paired tasks and 1–3 trials, only large pass-rate differences (about 25 points or more) can be shown; about 200 runs per arm would be needed for 10 points (learning memo, section 5). So each experiment names a primary metric it can actually decide: pass rate for large effects, tokens, turns, minutes and false "done" claims for the rest. Pass rate is then a non-inferiority guard: a variant that saves tokens must not pass fewer tasks than the arm it replaces by more than one task in eight.

**Decision rule (all experiments unless stated).** Ship a variant when it beats its comparator on the primary metric on at least 6 of 8 paired tasks (sign test p ≤ 0.15 at screening, ≤ 0.05 for a plan verdict) and fails no guard; revert when it is worse on at least 6 of 8; otherwise "not shown, keep the current version". Every text change to the brain (instructions, lessons, templates) must also beat a selection-only null: the same accept rule applied to an A/A run must not accept (learning memo H3).

**Arms.** P plain Claude Code, no brain. C the brain's CLAUDE.md only, copied into the project. F the full brain beside the project. Variants are named V-<letter>.

| ID | Question | Arms | Tasks | Primary metric | Guards | Source |
|---|---|---|---|---|---|---|
| E0 | How noisy is a trial? | F vs F | 4 whole-brain tasks × 2 | spread of tokens and minutes, pass agreement | none (must not "ship") | evaluation rules |
| E1 | Does the brain beat plain, situation by situation? | P, C, F | 8 whole-brain tasks (web feature, continuation, data report, bilingual document, bug hunt, six-sentence requirement list, and the rest of the suite) | pass rate and false "done" claims per task | tokens ≤ 1.3× P | owner's goal R9 |
| E2 | Is a quick chat as cheap as plain? | P, F | 6 quick prompts (3 questions, 3 one-line fixes) | tokens and tool calls; must be within +10% of P | correct answer | community H2 |
| E3 | Which project memory resumes best in a fresh chat? | P (git only), F (STATE.md), V-J (JSON feature list editable only in `passes`, smoke test at start, short resume packet) | 3 two-session builds: session 1 cut at a fixed budget, session 2 sees only the repository | features finished by the end of session 2 and false "done" claims | tokens spent before the first productive edit | Anthropic long-running harness; community H3, H15 |
| E4 | Does a thinner always-loaded text lose anything? | F vs V-T (CLAUDE.md with only non-inferable items: commands, owner rules, gotchas) | E1 tasks + E2 prompts | tokens and turns | pass rate non-inferior | community H1, H10; learning H5 |
| E5 | Can a research mode beat plain at research? | P, F, V-R (research protocol from memo 04: decompose, search wide, read primary sources, claim-level verification by a fresh checker, confidence per claim) | 6 research questions with verifiable answers | claims correct and supported by a source that the grader fetches (scripted check), blinded rubric for completeness | minutes ≤ 2× P | community H7; memo 04 |
| E6 | Does a real-run check help visual work (game, web, phone)? | F vs V-G (done requires a scripted browser check: canvas not blank, input changes state) | 3 tasks: canvas game feature, web form, phone-width layout; hidden Playwright grader | hidden check pass and false "done" | tokens ≤ 1.3× F | community H4; Anthropic harness design |
| E7 | Does a fresh reviewer at the end catch what the author missed? | F vs V-V (read-only reviewer pass at size 2+) | 4 tasks each with 3 planted omissions | omissions found and fixed (scripted) | tokens ≤ 1.25× F | community H5 |
| E8 | Do modes beat one always-on brain? | P, F, V-M (router: quick / build / continue / research procedures chosen from the request's first words) | E1 + E2 + E5 subsets | per-situation best-of score: V-M must be no worse than the best of P and F in every situation | none | community H13; owner R8 |
| E9 | Can the learners act? | offline | recorded outcomes, tonight's trials | (a) why cheaper arms were never explored; (b) replay of tonight's paired trials into the bandit and the memory scorer; (c) A/A false-accept rate of each accept rule | none | learning H1, H2, H3, H15 |

Order: E0 and E2 first (cheap, set the noise floor), E1, then E3, E5, E6 in parallel with E4, then E7 and E8 once the winners of E3 to E6 are known. E9 runs offline throughout.
