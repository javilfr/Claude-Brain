"""Train the learned router (multinomial naive Bayes) and write engine/route_model.json.

Training data: the dev half of evals/uses/kinds.jsonl (split by check.split_of)
plus every line of evals/routing.jsonl. Held-out kinds are never read.
Features: accent-folded words and word bigrams, as engine.route folds text.
Deterministic: same inputs give a byte-identical file.

    python3 evals/uses/train_router.py            # write the model
    python3 evals/uses/train_router.py --check    # exit 1 if the file differs from a rebuild
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.route_model import model_features  # noqa: E402
from evals.uses.check import split_of  # noqa: E402

KINDS = ROOT / "evals" / "uses" / "kinds.jsonl"
ROUTING = ROOT / "evals" / "routing.jsonl"
OUT = ROOT / "engine" / "route_model.json"
ALPHA = 0.5
MIN_COUNT = 1


def examples() -> list[tuple[str, str | None, int | None]]:
    out = []
    for line in KINDS.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if split_of(r["id"]) == "dev":
            e = r["expected_route"]
            out.append((r["example"], e["family"], int(e["tier"])))
    for line in ROUTING.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("trigger"):
            continue  # command phrases are handled by rules, never by the model
        out.append((r["text"], r.get("family"), int(r["tier"]) if "tier" in r else None))
    return out


def _nb(pairs: list[tuple[list[str], str]]) -> dict:
    docs = Counter(lbl for _, lbl in pairs)
    counts: dict[str, Counter] = defaultdict(Counter)
    for feats, lbl in pairs:
        counts[lbl].update(feats)
    vocab = sorted({f for c in counts.values() for f in c})
    n = sum(docs.values())
    model = {"prior": {}, "unseen": {}, "logp": {}}
    for lbl in sorted(docs):
        total = sum(counts[lbl].values()) + ALPHA * (len(vocab) + 1)
        model["prior"][lbl] = round(math.log(docs[lbl] / n), 5)
        model["unseen"][lbl] = round(math.log(ALPHA / total), 5)
        model["logp"][lbl] = {f: round(math.log((counts[lbl][f] + ALPHA) / total), 5)
                              for f in vocab if counts[lbl][f] >= MIN_COUNT}
    return model


def train() -> dict:
    ex = examples()
    fam = [(model_features(t), f) for t, f, _ in ex if f]
    tier = [(model_features(t), str(s)) for t, _, s in ex if s is not None]
    return {"version": 1, "alpha": ALPHA, "trained_on": {"family": len(fam), "tier": len(tier)},
            "family": _nb(fam), "tier": _nb(tier)}


def dump(model: dict) -> str:
    return json.dumps(model, sort_keys=True, separators=(",", ":")) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text = dump(train())
    if a.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("model file matches a rebuild" if ok else "model file differs from a rebuild")
        return 0 if ok else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
