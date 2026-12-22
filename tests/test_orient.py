"""Boot's continue block (W14, ORIENT_COST.md).

A long project's next chat used to spend its first turns rediscovering where
the work stood: which feature is next, did the checks pass, which files were
touched. Boot brings the main chat's work in (tests/test_branches.py) and
prints that in one block, read from the checked-out files only, and `brain
check` records each check once so the next chat need not run it again."""
import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from engine import branches, detect, orient

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def sh(cwd, *cmd):
    return subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, env=dict(os.environ, **ENV), check=True).stdout.strip()


FEATURES = [
    {"id": "R1", "description": "people list", "check": "node tests/r1.js", "passes": True},
    {"id": "R2", "description": "chores handed out in turn", "check": "node tests/r2.js", "passes": False},
    {"id": "R3", "description": "done passes the chore on", "check": "node tests/r3.js", "passes": False},
]


class ContinueBlock(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.ws = self.base / "ws"      # the session's folder: the brain and the project, nothing else
        self.other = self.base / "other"  # earlier containers live elsewhere
        self.other.mkdir()
        self.brain = self.ws / "Claude-Brain"
        self.brain.mkdir(parents=True)
        (self.brain / "memory").mkdir()
        self.remote = self.base / "origin.git"
        sh(self.base, "git", "init", "-q", "--bare", "-b", "main", str(self.remote))
        seed = self.other / "seed"
        seed.mkdir()
        sh(seed, "git", "init", "-q", "-b", "main")
        (seed / "README.md").write_text("chores\n")
        sh(seed, "git", "add", "-A")
        sh(seed, "git", "commit", "-qm", "start")
        sh(seed, "git", "remote", "add", "origin", str(self.remote))
        sh(seed, "git", "push", "-q", "origin", "main")
        self.old = {k: os.environ.get(k) for k in ("BRAIN_PROJECT", "CLAUDE_CODE_SESSION_ID", "BRAIN_SESSION_ID", *ENV)}
        os.environ.pop("BRAIN_PROJECT", None)
        os.environ.update(ENV)
        self.cwd = os.getcwd()
        os.chdir(self.base)

    def tearDown(self):
        os.chdir(self.cwd)
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()

    def chat_one(self, smoke_exit=0):
        """Chat 1: builds R1 on branch claude/chat-1, records a passing check, pushes."""
        a = self.other / "chat1"
        sh(self.base, "git", "clone", "-q", str(self.remote), str(a))
        sh(a, "git", "checkout", "-q", "-b", "claude/chat-1")
        (a / ".brain").mkdir()
        (a / ".brain" / "features.json").write_text(json.dumps(FEATURES, indent=2))
        (a / ".brain" / "PROGRESS.md").write_text("# Progress\n\n- chat 1: R1 built and checked; next R2\n")
        (a / "app.js").write_text("// people\n")
        (a / "index.html").write_text("<ul id=members></ul>\n")
        sh(a, "git", "add", "-A")
        sh(a, "git", "commit", "-qm", "R1 people list")
        r = {"exit": smoke_exit, "seconds": 1.0, "shown": ["3 passed"]}
        orient.record_check(a, "smoke", "node tests/all.js", r)
        sh(a, "git", "push", "-q", "-u", "origin", "claude/chat-1")
        return a

    def chat_two_clone(self):
        """A new container: a fresh clone beside the brain, on its own branch."""
        b = self.ws / "project"
        sh(self.base, "git", "clone", "-q", str(self.remote), str(b))
        sh(b, "git", "checkout", "-q", "-b", "claude/chat-2")
        return b

    def block(self, project):
        return "\n".join(l for _, l in orient.orient_lines(project))

    def test_block_names_next_feature_check_and_files_once_the_work_is_here(self):
        self.chat_one()
        b = self.chat_two_clone()
        self.assertEqual(self.block(b), "")  # another branch's list is never shown as this project's
        branches.restore(b)
        blob = self.block(b)
        self.assertIn("1/3 pass", blob)
        self.assertIn("next failing: R2 chores handed out in turn", blob)
        self.assertIn("check: node tests/r2.js", blob)
        self.assertIn("then R3", blob)
        self.assertIn("last check: smoke `node tests/all.js` PASS", blob)
        self.assertIn("= the code you start from; no need to re-run it", blob)
        self.assertIn("app.js", blob)
        self.assertIn("index.html", blob)
        self.assertIn("progress: - chat 1: R1 built and checked; next R2", blob)
        self.assertIn("working tree: clean on claude/chat-2", blob)

    def test_boot_without_restore_names_the_one_command_that_brings_the_work_in(self):
        self.chat_one()
        self.chat_two_clone()
        lines = detect.boot_lines("Continue", self.brain)
        blob = "\n".join(lines)
        self.assertLessEqual(len(blob.encode()), 3000)
        self.assertEqual(sum("claude/chat-1" in l for l in lines), 1, blob)
        self.assertIn("earlier work is not here yet: claude/chat-1", lines[1] + lines[2])
        self.assertIn("BRAIN boot --restore", blob)
        self.assertNotIn("next failing", blob)

    def test_failed_or_stale_check_is_said(self):
        a = self.chat_one(smoke_exit=1)
        b = self.chat_two_clone()
        branches.restore(b)
        self.assertIn("FAIL (exit 1)", self.block(b))
        self.assertIn("fix this first", self.block(b))
        (a / "app.js").write_text("// people, changed after the check\n")
        sh(a, "git", "commit", "-qam", "change after check")
        sh(a, "git", "push", "-q", "origin", "claude/chat-1")
        branches.restore(b)
        self.assertIn("1 file(s) changed since, re-run it once", self.block(b))

    def test_a_green_gate_on_this_code_is_the_last_check(self):
        # Poker: the release had run the whole check on this very code, and the next chat was told of an older one.
        a = self.chat_one()
        gates = [{"id": i, "kind": "command", "command": f"node {i}.js"} for i in ("check", "web")]
        (a / ".brain/project.json").write_text(json.dumps({"contract": 1, "gates": gates}))
        (a / "app.js").write_text("// people, later\n")
        sh(a, "git", "add", "-A")
        sh(a, "git", "commit", "-qm", "later")
        row = lambda gate, at, code=0: {"at": at, "gate": gate, "command": f"node {gate}.js", "exit": code, "seconds": 432.0, "commit": sh(a, "git", "rev-parse", "HEAD"), "dirty": False}
        log = a / ".brain/log/gates.jsonl"
        log.parent.mkdir()
        log.write_text(json.dumps(row("check", "2026-12-22T06:59:00Z")) + "\n")
        said = self.block(a)
        self.assertIn("last check: smoke `node tests/all.js` PASS", said)
        self.assertIn("1 file(s) changed since, re-run it once; gate web has never run", said.replace("2 file(s)", "1 file(s)"))
        with log.open("a") as f:
            f.write(json.dumps(row("web", "2026-12-22T07:09:00Z")) + "\n")
        self.assertIn("last check: check, web green at 2026-12-22T07:09 on the code you start from; no need to re-run it", self.block(a))
        with log.open("a") as f:
            f.write(json.dumps(row("web", "2026-12-22T07:19:00Z", 1)) + "\n")
        self.assertIn("gate web failed (exit 1) on this code", self.block(a))

    def test_nothing_to_continue_prints_nothing(self):
        b = self.chat_two_clone()
        self.assertEqual(orient.orient_lines(b), [])

    def test_brain_check_records_result_and_sets_the_feature_flag(self):
        a = self.chat_one()
        (a / "ok.sh").write_text("exit 0\n")
        sh(a, "git", "add", "ok.sh")
        sh(a, "git", "commit", "-qm", "check script")

        class A:
            id = "R2"
            project = str(a)
            tail = 6
            timeout = 30
            no_commit = False
            cmd = ["--", "sh ok.sh"]
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(orient.cmd_check(A()), 0)
        self.assertIn("R2 passes = true", out.getvalue())
        feats = json.loads((a / ".brain" / "features.json").read_text())
        self.assertTrue(next(f for f in feats if f["id"] == "R2")["passes"])
        rows = orient.parse_checks((a / ".brain" / "checks.jsonl").read_text())
        self.assertEqual(rows[-1]["id"], "R2")
        self.assertEqual(rows[-1]["exit"], 0)
        self.assertEqual(sh(a, "git", "status", "--porcelain"), "")  # recorded and committed
        A.id, A.cmd = "R3", ["--", "exit 3"]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(orient.cmd_check(A()), 3)
        feats = json.loads((a / ".brain" / "features.json").read_text())
        self.assertFalse(next(f for f in feats if f["id"] == "R3")["passes"])
        self.assertIn("next failing: R3", self.block(a))

    def test_boot_restore_merges_the_earlier_chat_and_lists_files_in_one_call(self):
        self.chat_one()
        b = self.chat_two_clone()
        lines = detect.boot_lines("Continue", self.brain, restore=True)
        blob = "\n".join(lines)
        self.assertIn("restored: claude/chat-1, 2 commit(s)", blob)
        self.assertIn("mode: continue", lines[0])
        self.assertTrue((b / "app.js").is_file())
        self.assertIn("files (lines): README.md(1) app.js(1) index.html(1)", blob)
        self.assertIn("next failing: R2", blob)
        self.assertLessEqual(len(blob.encode()), 3000)
        # A second boot has nothing left to restore.
        self.assertNotIn("restored:", "\n".join(detect.boot_lines("Continue", self.brain, restore=True)))

    def test_restore_refuses_a_dirty_tree_and_aborts_a_conflict(self):
        self.chat_one()
        b = self.chat_two_clone()
        (b / "README.md").write_text("local edit\n")
        got = branches.restore(b)
        self.assertIn("not restored: README.md changed here and not committed", got[-1])
        self.assertFalse((b / "app.js").exists())
        sh(b, "git", "commit", "-qam", "conflicting edit")
        a = self.other / "chat1"
        (a / "README.md").write_text("their edit\n")
        sh(a, "git", "commit", "-qam", "their edit")
        sh(a, "git", "push", "-q", "origin", "claude/chat-1")
        got = branches.restore(b)
        self.assertIn("NOT restored: claude/chat-1", got[-1])
        self.assertIn("README.md", got[-1])  # the file that conflicts is named
        self.assertEqual(sh(b, "git", "status", "--porcelain"), "")  # the merge was undone, nothing half-done

    def test_done_file_and_kept_checks_stand_in_when_there_is_no_features_file(self):
        b = self.chat_two_clone()
        (b / "DONE.md").write_text("R1: done\nR2: done\nR3: done\nR4: not done\n")
        (b / "tests").mkdir()
        (b / "tests" / "browser-check.js").write_text("// check\n")
        sh(b, "git", "add", "-A")
        sh(b, "git", "commit", "-qm", "work")
        blob = self.block(b)
        self.assertIn("DONE.md: 3 done (R1-R3), not done: R4", blob)
        self.assertIn("kept checks: tests/browser-check.js", blob)
        self.assertIn("working tree: clean on claude/chat-2", blob)
        self.assertNotIn("no .brain/features.json", blob)

    def test_browser_check_line_names_node_path_when_needed(self):
        b = self.chat_two_clone()
        (b / "index.html").write_text("<p>hi</p>\n")
        sh(b, "git", "add", "-A")
        sh(b, "git", "commit", "-qm", "page")
        real = orient.playwright_dir
        try:
            orient.playwright_dir = lambda: "/opt/x/node_modules"
            self.assertIn("browser check: `NODE_PATH=/opt/x/node_modules node <script>`", orient.check_tools(b))
            orient.playwright_dir = lambda: ""
            self.assertIn("browser check: `node <script>`", orient.check_tools(b))
            orient.playwright_dir = lambda: None
            self.assertNotIn("browser check", orient.check_tools(b))
        finally:
            orient.playwright_dir = real

    def test_restore_goes_ahead_over_new_untracked_files(self):
        self.chat_one()
        b = self.chat_two_clone()
        (b / ".brain").mkdir()
        (b / ".brain" / "REQUESTS.md").write_text("# Requests\n\ncontact page\n")
        got = branches.restore(b)
        self.assertIn("restored: claude/chat-1", got[0])
        self.assertTrue((b / "app.js").is_file())
        self.assertTrue((b / ".brain" / "REQUESTS.md").is_file())   # the chat's own note is kept

    def test_features_file_in_dict_form(self):
        self.assertEqual(len(orient.parse_features(json.dumps({"features": FEATURES}))), 3)
        self.assertEqual(orient.parse_features("not json"), [])


if __name__ == "__main__":
    unittest.main()
