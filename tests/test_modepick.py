import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals" / "uses"))
import modepick as m


class Parse(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(m.parse_answer('{"mode": "fix", "size": 1}'), {"mode": "fix", "size": 1})

    def test_fenced_prose(self):
        t = 'Sure.\n```json\n{"mode":"Quick","size":"0"}\n```'
        self.assertEqual(m.parse_answer(t), {"mode": "quick", "size": 0})

    def test_bad(self):
        self.assertEqual(m.parse_answer("no json"), {"mode": "", "size": None})
        self.assertIsNone(m.parse_answer('{"mode":"build","size":"x"}')["size"])

    def test_split(self):
        self.assertIn(m.split_of("sw-001"), {"dev", "heldout"})


class Score(unittest.TestCase):
    def test_score(self):
        rows = [{"id": "a", "family": "f", "mode": "fix", "size": 1},
                {"id": "b", "family": "f", "mode": "quick", "size": 0},
                {"id": "c", "family": "g", "mode": "build", "size": 2}]
        ans = {"a": {"mode": "fix", "size": 1}, "b": {"mode": "advise", "size": 0}}
        r = m.score(rows, ans)
        self.assertEqual(r["overall"]["n"], 2)
        self.assertEqual(r["overall"]["mode"], 50.0)
        self.assertEqual(r["overall"]["size"], 100.0)
        self.assertEqual(r["overall"]["both"], 50.0)
        self.assertEqual(r["confusions"], [["quick", "advise", 1]])
        self.assertNotIn("g", r["family"])


if __name__ == "__main__":
    unittest.main()
