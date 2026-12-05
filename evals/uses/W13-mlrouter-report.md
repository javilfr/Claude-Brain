# W13: learned classifier beside the rule router

Model: multinomial naive Bayes (alpha 0.5) over accent-folded words and word bigrams, one model for family and one for size. Trained only on the 249 dev kinds plus the non-trigger lines of `evals/routing.jsonl`; held-out kinds are never read (a test checks this). Built deterministically by `python3 evals/uses/train_router.py` into `engine/route_model.json`; `--check` confirms the file matches a rebuild.

Hybrid (`engine/route_model.py: hybrid`): rules first; triggers and forcing words always stay with the rules; the model decides only when the rules fall back to a default ("unsure between 1 and 2", "no task verb"). `use_model=False`, or a missing model file, returns exactly `route.classify`.

## Result (tier and family both right) — `python3 evals/uses/eval_router_model.py`

| split | rules alone | model alone | hybrid |
|---|---|---|---|
| held-out (251) | **68.1%** | 33.9% | 67.7% |
| dev (249, trained on) | 81.5% | 100.0% | 83.1% |

Variants tried on the same split (alpha 0.1/0.5/1.0, words only or words+bigrams): model alone 30.3–36.3%, unsure-only hybrid 64.9–66.9%; a confidence-threshold hybrid peaked at 64.9%. None beats rules alone.

## Decision

The bar was +5 points on held-out. The hybrid loses 0.4 points, so **`engine/route.py` is unchanged** and `classify` does not use the model. The model, trainer, evaluator and hybrid stay in their own files for measurement.

Why: about 250 short examples spread over 8 families × 4 sizes is too little for a bag-of-words model; it memorises dev (100%) and generalises poorly (34%). The rules encode structure (questions, fix verbs, forcing words) that words alone do not carry. A learned model would need several thousand labelled requests, or features built on the rule outputs, before it is worth another try.
