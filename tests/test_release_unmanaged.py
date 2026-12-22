"""brain release in a repository the brain does not manage: one call that
fast-forwards main (and pushes when there is a remote), writing no brain files."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "BRAIN_PROJECT": ""}


def sh(cwd, *argv):
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, env=ENV, check=True).stdout.strip()


def release(cwd, *extra):
    return subprocess.run([sys.executable, str(BRAIN / "bin/brain"), "release", "--project", str(cwd), "--run-gates", *extra],
                          cwd=cwd, capture_output=True, text=True, env=ENV)


class ReleaseUnmanaged(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        sh(self.repo, "git", "init", "-q", "-b", "main")
        (self.repo / "a.txt").write_text("1\n")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "init")
        sh(self.repo, "git", "checkout", "-qb", "claude/chat-1")
        (self.repo / "a.txt").write_text("2\n")
        sh(self.repo, "git", "commit", "-qam", "work")

    def test_no_remote_fast_forwards_local_main(self):
        r = release(self.repo, "--push")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(self.repo, "git", "rev-parse", "main"), sh(self.repo, "git", "rev-parse", "HEAD"))
        self.assertFalse((self.repo / ".brain").exists())

    def test_pushes_to_origin_main(self):
        bare = self.tmp / "origin.git"
        sh(self.tmp, "git", "init", "-q", "--bare", "-b", "main", str(bare))
        sh(self.repo, "git", "remote", "add", "origin", str(bare))
        r = release(self.repo, "--push")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sh(bare, "git", "rev-parse", "main"), sh(self.repo, "git", "rev-parse", "HEAD"))

    def test_refuses_a_dirty_tree_and_takes_a_diverged_main_in(self):
        (self.repo / "a.txt").write_text("dirty\n")
        self.assertEqual(release(self.repo, "--push").returncode, 1)
        sh(self.repo, "git", "checkout", "-q", "--", "a.txt")
        sh(self.repo, "git", "checkout", "-q", "main")
        (self.repo / "b.txt").write_text("x\n")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "other")
        sh(self.repo, "git", "checkout", "-q", "claude/chat-1")
        r = release(self.repo, "--push")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("on this machine only", r.stdout)
        self.assertEqual(sh(self.repo, "git", "show", "main:a.txt"), "2")
        self.assertEqual(sh(self.repo, "git", "show", "main:b.txt"), "x")

    def test_without_push_only_reports(self):
        before = sh(self.repo, "git", "rev-parse", "main")
        r = release(self.repo)
        self.assertEqual(r.returncode, 0)
        self.assertIn("ready to release", r.stdout)
        self.assertEqual(sh(self.repo, "git", "rev-parse", "main"), before)


if __name__ == "__main__":
    unittest.main()
