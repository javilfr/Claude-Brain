"""Agreement (tier and family both right) for rules alone, model alone and the hybrid.

    python3 evals/uses/eval_router_model.py [--split heldout|dev]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine import route, route_model  # noqa: E402
from evals.uses.check import split_of  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=("dev", "heldout"), default="heldout")
    a = ap.parse_args(argv)
    rows = [json.loads(x) for x in (ROOT / "evals/uses/kinds.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if split_of(r["id"]) == a.split]
    ok = {"rules": 0, "model": 0, "hybrid": 0}
    for r in rows:
        e = r["expected_route"]
        hit = lambda g: g["tier"] == e["tier"] and g["family"] == e["family"]  # noqa: E731
        ok["rules"] += hit(route.classify(r["example"]))
        ok["model"] += hit(route_model.model_predict(r["example"]))
        ok["hybrid"] += hit(route_model.hybrid(r["example"]))
    print(f"split {a.split} ({len(rows)} kinds): " + ", ".join(f"{k} {100 * v / len(rows):.1f}%" for k, v in ok.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
