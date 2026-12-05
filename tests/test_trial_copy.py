"""A trial's brain copy must not hold the hidden graders or the tasks' answers
(W19: evals/graders, with the planted secret and reference outputs, was copied)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import run_whole  # noqa: E402


class TrialCopy(unittest.TestCase):
    def test_graders_tasks_and_runs_stay_out(self):
        with tempfile.TemporaryDirectory() as t:
            dst = Path(t) / "brain"
            shutil.copytree(ROOT, dst, ignore=run_whole._brain_ignore(ROOT), symlinks=True)
            for rel in ("evals/graders", "evals/tasks", "evals/runs", "evals/quality"):
                self.assertFalse((dst / rel).exists(), rel)
            self.assertTrue((dst / "CLAUDE.md").is_file())


if __name__ == "__main__":
    unittest.main()
