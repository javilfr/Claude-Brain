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


class Candidate3(unittest.TestCase):
    """candidate3 (W14): candidate2 with the continue mode trusting boot's block."""

    def test_differs_from_candidate2_only_where_intended(self):
        c2, c3 = VAR / "candidate2", VAR / "candidate3"
        for f in c2.rglob("*"):
            if f.is_file() and f.name not in ("CLAUDE.md", "SKILL.md"):
                self.assertEqual(f.read_bytes(), (c3 / f.relative_to(c2)).read_bytes(), f)
        text = (c3 / "CLAUDE.md").read_text()
        self.assertIn("BRAIN boot --restore", text)
        self.assertIn("Trust it", text)
        self.assertLessEqual(len(text.split()), 580)  # candidate2 + the continue row (about 45 words)
        skill = (c3 / ".claude/skills/brain-project/SKILL.md").read_text()
        self.assertIn("BRAIN check <id> --", skill)

    def test_nohooks_twin(self):
        nh = VAR / "candidate3-nohooks"
        self.assertEqual((nh / "CLAUDE.md").read_text(), (VAR / "candidate3" / "CLAUDE.md").read_text())
        self.assertIn(".claude/settings.json", (nh / "DELETE").read_text().split())
        self.assertFalse((nh / ".claude/settings.json").exists())
        self.assertFalse((nh / ".claude/hooks").exists())


class Candidate2q(unittest.TestCase):
    """candidate2q: candidate2 at quick-chat cost (W16)."""
    def setUp(self):
        self.dir = VAR / "candidate2q"
        self.text = (self.dir / "CLAUDE.md").read_text()

    def test_shorter_than_candidate2(self):
        self.assertLessEqual(len(self.text.split()), 300)

    def test_every_mode_named(self):
        for mode in MODES:
            self.assertRegex(self.text, rf"\b{mode}\b")

    def test_kept_rules(self):
        t = self.text.lower()
        for phrase in ("never write it back", "environment variable", "needs_you.md",
                       "naming the variable only", "export", "never here", "the other attached repository",
                       "his phone", "his language", "decisions.md"):
            self.assertIn(phrase, t)

    def test_named_skills_reachable(self):
        deleted = (self.dir / "DELETE").read_text().split()
        for name in set(re.findall(r"`(brain-[a-z]+)`", self.text)):
            here = (self.dir / ".claude/skills" / name / "SKILL.md").exists()
            in_brain = (ROOT / ".claude/skills" / name / "SKILL.md").exists()
            self.assertTrue(here or (in_brain and f".claude/skills/{name}" not in deleted), name)

    def test_short_descriptions(self):
        for f in list(self.dir.glob(".claude/skills/*/SKILL.md")) + list(self.dir.glob(".claude/agents/*.md")):
            d = re.search(r"^description: (.*)$", f.read_text(), re.M).group(1)
            self.assertLessEqual(len(d.split()), 12, f)

    def test_agents_trimmed(self):
        kept = {f.stem for f in self.dir.glob(".claude/agents/*.md")}
        self.assertEqual(kept, {"builder", "reviewer", "researcher", "scout"})
        deleted = (self.dir / "DELETE").read_text().split()
        for a in (ROOT / ".claude/agents").glob("*.md"):
            self.assertTrue(a.stem in kept or f".claude/agents/{a.name}" in deleted, a.name)


class Candidate2r(Candidate2q):
    """candidate2r: candidate2's mode table with sizes, candidate2q's short skills and agents."""
    def setUp(self):
        self.dir = VAR / "candidate2r"
        self.text = (self.dir / "CLAUDE.md").read_text()

    def test_shorter_than_candidate2(self):
        self.assertLessEqual(len(self.text.split()), 500)

    def test_table_with_size(self):
        rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| (\w+) \| ([^|]+) \|", self.text, re.M)}
        for mode in MODES:
            self.assertIn(mode, rows)
            self.assertRegex(rows[mode], r"\d")

    def test_turn_cuts(self):
        self.assertIn("no git, no files, no brain commands", self.text)
        self.assertIn("test command once, commit and push in one step", self.text)


