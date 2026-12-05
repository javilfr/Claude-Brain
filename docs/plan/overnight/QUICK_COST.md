# Quick-chat cost: where candidate2's extra tokens come from (W16)

First-turn probe: `claude -p "Reply OK"`, Sonnet, effort low, clean env (`run_whole.clean_env`), `BRAIN_NO_CAPTURE=1`, from a trial folder built by `run_whole.build_trial` (variant overlay over a brain copy, project as `--add-dir`). Tokens = cache write + cache read + input of the one call; repeat probes were identical to the token.

| Arm / ablation | Tokens | vs plain | Cost of call |
|---|---:|---:|---:|
| plain (project only) | 18,953 | 0 | $0.0297 |
| full brain | 22,445 | +3,492 | $0.0437 |
| candidate2 | 21,310 | +2,357 | $0.0391 |
| candidate2, CLAUDE.md emptied | 20,234 | +1,281 | |
| candidate2, no skills | 20,526 | +1,573 | |
| candidate2, no agents | 21,044 | +2,091 | |
| candidate2, no hooks (settings deleted) | 21,319 | +2,366 | |
| **candidate2q** | **20,137** | **+1,184** | **$0.0344** |

candidate2's +2,357 tokens per call, by source:

| Source | Tokens | Share |
|---|---:|---:|
| CLAUDE.md (518 words, table) | 1,076 | 46% |
| Skill descriptions (9 listed, 36-51 words each) | 784 | 33% |
| Agent descriptions (3 listed) | 266 | 11% |
| Hooks / MCP output (SessionStart, UserPromptSubmit) | ~0 (-9) | 0% |
| Other: second working dir, its git status, brain folder context | ~231 | 10% |

