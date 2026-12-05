# W10: router agreement on the 500 kinds (plan item M3)

Split: CRC-32 of the id, odd = dev (tuned on), even = held-out (report only). `python3 evals/uses/check.py --split dev|heldout`.

Labels: 12 changes, all made before any router change, then frozen; each with its reason in `label_changes.jsonl` (sizes that broke "choose the smaller" or the row's own `size`, Continue = size 2, learning plans = personal).

## Result (tier and family both right)

| split | before | after |
|---|---|---|
| held-out (251 kinds) | 42.2% (tier 66.5, family 59.8) | **68.1%** (tier 83.3, family 78.5) |
| dev (249 kinds) | 41.8% | 81.5% (tier 91.6, family 88.4) |

Held-out target was 80% (90% stretch): **not reached**. The 13-point gap between dev and held-out shows that much of the gain on dev is vocabulary tuned to dev phrasings.

Held-out by family, before → after: career 38.5 → 46.2, data 24.0 → 52.0, finance 40.0 → 56.0, knowledge 31.4 → 54.3, language 8.0 → 72.0, meta 87.5 → 100, operations 11.8 → 70.6, personal 17.6 → 88.2, software 69.8 → 76.7.

## What changed in `engine/route.py`

- Neutral family for questions with no domain word: personal when it is about the asker (I, my, mi…), knowledge otherwise; tasks keep software.
- Vocabulary for operations (deploy, CI, configure, domain, DNS, https, docker, backup, API key, branches, hosting…), language (email, letter, reply, proofread, rewrite, tone, speech, story, post…), personal (health, home, purchases, travel, family), career, data and finance additions. Words listed twice no longer count twice; one-edit matches count only for words of six letters or more.
- Domain bonus for career, language and personal, but not when the deliverable is an app or a dashboard (then it is software or data work).
- Fixes or complaints that name software words are software; operations words with no build verb and no fault are operations.
- Size rules: a fix is size 1; a plan is size 1 (except a study plan); options or ideas are size 1; a question with work markers ("run the numbers", "with sources", "step by step") is size 1; operations are size 1 unless a routine; writing is size 2 only for long pieces (book, chapter, speech, blog post, subtitles, contract…) and never when marked short; a summary of a given item is size 1; big app features (accounts, map, offline, multiplayer, sign-in…) are size 2; "several deliverables" counts places, not synonyms; programme words must match exactly, and bare "weeks/months" no longer mean a programme.
- Triggers: "continue with", "sigue con", "pick up where…" anywhere resume; "adopt this repo" is a new project; "how much has this cost", "what's next", "what do you need from me" are status; "consolidate" and "the brain seems broken" are brain commands.

All `evals/routing.jsonl` lines and every test still pass. Mean time is about 7 ms per request.

## Next steps for the held-out gap

The remaining errors are mostly family boundaries that need context beyond the words: knowledge vs language for written pieces, data vs knowledge for reports, career vs language for messages, and the size of data analyses (an export or a survey is size 2, a single CSV is size 1). Better vocabulary will not close this. A small learned classifier (`BRAIN ml`), trained on dev and checked on held-out, is the next lever.