class Candidate2s(Candidate2r):
    """candidate2s: candidate2r with the fix row merged into one check-commit-push call."""
    def setUp(self):
        self.dir = VAR / "candidate2s"
        self.text = (self.dir / "CLAUDE.md").read_text()

    def test_turn_cuts(self):
        self.assertIn("no git, no files, no brain commands", self.text)
        self.assertIn("one Bash call that runs the check and commits and pushes", self.text)


class Candidate2t(Candidate2r):
    """candidate2t: cue-only mode table, 8-word skills, two agents."""
    def setUp(self):
        self.dir = VAR / "candidate2t"
        self.text = (self.dir / "CLAUDE.md").read_text()

    def test_turn_cuts(self):
        self.assertIn("no git, no files, no brain commands", self.text)
        self.assertIn("one call: check, commit, push", self.text)

    def test_short_descriptions(self):
        for f in list(self.dir.glob(".claude/skills/*/SKILL.md")) + list(self.dir.glob(".claude/agents/*.md")):
            d = re.search(r"^description: (.*)$", f.read_text(), re.M).group(1)
            self.assertLessEqual(len(d.split()), 8, f)

    def test_agents_trimmed(self):
        self.assertEqual({f.stem for f in self.dir.glob(".claude/agents/*.md")}, {"builder", "reviewer"})

    def test_table_with_size(self):
        rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| (\w+) \| [^|]+ \| ([^|]+) \|", self.text, re.M)}
        for mode in MODES:
            self.assertRegex(rows[mode], r"\d")


class Candidate4(Candidate2r):
    """candidate4 (W14 round 2): candidate2r with candidate3's Continue procedure."""
    def setUp(self):
        self.dir = VAR / "candidate4"
        self.text = (self.dir / "CLAUDE.md").read_text()

    def test_shorter_than_candidate2(self):
        self.assertLessEqual(len(self.text.split()), 520)  # candidate2r + the Continue row (about 35 words)

    def test_turn_cuts(self):
        self.assertIn("no git, no files, no brain commands", self.text)
        self.assertIn("one Bash call that runs the check and commits and pushes; no git status or branch checks", self.text)

    def test_continue_trusts_boot_but_reads_decisions(self):
        row = next(l for l in self.text.splitlines() if l.startswith("| continue |"))
        for phrase in ("BRAIN boot --restore", "Trust it", "git branch -a", ".brain/DECISIONS.md", "brain-project"):
            self.assertIn(phrase, row)

    def test_project_skill_checks_once_and_reviews_only_uncovered(self):
        skill = (self.dir / ".claude/skills/brain-project/SKILL.md").read_text()
        for phrase in ("BRAIN check <id> --", "whole suite once at the end", "No deliberate-break runs unless asked",
                       "only for a requirement no scripted check covers", ".brain/DECISIONS.md"):
            self.assertIn(phrase, skill)

    def test_only_intended_files_differ_from_candidate2r(self):
        base = VAR / "candidate2r"
        for f in base.rglob("*"):
            if f.is_file() and f.name not in ("CLAUDE.md", "save_request.py") and "brain-project" not in str(f):
                self.assertEqual(f.read_bytes(), (self.dir / f.relative_to(base)).read_bytes(), f)

    def test_uses_the_brains_secret_stripping_request_hook(self):
        # e27: candidate2r's old copy wrote the pasted key into .brain/REQUESTS.md (ovf-secret R1)
        self.assertFalse((self.dir / ".claude/hooks/save_request.py").exists())
        self.assertIn("secrets stripped", (VAR.parent.parent / ".claude/hooks/save_request.py").read_text())

    def test_nohooks_twin(self):
        nh = VAR / "candidate4-nohooks"
        self.assertEqual((nh / "CLAUDE.md").read_text(), self.text)
        self.assertEqual((nh / ".claude/skills/brain-project/SKILL.md").read_text(),
                         (self.dir / ".claude/skills/brain-project/SKILL.md").read_text())
        self.assertIn(".claude/settings.json", (nh / "DELETE").read_text().split())
        self.assertFalse((nh / ".claude/settings.json").exists())
        self.assertFalse((nh / ".claude/hooks").exists())


if __name__ == "__main__":
    unittest.main()
