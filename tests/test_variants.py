"""candidate2 variant: short always-loaded text, every mode named, skills exist, secret rule present."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VAR = ROOT / "evals" / "variants"
MODES = ["quick", "fix", "build", "project", "continue", "research", "explore", "operate",
         "data", "finance", "write", "create", "career", "advise", "brain"]
PENDING = {"kits/finance/fincheck.py", "method/dod/finance.md"}  # written by a parallel worker


class Candidate2(unittest.TestCase):
    def setUp(self):
        self.text = (VAR / "candidate2" / "CLAUDE.md").read_text()

    def test_word_budget(self):
        self.assertLessEqual(len(self.text.split()), 520)

    def test_every_mode_has_a_row(self):
        rows = {m.group(1) for m in re.finditer(r"^\| (\w+) \|", self.text, re.M)}
        for mode in MODES:
            self.assertIn(mode, rows)
        modes_doc = (ROOT / "docs/plan/uses/MODES.md").read_text()
        doc_ids = set(re.findall(r"^\| ([a-z]+) \| ", modes_doc, re.M)) - {"id"}
        self.assertTrue(doc_ids <= set(MODES), doc_ids - set(MODES))

    def test_named_skills_exist(self):
        for name in set(re.findall(r"`(brain-[a-z]+)`", self.text)):
            found = [(VAR / v / ".claude/skills" / name / "SKILL.md").exists()
                     for v in ("candidate2", "candidate2-nohooks")]
            in_brain = (ROOT / ".claude/skills" / name / "SKILL.md").exists()
            self.assertTrue(all(found) or in_brain, name)
            deleted = (VAR / "candidate2" / "DELETE").read_text().split()
            self.assertNotIn(f".claude/skills/{name}", deleted)

    def test_skill_paths_exist(self):
        for skill in (VAR / "candidate2/.claude/skills").glob("*/SKILL.md"):
            for p in re.findall(r"`(?:python3 )?((?:method|kits)/[\w/.-]+)", skill.read_text()):
                self.assertTrue((ROOT / p).exists() or p in PENDING, f"{skill}: {p}")

    def test_secret_rule(self):
        t = self.text.lower()
        for phrase in ("never write it back", "environment variable", "needs_you.md",
                       "naming the variable only", "reply", "export"):
            self.assertIn(phrase, t)

    def test_nohooks_twin(self):
        nh = VAR / "candidate2-nohooks"
        self.assertEqual((nh / "CLAUDE.md").read_text(), self.text)
        self.assertIn(".claude/settings.json", (nh / "DELETE").read_text().split())
        self.assertFalse((nh / ".claude/settings.json").exists())


if __name__ == "__main__":
    unittest.main()
