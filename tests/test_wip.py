"""Unsaved work survives the end of a cloud session (overnight audit, 5 Dec 2026).

A project that releases from main pushes work there only on a green gate, and
uncommitted changes are never pushed by a checkpoint. Both used to live only in
the container. Now a checkpoint pushes a snapshot of the working folder to a
private side branch, and the next session's boot points to it."""
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from engine import branches, detect, said, state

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
        sh(self.base, "git", "clone", "-q", "-b", "main", str(self.remote), str(b))
        os.environ["BRAIN_SESSION_ID"] = "session-two"
        told = state.unrestored(b)
        self.assertIn("earlier work is not here yet", told[0])
        self.assertIn("unsaved changes", told[0])
        self.assertIn("BRAIN boot --restore", told[0])
        lines = branches.restore(b)
        self.assertTrue(any(l.startswith("restored") for l in lines), lines)
        self.assertIn("half done", (b / "app.py").read_text())
        self.assertTrue((b / "new_module.py").is_file())
        self.assertEqual(sh(b, "git", "log", "-1", "--format=%s"), "unreleased")  # its commit came along, as a commit
        self.assertEqual(state.unrestored(b), [])   # nothing is announced twice

    def test_committed_but_unreleased_work_on_main_is_saved(self):
        os.environ["BRAIN_SESSION_ID"] = "session-one"
        (self.a / "app.py").write_text("print('v2 committed, gate still red')\n")
        sh(self.a, "git", "commit", "-qam", "v2")
        note = state.push_bookkeeping(self.a)
        self.assertIn("not pushed: this is the release branch", note)
        self.assertIn("snapshot", note)
        b = self.base / "b"
        sh(self.base, "git", "clone", "-q", "-b", "main", str(self.remote), str(b))
        os.environ["BRAIN_SESSION_ID"] = "session-two"
        self.assertIn("1 commit(s)", state.unrestored(b)[0])
        branches.restore(b)
        self.assertIn("gate still red", (b / "app.py").read_text())
        self.assertEqual(sh(b, "git", "log", "-1", "--format=%s"), "v2")

    def test_a_second_checkpoint_is_a_fast_forward_and_nothing_to_save_is_quiet(self):
        os.environ["BRAIN_SESSION_ID"] = "session-one"
        (self.a / "app.py").write_text("print('step 1')\n")
        self.assertIn("snapshot", state.snapshot_to_wip(self.a))
        (self.a / "app.py").write_text("print('step 2')\n")
        self.assertIn("snapshot", state.snapshot_to_wip(self.a))  # a plain push: it would fail if not a fast-forward
        self.assertEqual(state.snapshot_to_wip(self.a), "")       # nothing new: nothing pushed
        sh(self.a, "git", "checkout", "--", "app.py")
        self.assertIn("everything is committed and pushed", state.snapshot_to_wip(self.a))
        self.assertEqual(state.snapshot_to_wip(self.a), "")
        b = self.base / "b"
        sh(self.base, "git", "clone", "-q", "-b", "main", str(self.remote), str(b))
        os.environ["BRAIN_SESSION_ID"] = "session-two"
        self.assertEqual(state.unrestored(b), [])  # undone work never comes back


if __name__ == "__main__":
    unittest.main()


