"""Learned router beside the rule router (W13): multinomial naive Bayes over
accent-folded words and bigrams, trained by evals/uses/train_router.py on the
dev kinds plus evals/routing.jsonl. Held-out agreement did not beat the rules
(see evals/uses/W13-mlrouter-report.md), so engine.route.classify does not use
it; hybrid() is kept for measurement and is off unless asked for.
Standard library only.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from . import route
MODEL_FILE = Path(__file__).resolve().parent / "route_model.json"
_MODEL_CACHE: dict = {}


def model_features(text: str) -> list[str]:
    """Words and word bigrams of the accent-folded text."""
    toks = route._tokens(text)
    return toks + [a + "_" + b for a, b in zip(toks, toks[1:])]


def load_model(path: Path | None = None) -> dict | None:
    path = Path(path or MODEL_FILE)
    key = str(path)
    if key not in _MODEL_CACHE:
        try:
            _MODEL_CACHE[key] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _MODEL_CACHE[key] = None
    return _MODEL_CACHE[key]


def _nb_predict(nb: dict, feats: list[str]) -> tuple[str, float]:
    scores = {}
    for lbl, prior in nb["prior"].items():
        lp, unseen = nb["logp"][lbl], nb["unseen"][lbl]
        known = [f for f in feats if any(f in nb["logp"][x] for x in nb["logp"])]
        scores[lbl] = prior + sum(lp.get(f, unseen) for f in known)
    top = max(scores.values())
    z = sum(math.exp(v - top) for v in scores.values())
    best = max(sorted(scores), key=lambda k: scores[k])
    return best, 1.0 / z


def model_predict(text: str, path: Path | None = None) -> dict | None:
    """{family, tier, p_family, p_tier} from the naive Bayes model, or None without a model file."""
    m = load_model(path)
    if not m:
        return None
    feats = model_features(text)
    fam, pf = _nb_predict(m["family"], feats)
    tier, pt = _nb_predict(m["tier"], feats)
    return {"family": fam, "tier": int(tier), "p_family": round(pf, 4), "p_tier": round(pt, 4)}



def hybrid(text: str, manifest: dict | None = None, use_model: bool = True, path: Path | None = None) -> dict:
    """Rules first; the model only where the rules fall back to a default
    ('unsure' or 'no task verb'). Triggers and forcing words always stay with
    the rules. Without a model file, or with use_model=False, this is classify()."""
    res = route.classify(text, manifest)
    if not use_model or route._trigger(route._tokens(text)):
        return res
    unsure = "unsure" in res["reason"] or "no task verb" in res["reason"]
    pred = model_predict(text, path) if unsure else None
    if pred:
        res = dict(res, family=pred["family"], tier=pred["tier"], reason="learned model; rules were unsure")
    return res
