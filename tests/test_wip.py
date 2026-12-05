"""Unsaved work survives the end of a cloud session (overnight audit, 5 Dec 2026).

A project that releases from main pushes work there only on a green gate, and
uncommitted changes are never pushed by a checkpoint. Both used to live only in
the container. Now a checkpoint pushes a snapshot of the working folder to a
private side branch, and the next session's boot points to it."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from engine import state, detect

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def sh(cwd, *cmd):
    return subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, env=dict(os.environ, **ENV), check=True).stdout.strip()


class WipSnapshot(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.remote = self.base / "remote.git"
        sh(self.base, "git", "init", "-q", "--bare", str(self.remote))
        self.a = self.base / "a"
        self.a.mkdir()
        sh(self.a, "git", "init", "-q", "-b", "main")
        sh(self.a, "git", "remote", "add", "origin", str(self.remote))
        (self.a / ".brain").mkdir()
        (self.a / ".brain" / "project.json").write_text(json.dumps({
            "contract": 1, "project": {"id": "p", "title": "P", "created": "2026-12-05"}, "family": "software",
            "stage": "build", "commands": {}, "gates": [], "release": {"rule": "main-on-green", "branch": "main"}}))
        (self.a / "app.py").write_text("print('v1')\n")
        sh(self.a, "git", "add", "-A")
        sh(self.a, "git", "commit", "-qm", "v1")
        sh(self.a, "git", "push", "-q", "origin", "main")
        self.old = {k: os.environ.get(k) for k in ("CLAUDE_CODE_SESSION_ID", "BRAIN_SESSION_ID")}
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        os.environ.update(ENV)

    def tearDown(self):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()

    def test_uncommitted_and_unreleased_work_reaches_a_fresh_clone(self):
        os.environ["BRAIN_SESSION_ID"] = "session-one"
        sh(self.a, "git", "commit", "-qm", "unreleased", "--allow-empty")  # ahead of origin/main, not released
        (self.a / "app.py").write_text("print('v2, half done')\n")         # uncommitted
        (self.a / "new_module.py").write_text("x = 1\n")                    # untracked
        head_before = sh(self.a, "git", "rev-parse", "HEAD")
        status_before = sh(self.a, "git", "status", "--porcelain")
        note = state.push_bookkeeping(self.a)
        self.assertIn("snapshot", note)
        # nothing about the real work tree changed
        self.assertEqual(sh(self.a, "git", "rev-parse", "HEAD"), head_before)
        self.assertEqual(sh(self.a, "git", "status", "--porcelain"), status_before)
        # main on the remote is untouched: only a green release may move it
        self.assertNotIn("v2", sh(self.base, "git", "--git-dir", str(self.remote), "show", "main:app.py"))
        # a new container: fresh clone, another session
        b = self.base / "b"
        sh(self.base, "git", "clone", "-q", str(self.remote), str(b))
        os.environ["BRAIN_SESSION_ID"] = "session-two"
        snaps = state.wip_snapshots(b)
        self.assertEqual(len(snaps), 1)
        self.assertIn("brain/wip/session-one", snaps[0])
        ref = snaps[0].split(" ")[0]
        sh(b, "git", "checkout", ref, "--", ".")
        self.assertIn("half done", (b / "app.py").read_text())
        self.assertTrue((b / "new_module.py").is_file())
        lines = detect.session_start_lines(Path("."), b)
        self.assertTrue(any("unsaved work from an earlier session" in l for l in lines))

    def test_committed_but_unreleased_work_on_main_is_saved(self):
        os.environ["BRAIN_SESSION_ID"] = "session-one"
        (self.a / "app.py").write_text("print('v2 committed, gate still red')\n")
        sh(self.a, "git", "commit", "-qam", "v2")
        note = state.push_bookkeeping(self.a)
        self.assertIn("not pushed: this is the release branch", note)
        self.assertIn("snapshot", note)
        b = self.base / "b"
        sh(self.base, "git", "clone", "-q", str(self.remote), str(b))
        os.environ["BRAIN_SESSION_ID"] = "session-two"
        ref = state.wip_snapshots(b)[0].split(" ")[0]
        self.assertIn("gate still red", sh(b, "git", "show", f"{ref}:app.py"))

    def test_a_second_checkpoint_is_a_fast_forward_and_nothing_to_save_is_quiet(self):
        os.environ["BRAIN_SESSION_ID"] = "session-one"
        (self.a / "app.py").write_text("print('step 1')\n")
        self.assertIn("snapshot", state.snapshot_to_wip(self.a))
        (self.a / "app.py").write_text("print('step 2')\n")
        self.assertIn("snapshot", state.snapshot_to_wip(self.a))  # a plain push: it would fail if not a fast-forward
        sh(self.a, "git", "checkout", "--", "app.py")
        self.assertEqual(state.snapshot_to_wip(self.a), "")
        # once the work is committed and in HEAD, the snapshot is no longer reported
        b = self.base / "b"
        sh(self.base, "git", "clone", "-q", str(self.remote), str(b))
        os.environ["BRAIN_SESSION_ID"] = "session-two"
        self.assertEqual(len(state.wip_snapshots(b)), 1)


if __name__ == "__main__":
    unittest.main()