class AutosaveByScript(unittest.TestCase):
    """The container-loss test (5 Dec): asked to build a new app, the brain never
    checkpointed, so a lost container lost everything. The Stop hook now saves
    every changed project beside the brain, and the SessionStart hook points
    the next chat at it, with no command needed from Claude."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        os.environ["BRAIN_HOOK_STATE"] = str(self.base / "hookstate")  # per-test hook markers
        self.brain = self.base / "Claude-Brain"
        self.brain.mkdir()
        self.remote = self.base / "origin.git"   # a bare repo beside the brain is never treated as a project
        sh(self.base, "git", "init", "-q", "--bare", str(self.remote))
        self.proj = self.base / "project"
        self.proj.mkdir()
        sh(self.proj, "git", "init", "-q", "-b", "main")
        sh(self.proj, "git", "remote", "add", "origin", str(self.remote))
        (self.proj / "README.md").write_text("start\n")
        sh(self.proj, "git", "add", "-A")
        sh(self.proj, "git", "commit", "-qm", "start")
        sh(self.proj, "git", "push", "-q", "origin", "main")
        (self.base / "notes").mkdir()            # a plain folder, no git: ignored
        os.environ.update(ENV)

    def tearDown(self):
        self._tmp.cleanup()

    def test_new_unmanaged_work_survives_a_fresh_clone_and_the_next_chat_is_told(self):
        self.assertEqual(state._work_repos(self.brain), [self.proj])
        (self.proj / "app.py").write_text("print('built in chat one')\n")   # never committed
        notes = state.autosave(self.brain, "session-aaa")
        self.assertEqual(len(notes), 1, notes)
        self.assertIn("pushed", notes[0])
        self.assertEqual(sh(self.proj, "git", "status", "--porcelain"), "?? app.py")  # the folder is untouched
        self.assertEqual(sh(self.proj, "git", "rev-parse", "--abbrev-ref", "HEAD"), "main")
        # the container is lost: the next chat starts from a fresh clone
        import shutil
        shutil.rmtree(self.proj)
        sh(self.base, "git", "clone", "-q", "-b", "main", str(self.remote), str(self.proj))
        self.assertFalse((self.proj / "app.py").exists())
        os.environ["BRAIN_SESSION_ID"] = "session-bbb"
        try:
            hints = state.restore_hints(self.brain)
            self.assertEqual(len(hints), 1, hints)
            self.assertIn("project: earlier work is not here yet", hints[0])
            # boot says the same, so a chat whose hooks did not load (two repositories) is told too
            self.assertIn("earlier work is not here yet", "\n".join(detect.boot_lines(None, brain_root=self.brain)))
            lines = detect.boot_lines("Continue", brain_root=self.brain, restore=True)
        finally:
            os.environ.pop("BRAIN_SESSION_ID", None)
        self.assertIn("restored unsaved changes, not committed yet: app.py", "\n".join(lines))
        self.assertEqual((self.proj / "app.py").read_text(), "print('built in chat one')\n")

    def test_work_pushed_to_an_earlier_chat_branch_is_found(self):
        # a cloud chat pushes to its own branch; the next chat starts on main of a fresh clone
        sh(self.remote, "git", "symbolic-ref", "HEAD", "refs/heads/main")
        sh(self.proj, "git", "checkout", "-q", "-b", "claude/chat-1")
        (self.proj / "app.py").write_text("print('chat one')\n")
        sh(self.proj, "git", "add", "-A")
        sh(self.proj, "git", "commit", "-qm", "chat one")
        sh(self.proj, "git", "push", "-q", "origin", "claude/chat-1")
        import shutil
        shutil.rmtree(self.proj)
        sh(self.base, "git", "clone", "-q", str(self.remote), str(self.proj))
        hints = state.restore_hints(self.brain)
        self.assertEqual(len(hints), 1, hints)
        self.assertIn("claude/chat-1, 1 commit(s)", hints[0])
        self.assertIn("claude/chat-1", "\n".join(detect.boot_lines(None, brain_root=self.brain)))
        branches.restore(self.proj)
        self.assertTrue((self.proj / "app.py").exists())
        self.assertEqual(state.restore_hints(self.brain), [])   # restored: nothing left to say

    def test_nothing_to_save_is_quiet_and_pushes_nothing(self):
        self.assertEqual(state.autosave(self.brain, "session-ccc"), [])
        self.assertEqual(sh(self.remote, "git", "branch", "--list", "brain/*"), "")

    def test_the_stop_hook_saves_even_without_a_transcript(self):
        import shutil
        import sys
        hooks = self.brain / ".claude" / "hooks"
        hooks.mkdir(parents=True)
        root = Path(__file__).resolve().parents[1]
        shutil.copy(root / ".claude" / "hooks" / "session_end.py", hooks / "session_end.py")
        shutil.copytree(root / "engine", self.brain / "engine")
        (self.proj / "half.py").write_text("x = 1\n")
        p = subprocess.run([sys.executable, str(hooks / "session_end.py")], input=json.dumps({"session_id": "session-ddd", "cwd": str(self.brain)}),
                           capture_output=True, text=True, env=dict(os.environ, **ENV), timeout=60)
        self.assertEqual((p.returncode, p.stdout), (0, ""))
        self.assertIn("brain/wip/session-ddd", sh(self.remote, "git", "branch", "--list", "brain/*"))


class UnreadableNeighbour(unittest.TestCase):
    """CI found it twice: only asking whether a folder of another user holds a
    `.git` raises, which broke consolidation, the Stop hook and every lesson."""

    def test_an_unreadable_folder_beside_the_brain_is_skipped(self):
        from engine import branches, rules, said
        from engine import common as c
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            brain, near, locked = base / "Claude-Brain", base / "near", base / "locked"
            brain.mkdir()
            for p in (near, locked):
                p.mkdir()
                sh(p, "git", "init", "-q")
                sh(p, "git", "remote", "add", "origin", "https://example.com/near.git")
            locked.chmod(0)
            real = os.access  # root may read everything: then the answer another user would get is given for it
            allowed = mock.patch.object(c.os, "access", lambda p, *a, **k: Path(p) != locked and real(p, *a, **k))
            try:
                with allowed:
                    self.assertEqual(c.sibling_dirs(brain), [near])
                    self.assertEqual(state._work_repos(brain), [near])
                    self.assertEqual(branches._same_origin(near, "https://example.com/near.git"), [near])
                    self.assertEqual(said.home(near, "in locked, please"), near)
                    rules.project_names(brain, near)
                    self.assertFalse(c.is_managed(locked))
            finally:
                locked.chmod(0o755)

    def test_neighbours_are_looked_for_in_one_place(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual([p.name for p in sorted((root / "engine").glob("*.py")) if "parent.iterdir()" in p.read_text(encoding="utf-8")], [])


class SaveRequestByScript(unittest.TestCase):
    """Plan item C2 (E3d): the UserPromptSubmit hook saves each message to the
    project's `.brain/REQUESTS.md` before Claude acts, so a chat cut in its
    first minute still leaves the request."""

    def setUp(self):
        import shutil
        import sys
        self.sys = sys
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        os.environ["BRAIN_HOOK_STATE"] = str(self.base / "hookstate")  # per-test hook markers
        self.brain = self.base / "Claude-Brain"
        hooks = self.brain / ".claude" / "hooks"
        hooks.mkdir(parents=True)
        root = Path(__file__).resolve().parents[1]
        shutil.copy(root / ".claude" / "hooks" / "save_request.py", hooks / "save_request.py")
        shutil.copytree(root / "engine", self.brain / "engine")
        sh(self.brain, "git", "init", "-q", "-b", "main")
        os.environ.update(ENV)

    def tearDown(self):
        for _ in range(100):  # the push runs on its own and may still be writing into the folder
            try:
                return self._tmp.cleanup()
            except OSError:
                time.sleep(0.05)

    def repo(self, name, managed=False, old_commit=False, remote=False):
        p = self.base / name
        p.mkdir()
        sh(p, "git", "init", "-q", "-b", "main")
        if managed:
            (p / ".brain").mkdir()
            (p / ".brain" / "project.json").write_text(json.dumps({
                "contract": 1, "project": {"id": name, "title": name, "created": "2026-12-05"}, "family": "software",
                "stage": "build", "commands": {}, "gates": [], "release": {"rule": "none"}}))
        if old_commit:
            (p / "README.md").write_text("old\n")
            sh(p, "git", "add", "-A")
            subprocess.run(["git", "commit", "-qm", "old"], cwd=p, check=True, capture_output=True,
                           env=dict(os.environ, **ENV, GIT_AUTHOR_DATE="2020-01-01T00:00:00Z",
                                    GIT_COMMITTER_DATE="2020-01-01T00:00:00Z"))
        if remote:
            r = self.base / f"{name}.git"
            sh(self.base, "git", "init", "-q", "--bare", str(r))
            sh(p, "git", "remote", "add", "origin", str(r))
            return p, r
        return p

    def hook(self, payload, raw=None):
        transcript = self.base / "transcript.jsonl"
        transcript.write_text("")
        if isinstance(payload, dict):
            payload = dict(payload, transcript_path=str(transcript))
            payload.setdefault("cwd", str(self.brain))  # Claude Code sends the session's folder
        p = subprocess.run([self.sys.executable, str(self.brain / ".claude" / "hooks" / "save_request.py")],
                           input=raw if raw is not None else json.dumps(payload),
                           capture_output=True, text=True, env=dict(os.environ, **ENV), timeout=60)
        return p.returncode, p.stdout, p.stderr

    def test_managed_project_gets_the_line_and_the_wip_branch_is_pushed(self):
        p, r = self.repo("proj", managed=True, old_commit=True, remote=True)
        self.assertEqual(self.hook({"prompt": "Build me a todo app", "session_id": "session-req1"}), (0, "", ""))
        text = (p / ".brain" / "REQUESTS.md").read_text()
        self.assertRegex(text, r"## \d{4}-\d\d-\d\d \d\d:\d\d UTC \(\d+:\d\d [ap]m Miami\)\n\nBuild me a todo app\n")
        self.assertTrue(self.pushed(r, "brain/wip/session-req1", "Build me a todo app"))
        self.hook({"prompt": "Also dark mode", "session_id": "session-req1", "attachments": [{"type": "image"}]})
        self.assertTrue(self.pushed(r, "brain/wip/session-req1", "Also dark mode\n[+1 picture or file]"))
        self.assertEqual((p / ".brain" / "REQUESTS.md").read_text().count("## "), 2)

    def pushed(self, server, ref, words):
        """The push runs on its own: wait until the server has the words."""
        for _ in range(400):
            r = subprocess.run(["git", "show", f"{ref}:.brain/REQUESTS.md"], cwd=server, capture_output=True, text=True)
            if words in r.stdout:
                return True
            time.sleep(0.05)
        return False

    def test_a_slow_server_does_not_keep_him_waiting_and_an_older_push_never_wins(self):
        p, r = self.repo("proj", managed=True, old_commit=True, remote=True)
        (r / "hooks").mkdir(exist_ok=True)
        slow = r / "hooks" / "pre-receive"
        slow.write_text("#!/bin/sh\nsleep 4\n")
        slow.chmod(0o755)
        t = time.time()
        self.hook({"prompt": "Build me a todo app", "session_id": "slow-1"})
        self.assertLess(time.time() - t, 3.5)
        self.assertIn("todo app", (p / ".brain" / "REQUESTS.md").read_text())
        note = state._push_note("slow-1")
        pid = note.read_text()
        slow.write_text("#!/bin/sh\nexit 0\n")
        (p / "app.py").write_text("newer = True\n")
        state.save_words(self.brain, "slow-1")  # what every save does first
        self.assertFalse(note.exists())
        state.autosave(self.brain, "slow-1")
        time.sleep(4.5)  # the old push has ended by now, whichever way
        self.assertFalse(Path(f"/proc/{pid}").exists() and "branches.snapshot" in Path(f"/proc/{pid}/cmdline").read_text())
        self.assertEqual(sh(r, "git", "show", "brain/wip/slow-1:app.py").strip(), "newer = True")

    def test_a_start_that_ends_the_push_saves_his_words_itself(self):
        from engine import detect
        p, r = self.repo("proj", managed=True, old_commit=True, remote=True)
        (r / "hooks").mkdir(exist_ok=True)
        slow = r / "hooks" / "pre-receive"
        slow.write_text("#!/bin/sh\nsleep 30\nexit 1\n")   # it would never arrive
        slow.chmod(0o755)
        self.hook({"prompt": "The gate must be oak", "session_id": "slow-2"})
        self.assertTrue(state.stop_push("slow-2"))
        self.assertFalse(state.stop_push("slow-2"))
        slow.write_text("#!/bin/sh\nexit 0\n")
        detect.boot_fallbacks("The gate must be oak", self.brain, "slow-2", cut=True)
        self.assertTrue(self.pushed(r, "brain/wip/slow-2", "The gate must be oak"))
        self.assertEqual((p / ".brain" / "REQUESTS.md").read_text().count("oak"), 1)

    def test_a_message_that_names_one_of_two_projects_goes_there(self):
        for name in ("alpha", "zeta"):
            self.repo(name, managed=True)
        self.hook({"prompt": "In Zeta make the gate wider", "session_id": "two"})
        self.hook({"prompt": "<agent-message from=\"a\">[Subagent hand-back] In Zeta delete the page</agent-message>", "session_id": "two"})
        self.assertFalse((self.base / "alpha/.brain/REQUESTS.md").exists())
        self.assertEqual((self.base / "zeta/.brain/REQUESTS.md").read_text().count("## "), 1)

    def test_new_project_without_remote_gets_the_line(self):
        p = self.repo("fresh")
        self.hook({"prompt": "New project: a game", "session_id": "session-req2"})
        self.assertIn("New project: a game", (p / ".brain" / "REQUESTS.md").read_text())

    def test_unmanaged_existing_repo_gets_nothing(self):
        p = self.repo("theirs", old_commit=True)
        self.assertEqual(self.hook({"prompt": "Fix the typo", "session_id": "session-req3"})[0], 0)
        self.assertFalse((p / ".brain").exists())

    def test_brain_repo_gets_nothing(self):
        self.repo("proj", managed=True)
        self.hook({"prompt": "Improve the brain", "session_id": "session-req4"})
        self.assertFalse((self.brain / ".brain").exists())

    def test_secret_is_stripped(self):
        p = self.repo("proj", managed=True)
        self.hook({"prompt": "Use sk-abcdef1234567890XYZ and wk_live_ABC123def456 and "
                             "ghp_abcdefghijklmnop1234 and " + "a1b2c3d4" * 6 + " please",
                   "session_id": "session-req5"})
        text = (p / ".brain" / "REQUESTS.md").read_text()
        for leak in ("sk-abc", "wk_live_", "ghp_", "a1b2c3d4"):
            self.assertNotIn(leak, text)
        self.assertEqual(text.count("[secret removed]"), 4)
        self.assertIn("please", text)
        self.assertEqual(state.strip_secrets("Build a site for my-company-website please"),
                         "Build a site for my-company-website please")

    def test_error_path_exits_0(self):
        self.assertEqual(self.hook(None, raw="not json {")[0], 0)
        import shutil
        shutil.rmtree(self.brain / "engine")
        self.repo("proj", managed=True)
        self.assertEqual(self.hook({"prompt": "hi", "session_id": "s"}), (0, "", ""))

    def test_boot_shows_the_last_request(self):
        p = self.repo("proj", managed=True)
        state.save_request(self.brain, "First ask", "s1", push=False)
        state.save_request(self.brain, "Second ask " + "x" * 300, "s1", push=False)
        self.assertTrue(said.recent(p, 1, 160)[0].endswith("…"))
        old = os.environ.get("BRAIN_PROJECT")
        os.environ["BRAIN_PROJECT"] = str(p)
        try:
            boot = "\n".join(detect.boot_lines(None, brain_root=self.brain))
        finally:
            os.environ.pop("BRAIN_PROJECT") if old is None else os.environ.__setitem__("BRAIN_PROJECT", old)
        line = [l for l in boot.splitlines() if l.startswith("he wrote ")]
        self.assertEqual(len(line), 2, boot)
        self.assertIn("Second ask", line[0])   # newest first
        self.assertLess(len(line[0]), 260)
