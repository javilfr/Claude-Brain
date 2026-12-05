import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import route, route_model  # noqa: E402
from evals.uses import train_router  # noqa: E402


class RouteModelTest(unittest.TestCase):
    def test_training_is_deterministic(self):
        self.assertEqual(train_router.dump(train_router.train()), train_router.dump(train_router.train()))

    def test_model_file_matches_rebuild(self):
        self.assertEqual(train_router.OUT.read_text(encoding="utf-8"), train_router.dump(train_router.train()))

    def test_no_heldout_kind_in_training(self):
        from evals.uses.check import split_of
        held = {json.loads(x)["example"] for x in (ROOT / "evals/uses/kinds.jsonl").read_text().splitlines()
                if split_of(json.loads(x)["id"]) == "heldout"}
        train_texts = {t for t, _, _ in train_router.examples()}
        routing = {json.loads(x)["text"] for x in (ROOT / "evals/routing.jsonl").read_text().splitlines()}
        self.assertFalse((held & train_texts) - routing)

    def test_hybrid_falls_back_without_model_file(self):
        missing = Path(tempfile.mkdtemp()) / "none.json"
        text = "write something about whales"
        self.assertIsNone(route_model.model_predict(text, missing))
        self.assertEqual(route_model.hybrid(text, path=missing), route.classify(text))

    def test_flag_turns_model_off(self):
        text = "write something about whales"
        self.assertEqual(route_model.hybrid(text, use_model=False), route.classify(text))

    def test_triggers_stay_with_rules(self):
        self.assertEqual(route_model.hybrid("Continue"), route.classify("Continue"))

    def test_prediction_shape(self):
        p = route_model.model_predict("fix the login button")
        self.assertEqual(p["family"], "software")
        self.assertIn(p["tier"], (0, 1, 2, 3))


if __name__ == "__main__":
    unittest.main()