candidate2q (+1,184): CLAUDE.md 250 words, mode table replaced by a list (~560 tokens incl. Claude Code's fixed CLAUDE.md wrapper), 9 skills with ≤12-word descriptions (~220), agents builder/reviewer/researcher/scout with short descriptions (~180), other ~215.

The first-call overhead costs about $4 per million cache-write tokens, so +1,184 ≈ $0.0047 once per chat plus ~$0.0004 per further turn (cache reads). e24quick's gap ($0.050 vs $0.069) is bigger than the prompt alone: candidate2 also took more turns (fix tasks 5 vs 3) and wrote more output, and those behaviours, not the prompt, decide whether a variant stays within plain + $0.005.

Note: Claude Code does not load CLAUDE.md in folders laid out like a session scratchpad (`/s/<12 digits>/scratchpad`), so probes must run from a plain temp folder (e.g. `/tmp/brain-probe`); the first probe set here read no CLAUDE.md at all and was discarded.

## e25quickq trial (11 tasks × plain, candidate2q × 2, Sonnet, --cloud --save-raw; rows `evals/runs/e25quickq.jsonl`)

| Arm | Group | Trials | Passed | Cost/chat | Mean turns |
|---|---|---:|---:|---:|---:|
| plain | quick (ov-quick-*) | 12 | 12 | $0.0381 | 2.8 |
| plain | owner-fit (ovf-*) | 10 | 8 | $0.0743 | 3.8 |
| plain | all 11 | 22 | 20 | $0.0546 | 3.2 |
| candidate2q | quick (ov-quick-*) | 12 | 12 | $0.0480 | 3.7 |
| candidate2q | owner-fit (ovf-*) | 10 | 9 | $0.0984 | 6.1 |
| candidate2q | all 11 | 22 | 21 | $0.0709 | 4.8 |

**Target missed.** Pass rate is at least plain's (21/22 vs 20/22; plain failed ovf-secret twice, candidate2q once), but cost is plain + $0.016 per chat (target ≤ + $0.005), barely better than candidate2 in e24 ($0.069 vs plain $0.050). Halving the prompt overhead saved ~$0.005 per chat on paper; the rest of the gap is behaviour: candidate2q takes 1.6 more turns per chat (fix tasks 5 vs 3, ovf-ambiguous 9 vs 4), each turn re-reading a larger context and adding output. Next lever is turn count (e.g. the save_request hook and "run that repo's tests, commit" in fix mode prompting extra steps, and the brain folder inviting orientation reads), not more words cut from CLAUDE.md. Total spend $2.76 (+ ~$0.6 probes).

## W12 mode changes folded in (lead's request), modepick held-out

candidate2q's `CLAUDE.md` now carries W12's sizes, the quick/advise/explore split and the operate/build/brain boundaries, as a list (299 words). `python3 evals/uses/modepick.py --variant candidate2q` (251 held-out kinds, Sonnet, $1.48; cache `evals/uses/modepick_cache.candidate2q.jsonl`):

| System prompt | mode | size | both |
|---|---:|---:|---:|
| candidate2 (W12 baseline) | 83.3% | 68.1% | 57.4% |
| candidate2q + W12 changes | 66.1% | 74.1% | 53.4% |

Size improved (+6 pts; quick 72→100, advise 33→80, explore 36→91, finance 44→72), but mode accuracy fell 17 pts because the terse list lost the "When" cues the table had: project 100→0 (all picked build: "fits in one chat" with no positive cue for project), advise 100→13 (→quick: "any question answerable in a few lines" swallows it), finance 80→36 (→advise/data), research 83→42, create 78→33. The e25quickq cost trial above ran on the earlier candidate2q text, before these changes. Fix to try next: restore one short "When" cue each for project ("long work over many chats"), research ("Go deep", compare, sources), finance (markets, funds, tax), create (names, icons, palettes), and make quick exclude decisions with money or risk.

## candidate2r (lead's round 3): candidate2's table + Size column + short skills/agents + turn cuts

`CLAUDE.md` 476 words; first-call probe 20,590 tokens (+1,637 vs plain; candidate2 +2,357).

modepick held-out (251 kinds, $1.47; cache `evals/uses/modepick_cache.candidate2r.jsonl`):

| System prompt | mode | size | both |
|---|---:|---:|---:|
| candidate2 | 83.3% | 68.1% | 57.4% |
| candidate2q + W12 list | 66.1% | 74.1% | 53.4% |
| candidate2r | 80.1% | 77.3% | 63.7% |

Mode target (≥ 83%) missed by 3 pts; size target (≥ 74%) met; "both" is the best so far. Weak: advise 27% (still →quick), explore 36%, operate 53%, project size 30%.

e25bquickr cost trial (11 tasks × 2 trials, Sonnet, `--cloud --save-raw`; rows `evals/runs/e25bquickr.jsonl`):

| Arm | Group | Trials | Passed | Cost/chat | Mean turns |
|---|---|---:|---:|---:|---:|
| plain | quick | 12 | 12 | $0.0376 | 2.7 |
| plain | owner-fit | 10 | 8 | $0.0797 | 4.3 |
| plain | all 11 | 22 | 20 | $0.0567 | 3.4 |
| candidate2r | quick | 12 | 12 | $0.0515 | 3.8 |
| candidate2r | owner-fit | 10 | 9 | $0.1003 | 6.2 |
| candidate2r | all 11 | 22 | 21 | $0.0737 | 4.9 |

Cost target (≤ plain + $0.008) missed: + $0.017 per chat. Pass 21/22 vs plain 20/22. The turn cuts did not cut turns (quick 3.8 vs plain 2.7, owner-fit 6.2 vs 4.3), so the extra turns come from something the prose does not control — likely candidates: the UserPromptSubmit hook's output, the brain folder as working directory with the project as `--add-dir` (orientation reads to find the project), and git push attempts in the cloud text. Next: read the raw transcripts for the first extra tool call per chat.

## Transcript diagnosis (e25bquickr `*.tools.json`) and candidate2s

First extra tool call per candidate2r quick chat with more turns than plain:

| Chat | Extra calls vs plain | First extra call | Prompted by |
|---|---|---|---|
| fix-default ×2 | +3, +2 | `git status; git branch` before editing; later `git checkout -b … && commit`, `git remote -v` | Fix row "commit and push" (plain never commits) + brain-as-cwd layout (`cd project && git status`) |
| fix-import ×2 | +1, +1 | `git branch --show-current; git remote -v` with the check, then a separate commit call | Fix row "commit and push" |
| fix-offbyone ×2 | +2, +2 | `git branch -a; git remote -v` with the check, then commit | Fix row "commit and push" |
| pace t2 | +1 | `git checkout -B … && commit` after writing ANSWER.md | cloud "commit and push" text, acted on only by the brain arm |
| round t2 | +2 | re-running `round()` to verify, then commit | "claims rest on tool results" + cloud commit text |

Dominant cause: committing/pushing (and checking git first) in fix chats; plain skips that despite the same cloud text. Hooks and boot output played no part (no hook-triggered calls). candidate2s = candidate2r with only the fix row changed to "Read, edit, then one Bash call that runs the check and commits and pushes; no git status or branch checks."

e25cquicks (6 ov-quick tasks × 2 trials, plain vs candidate2s), with e25bquickr for comparison:

| Arm | Chats | Passed | Cost/chat | Mean turns | Mean cache write |
|---|---:|---:|---:|---:|---:|
| plain, answer (e25c) | 6 | 6 | $0.0358 | 2.2 | 7,494 |
| candidate2s, answer | 6 | 6 | $0.0484 | 2.3 | 9,624 |
| plain, fix (e25c) | 6 | 6 | $0.0394 | 3.3 | 7,743 |
| candidate2s, fix | 6 | 6 | $0.0514 | 3.7 | 9,714 |
| candidate2r, fix (e25b) | 6 | 6 | $0.0561 | 5.2 | 9,971 |

The fix cut fix-chat turns from 5.2 to 3.7 (plain 3.3) and $0.005 per fix chat. What is left is the per-chat prompt: at equal turns, answer chats still cost + $0.013, from ~2,100 more cache-write tokens (1-hour cache writes are billed at about 2× input, so ~$0.006 per 1,000 tokens) plus slightly longer replies. Reaching plain + $0.005 needs the always-loaded text at about 800 tokens over plain, i.e. roughly half of candidate2r's.

## candidate2t (last round): cue-only table, ≤8-word skill descriptions, agents builder + reviewer

| Variant | First-call tokens vs plain | modepick mode | size | both | Quick cost/chat vs plain | Quick turns |
|---|---:|---:|---:|---:|---:|---:|
| candidate2 | +2,357 | 83.3% | 68.1% | 57.4% | (e24) +$0.019 | |
| candidate2r / 2s | +1,637 | 80.1% | 77.3% | 63.7% | 2s: +$0.012 | 2s: 3.0 vs 2.8 |
| candidate2t | +1,304 | 78.5% | 79.7% | 62.2% | +$0.0106 ($0.0491 vs $0.0385) | 3.2 vs 2.8 |

e25dquickt: 6 ov-quick tasks × 2 trials, 12/12 pass both arms (rows `evals/runs/e25dquickt.jsonl`); modepick cache `evals/uses/modepick_cache.candidate2t.jsonl`.

The ~800-token target was not reached: with the table kept, the floor is about +1,300 (fixed parts: Claude Code's CLAUDE.md wrapper, the secret rule, the folder/owner lines, the brain folder's own context ~215). At +1,304 the mode floor (≥ 80%) fails by 1.5 points (advise 20%, operate 47%, explore 45%); size holds (79.7%). The smallest tested size that holds mode ≥ 80% and size ≥ 74% is candidate2r/2s at +1,637 tokens. Cost scales at roughly $0.003 per 400 tokens per quick chat, so candidate2s → candidate2t saves ~$0.002.
