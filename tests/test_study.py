import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("study", Path(__file__).parents[1] / "evals/uses/study.py")
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


class JsonBlock(unittest.TestCase):
    def test_object_with_inner_list(self):
        self.assertEqual(study.json_block('x {"a": [1, 2], "rank": ["B"]} y'), {"a": [1, 2], "rank": ["B"]})

    def test_list_of_objects(self):
        self.assertEqual(study.json_block('```json\n[{"id": 1}, {"id": 2}]\n```'), [{"id": 1}, {"id": 2}])

    def test_fence_inside_json(self):
        text = '```json\n[{"id": "sw-163", "content": "# Notes\\n```py\\nprint(1)\\n```"}]\n```'
        self.assertEqual(study.json_block(text)[0]["id"], "sw-163")

    def test_garbage(self):
        self.assertIsNone(study.json_block("no json here"))
        self.assertIsNone(study.json_block("{broken"))


class Defang(unittest.TestCase):
    def test_masks_key_shapes(self):
        fake = "sk_" + "live_" + "a1B2c3D4e5F6g7H8i9J0k1L2"
        out = study.defang("STRIPE_KEY=" + fake + " and AKIA" + "ABCDEFGHIJKLMNOP")
        self.assertEqual(out, "STRIPE_KEY=sk_live_EXAMPLE and AKIAEXAMPLE")

    def test_masks_long_hex(self):
        self.assertEqual(study.defang("OWM_KEY=" + "3f9a" * 8 + "\n"), "OWM_KEY=EXAMPLEKEY\n")

    def test_leaves_prose(self):
        self.assertEqual(study.defang("ask-me skill_test sk_live"), "ask-me skill_test sk_live")


if __name__ == "__main__":
    unittest.main()
