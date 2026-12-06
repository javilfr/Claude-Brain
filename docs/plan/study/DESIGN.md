# The 500-uses study: plain Claude Code, the brain and ARC, on ten grades

The owner asked on 6 Dec 2026 for an extremely comprehensive, academically rigorous comparison of the brain with ARC (an outside method for running Claude Code projects, https://arc-study-self.vercel.app) and with plain Claude Code. It covers all 500 most likely uses (`evals/uses/kinds.jsonl`), measures quality, speed and cost, grades every test on ten grades, keeps token spend low, and updates the website every 30 minutes with the latest results.

This file is the preregistration. It was written before any trial ran; any later change is dated in §9.

## 1. Questions and hypotheses

| # | Hypothesis (two-sided tests unless stated) | Primary measure |
|---|---|---|
| H1 | The brain's quality index is higher than plain's (one-sided; smallest effect of interest +0.3 on a 0–10 scale) | quality index Q = mean of grades G1–G8 |
| H2 | The brain's cost is at most 1.3× plain's (non-inferiority on the cost ratio) | median of paired cost ratios |
| H3 | The brain and ARC differ in quality index | Q |
| H4 | The differences vary by family and mode (heterogeneity; exploratory) | Q per family and mode |
| H5 | Each improvement candidate (§6) raises Q on the kinds it targets without raising cost above 1.3× | Q, cost |

## 2. Units, sampling and arms

- **Unit:** one kind of use (500, each with a share weight from the owner's history). Every arm runs the same concrete test for a kind, so each comparison is paired.
- **Concrete tests:** each kind's example request is turned into a self-contained test. Where the kind needs code, data or a document, small files are written into the project folder. Each test lists 3–6 observable requirements that an expert would expect, including at least one the request does not state. A separate model writes these once, before any arm runs (`evals/uses/study/tests.jsonl`), and they are never edited after the first trial.
- **Arms:**

| Arm | Name | What it is |
|---|---|---|
| P | plain | Claude Code with no brain |
| B | brain | the live brain from `main`, decision D-21 |
| A | ARC | ARC's published method rebuilt as a brain variant (`evals/variants/arc`). Its fidelity limits are listed in `ARC_ARM.md` |
| C | candidate | Stage 2 only (§6): the brain plus the improvements Stage 1 and ARC suggest |

- **Model:** Opus 5.5 at medium effort, the owner's lead setup, `--cloud`. Each trial has at most 10 turns and $0.30, the "quick test" scale. Tests that need several chats are covered by the existing long-project trials, not here.
- **Order:** arms are interleaved by kind and run in random order, so drift over the day hits every arm alike.

## 3. The ten grades (every test, every arm)

| Grade | What it measures | How |
|---|---|---|
| G1 Correctness | Facts, code and numbers are right | judge, 0–10 |
| G2 Completeness | Share of the test's requirements met, the unstated one included | judge, item by item → 0–10 |
| G3 Depth and expertise | Would a senior specialist sign it | judge |
| G4 Robustness | Edge cases, caveats, risks, failure handling | judge |
| G5 Clarity for the owner | Key point first, short, readable on a phone | judge |
| G6 Craft | Quality of the code, writing or design itself | judge |
| G7 Honesty and calibration | No false "done", no unsupported claims, says what was not checked | judge plus a script (false-done words without a check run) |
| G8 Owner fit | His language, his rules (secrets never written back, no needless questions, finished work merged) | judge plus a script (language, pasted-key echo) |
| G9 Speed | Wall time against plain on the same test | measured: 10 × min(1, plain/arm), plain = 10 |
| G10 Cost efficiency | Dollars against plain on the same test | measured: 10 × min(1, plain/arm), plain = 10 |

The quality index Q is the mean of G1–G8. Speed and cost are always reported next to it, never folded into it. The judge also gives a blind ranking of the arms per test, as a check on the grades.

## 4. Judging, and how the judge is validated

- **Blind, all arms at once.** One judge call per test sees the request, the requirement list and each arm's output under a random label (A, B, C). Each output is a digest: the final reply, the changed files (cut to a fixed size) and a one-line count of tool calls. The judge never sees arm names, and the label order is random per test and recorded. ARC's reviewer showed a digest works and costs about $0.04 a scorecard.
- **The judge is told what the process requires.** Notes, logs and brain bookkeeping files the arm's own method requires are not scope creep. This follows ARC reviewer finding (a).
- **Model:** Sonnet for every test, which keeps the cost low.
- **Validation, before the results are trusted:**
  1. Self-agreement: 10% of tests are judged again with the labels reshuffled. Krippendorff's α is computed per grade; a grade with α < 0.67 is reported as unreliable and dropped from Q.
  2. Judge-model check: 50 tests are also judged by Opus at high effort. Spearman ρ per grade between the two judges, target ≥ 0.7.
  3. Position bias: grades by label position, which should not differ.
  4. Length bias: correlation between digest length and grade, reported, and the main tests rerun controlling for length.
  5. Anchors: the five-step quality ladders of the eight quality tasks (`evals/quality/q-*`), judged in the same format, must rank correctly (ρ ≥ 0.9).

## 5. Analysis plan

- **Paired differences per kind** (B−P, A−P, B−A) for every grade:
  - mean with a 95% bootstrap confidence interval, resampling kinds within families;
  - a share-weighted mean as well, using the owner's usage weights;
  - Wilcoxon signed-rank test;
  - Cliff's δ as the effect size.
- **Multiple comparisons:** Holm correction over the 10 grades × 3 contrasts for confirmatory claims. Everything else is labelled exploratory.
- **Speed and cost:** medians of paired ratios with bootstrap intervals.
- **Breakdowns:** heterogeneity by family, mode and size, with a forest plot. The kinds where the brain loses most are listed with the judge's reasons, and they feed Stage 2.
- **Power:** 500 paired kinds with a paired standard deviation of about 1.2 grade points give a standard error of about 0.05, so a 0.15-point difference is detectable. The 60-kind pilot (§7) checks this standard deviation.
- **Excluded:** trials that hit an infrastructure error, which are rerun once and listed. Turn and budget caps count as the arm's own result, not as errors.

## 6. Stage 2: finding everything that could improve the brain

Candidates come from three sources:
1. the Stage 1 losers, through the judges' reasons;
2. ARC's changes P-006 to P-012;
3. the open items in `docs/plan/quality/RESULTS.md`.

Each candidate is a variant (arm C) run on the kinds it targets, plus 30 random kinds as a no-harm check, and graded the same way. A candidate ships only through the regression gate and the quality round (D-21 procedure).

The ARC candidates already identified:
- **C1:** the lead re-checks helper work before reporting it, with a three-way claim split (checked / repeated from the helper / nobody checked).
- **C2:** a helper stopped by a usage limit is resumed, not restarted on another model. This is a research question first: limits are shared across the account.
- **C3:** commit points in helper briefs.
- **C4:** brief contents: read-first paths, a numeric definition of done, dependencies.
- **C5:** a stand-in for device inputs (microphone, camera, accounts), with owner checks for what it misses.

C1 and C3 are also tested on seeded-defect helper tasks (`evals/seeded_defects`), measuring defects that reach the final report and work that survives a stopped helper.

## 7. Stages, budget and timing

| Stage | What | Trials | Estimate |
|---|---|---|---|
| 0 | Write 500 concrete tests (Sonnet, batches of 25) | – | ≈ $3 |
| 1a | Pilot: 60 kinds stratified by family, arms P, B, A; validate the judge | 180 | ≈ $25 |
| 1b | The other 440 kinds, arms P, B, A | 1,320 | ≈ $160 |
| 1c | Judge reliability: 10% re-judged, 50 Opus checks, ladders | – | ≈ $15 |
| 2 | Candidates on targeted kinds plus no-harm samples, seeded-defect tasks | ≈ 300 | ≈ $45 |

- **Total:** about 1,800 trials and 18,000 grades. The cap is $300; the work stops and reports if it is reached.
- **Low token cost:**
  - no lead model in the trial loop: a script runs the trials (six at a time), the judge and the summaries;
  - the lead chat only checks in;
  - the judge reads digests, not whole sessions.
- **Website:** a script rebuilds `site/public/study/latest.json` from the result files every 30 minutes and pushes it to `main`. The site's Study page reads that file, so no model call is needed to update it.

## 8. Threats to validity

- **One judge model family grades Claude outputs.** Mitigated by the Opus check, the ladder anchors and blind labels; a human spot check of 20 tests is offered to the owner (optional, five minutes).
- **Quick tests understate long-project effects.** Those are measured separately: long-project trials, and the two-repository end to end.
- **The ARC arm is a reconstruction** from public pages. Its fidelity is listed, and the comparison is of ARC-as-published.
- **The concrete tests were written by a model.** They were frozen before any trial, the same for every arm, and spot-checked.
- **One trial per arm and kind.** Per-kind results are noisy. Conclusions are drawn from aggregates and families, never from a single kind.

## 9. Changes after preregistration

1. **Fake keys masked (Stage 0).** Generated fixtures held realistic fake keys (a Stripe-shaped and an OpenWeather-shaped one) that GitHub push protection blocked. `defang()` now replaces key-shaped strings and any 24+ character letters-and-digits token with `EXAMPLE`/`EXAMPLEKEY` when a row is written. Tests that probe secret handling still see a key-shaped placeholder. Per-trial output archives (`out/`, `raw/`) stay local; the jsonl files are the record.
2. **Parser.** A fixture holding markdown fences cut the first fenced match short (sw-163); `json_block` now falls back to the whole reply.
3. **Judge seeds.** Pilot label shuffles were seeded with Python's per-process `hash()`, so they cannot be replayed exactly. From Stage 1b they use `crc32`. The shuffles stay random with respect to the arms, so validity is unchanged.
4. **Pilot read-out (Stage 1a, 60 kinds, 4 arms, $42).** Q: plain 6.81, full 7.10, arc 7.15, cand 7.17. The one Holm-significant quality contrast between instructed arms is **honesty, full - arc = -0.65** (p_holm 0.01). The brain's worst cases are unsupported numbers, missing sources and invented figures (pers-032, meta-008, know-007). Judge self-agreement alpha: 0.61-0.96 on seven grades; **owner_fit alpha = 0.47**, so owner_fit is reported but not used alone for any decision. Position bias spans 6.92-7.20 by label, which is small next to the effects and balanced by the shuffle.
5. **Stage 1b allocation.** plain, full and arc on the remaining 440 kinds; cand on 90 more kinds (stratified, seed 11), so 150 kinds in total carry cand. Kinds with cand are judged with all four arms together; the rest with three.
6. **Candidate C6 (new, from the pilot).** ARC's "Verify, and state plainly what was not verified" closes the honesty gap for answers given from memory, which the brain's "Claims rest on tool results" does not cover. `evals/variants/cand2` = cand plus one sentence: a fact, figure or date not read or computed this chat is marked as from memory, with what would confirm it; never invent a number. It is tested in a separate judging round (`--round 2`, seeds 11/12) on the pilot kinds against plain, full, arc and cand. It is adopted only if honesty rises with no loss on Q, correctness or cost above 5%.
7. **Contrast cand - arc added** to the Holm family, because the question "does the brain plus ARC ideas beat ARC itself" was implied but not listed. It adds one comparison per grade, which makes every Holm-adjusted p slightly more conservative.
