"""Committed trial evidence must survive a fresh clone: no tracked symbolic link
under evals/runs may point outside the repository (quality round 2 committed
links into /tmp, which broke the rehearsal copy on every clean checkout)."""
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RunsHaveNoDanglingLinks(unittest.TestCase):
    def test_no_tracked_link_leaves_the_repository(self):
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-s", "evals/runs"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        bad = []
        for line in out.stdout.splitlines():
            mode, _, _, path = line.split(None, 3)
            if mode != "120000":
                continue
            target = os.readlink(ROOT / path) if (ROOT / path).is_symlink() else ""
            resolved = (ROOT / path).parent.joinpath(target).resolve()
            if os.path.isabs(target) or ROOT.resolve() not in resolved.parents:
                bad.append(f"{path} -> {target}")
        self.assertEqual(bad, [], "tracked links that dangle in a fresh clone")


if __name__ == "__main__":
    unittest.main()
