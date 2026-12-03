"""Tests for gates on a clean copy of one commit and releasing that commit.

Why: an hour-long gate in the checkout everyone edits gave false reds and
froze merging. These tests use real temporary git repositories (and a local
bare repository as origin) to prove the copy is clean, carried build products
are borrowed and never harmed, the copy is always removed, and a release can
ship exactly the commit that passed.
"""
import argparse
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import common as c, contract, gate  # noqa: E402


def sh(cwd, *args):
    return subprocess.run(args, cwd=str(cwd), capture_output=True, text=True)


def commit_all(path: Path, msg="c"):
    sh(path, "git", "add", "-A")
    sh(path, "git", "commit", "-q", "-m", msg)


def head(path: Path) -> str:
    return sh(path, "git", "rev-parse", "HEAD").stdout.strip()


class CleanCopyTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self._tmp.name)
        self._env = dict(os.environ)
        os.environ["BRAIN_PROJECT"] = "none"
        p = self.ws / "proj"
        p.mkdir()
        for args in (("init", "-q", "-b", "work"), ("config", "user.email", "t@example.invalid"),
                     ("config", "user.name", "t"), ("config", "commit.gpgsign", "false")):
            sh(p, "git", *args)
        (p / "README.md").write_text("# x\n")
        contract.init(p, "Proj", "software")
        (p / ".gitignore").write_text("build/\n")
        (p / "build").mkdir()
        (p / "build" / "data.txt").write_text("big product\n")
        (p / "app.txt").write_text("good\n")
        self.p = p

    def tearDown(self):
        sh(self.p, "git", "worktree", "prune")
        os.environ.clear()
        os.environ.update(self._env)
        self._tmp.cleanup()

    def set_gate(self, command: str, **extra):
        m = c.load_manifest(self.p)
        m["gates"] = [{"id": "checks", "kind": "command", "command": command}]
        m["release"] = {"rule": "main-on-green", "branch": "main", "live_url": ""}
        m.update(extra)
        c.write_json(self.p / ".brain" / "project.json", m)
        commit_all(self.p, "gate")

    def gate_args(self, **kw):
        base = dict(project=str(self.p), id=None, all=False, list=False, worktree=True, commit=None, keep=False)
        base.update(kw)
        return argparse.Namespace(**base)

    def release_args(self, **kw):
        base = dict(project=str(self.p), push=True, run_gates=False, check_live=False, live_wait=0,
                    worktree=False, commit=None)
        base.update(kw)
        return argparse.Namespace(**base)

    def run_cmd(self, fn, args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = fn(args)
        return code, buf.getvalue()

    def worktrees(self) -> int:
        return len([l for l in sh(self.p, "git", "worktree", "list", "--porcelain").stdout.splitlines()
                    if l.startswith("worktree ")])

    def test_clean_copy_passes_despite_a_breaking_edit_here_and_records_the_commit(self):
        self.set_gate('test "$(cat app.txt)" = good')
        (self.p / "app.txt").write_text("broken by a helper\n")  # uncommitted
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args(worktree=False))
        self.assertEqual(code, 1, out)  # in this checkout the edit breaks it
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args())
        self.assertEqual(code, 0, out)
        self.assertIn(f"ran on a clean copy of {head(self.p)[:7]}; work in this checkout did not affect it", out)
        row = c.read_jsonl(gate.gates_path(self.p))[-1]
        self.assertEqual((row["commit"], row["dirty"], row["worktree"], row["exit"]), (head(self.p), False, True, 0))
        self.assertTrue((self.p / row["log"]).is_file())  # the log stays in the project
        self.assertEqual(self.worktrees(), 1)

    def test_carried_ignored_folder_is_visible_and_survives(self):
        self.set_gate("test -f build/data.txt", gate_carry=["build", "missing/dir"])
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args())
        self.assertEqual(code, 0, out)
        self.assertIn("carry paths not found in the project (gate ran without them): missing/dir", out)
        self.assertEqual((self.p / "build" / "data.txt").read_text(), "big product\n")
        self.assertFalse((self.p / "build").is_symlink())
        # without the carry the gate cannot see the ignored folder
        m = c.load_manifest(self.p)
        m.pop("gate_carry")
        c.write_json(self.p / ".brain" / "project.json", m)
        commit_all(self.p, "no carry")
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args())[0], 1)

    def test_a_gates_own_carry_adds_to_the_common_one(self):
        (self.p / "cache").mkdir()
        m = c.load_manifest(self.p)
        m["gate_carry"] = ["build"]
        m["gates"] = [{"id": "a", "kind": "command", "command": "true", "carry": ["cache"]},
                      {"id": "b", "kind": "command", "command": "true"}]
        self.assertEqual(gate.carry_paths(m), ["build", "cache"])
        self.assertEqual(gate.carry_paths(m, "b"), ["build"])

    def test_the_copy_is_removed_after_a_pass_and_after_a_failure(self):
        self.set_gate("test -f build/data.txt", gate_carry=["build"])
        worst, _, info = gate.run_on_clean_copy(self.p)
        self.assertEqual(worst, 0)
        self.assertFalse(Path(info["path"]).parent.exists())
        self.assertEqual(self.worktrees(), 1)
        self.set_gate("exit 3", gate_carry=["build"])
        worst, results, info = gate.run_on_clean_copy(self.p)
        self.assertEqual((worst, results[0]["exit"]), (3, 3))
        self.assertFalse(Path(info["path"]).parent.exists())
        self.assertEqual(self.worktrees(), 1)
        self.assertTrue((self.p / "build" / "data.txt").is_file())

    def test_bookkeeping_commit_keeps_a_clean_copy_green_and_work_does_not(self):
        self.set_gate("true")
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args())[0], 0)
        self.assertTrue(gate.green_at_head(self.p)[0])
        commit_all(self.p, "log")  # the gate log only
        self.assertTrue(gate.green_at_head(self.p)[0])
        (self.p / "feature.txt").write_text("new work")
        commit_all(self.p, "work")
        ok, why = gate.green_at_head(self.p)
        self.assertFalse(ok)
        self.assertIn("work has changed", " ".join(why))

    def test_release_commit_ships_exactly_the_commit_that_passed(self):
        remote = self.ws / "remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(remote))
        sh(self.p, "git", "remote", "add", "origin", str(remote))
        self.set_gate('test "$(cat app.txt)" = good')
        passed = head(self.p)
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args())[0], 0)
        # work goes on: a new commit and an uncommitted edit
        (self.p / "app.txt").write_text("later work\n")
        commit_all(self.p, "later")
        later = head(self.p)
        (self.p / "scratch.txt").write_text("uncommitted\n")
        code, out = self.run_cmd(gate.cmd_release, self.release_args())
        self.assertEqual(code, 1, out)  # HEAD itself is not releasable
        code, out = self.run_cmd(gate.cmd_release, self.release_args(commit=later))
        self.assertEqual(code, 1, out)  # green is judged against that commit
        self.assertIn("no recorded green gate", out)
        code, out = self.run_cmd(gate.cmd_release, self.release_args(commit=passed[:10]))
        self.assertEqual(code, 0, out)
        self.assertEqual(sh(remote, "git", "rev-parse", "main").stdout.strip(), passed)
        self.assertEqual(c.read_jsonl(self.p / ".brain" / "log" / "releases.jsonl")[-1]["commit"], passed)
        # a commit outside this branch's history is refused
        sh(self.p, "git", "stash", "-u", "-q")
        sh(self.p, "git", "checkout", "-q", "-b", "side", passed)
        (self.p / "side.txt").write_text("s")
        commit_all(self.p, "side")
        side = head(self.p)
        sh(self.p, "git", "checkout", "-q", "work")
        code, out = self.run_cmd(gate.cmd_release, self.release_args(commit=side, run_gates=True))
        self.assertEqual(code, 1, out)
        self.assertIn("not in this branch's history", out)
        self.assertEqual(sh(remote, "git", "rev-parse", "main").stdout.strip(), passed)

    def test_release_run_gates_with_commit_gates_it_on_a_clean_copy(self):
        remote = self.ws / "remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(remote))
        sh(self.p, "git", "remote", "add", "origin", str(remote))
        self.set_gate('test "$(cat app.txt)" = good')
        target = head(self.p)
        (self.p / "app.txt").write_text("broken, uncommitted\n")
        code, out = self.run_cmd(gate.cmd_release, self.release_args(commit=target, run_gates=True, push=False))
        self.assertEqual(code, 0, out)
        self.assertIn(f"ready to release {target[:7]}", out)
        self.assertIn("ran on a clean copy", out)
        self.assertTrue(c.read_jsonl(gate.gates_path(self.p))[-1]["worktree"])
        self.assertEqual(self.worktrees(), 1)

    def test_keep_leaves_the_copy_and_excludes_the_carry_links(self):
        self.set_gate("test -f build/data.txt", gate_carry=["build"])
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args(keep=True))
        self.assertEqual(code, 0, out)
        self.assertIn("kept the copy at", out)
        w = Path(out.split("kept the copy at ")[1].split(" (")[0])
        try:
            self.assertTrue((w / "build").is_symlink())
            ex = sh(w, "git", "rev-parse", "--git-path", "info/exclude").stdout.strip()
            ex = Path(ex) if Path(ex).is_absolute() else w / ex
            self.assertIn("/build", ex.read_text().splitlines())
            sh(w, "git", "add", "-A")  # what a careless helper would do
            self.assertNotIn("build", sh(w, "git", "diff", "--cached", "--name-only").stdout)
            self.assertEqual(head(w), head(self.p))  # nothing was committed
        finally:
            gate.drop_worktree(self.p, w.parent, w, ["build"])
        self.assertTrue((self.p / "build" / "data.txt").is_file())

    def test_list_prints_one_line_per_gate(self):
        m = c.load_manifest(self.p)
        m["gate_carry"] = ["build"]
        m["gates"] = [{"id": "unit", "kind": "command", "command": "true", "timeout": 90, "carry": ["cache"]},
                      {"id": "look", "kind": "manual"}]
        c.write_json(self.p / ".brain" / "project.json", m)
        commit_all(self.p, "gates")
        gate.run_gates(self.p, "unit")
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args(list=True, worktree=False))
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 2, out)
        self.assertIn("unit · command · timeout 90s · carry: build, cache · last: exit 0 on " + head(self.p)[:7], lines[0])
        self.assertIn("look · manual · timeout default · carry: build · last: never run", lines[1])

    def test_unknown_commit_is_reported(self):
        self.set_gate("true")
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args(commit="nope"))
        self.assertEqual(code, 1)
        self.assertIn("no commit named", out)


class ReviewFindingsTest(CleanCopyTest):
    """Defects the review of 2026-12-03 reproduced in the gate and release code."""

    def test_a_passed_commit_can_be_released_after_a_later_run_on_other_work(self):
        self.set_gate("test ! -f broken")
        good = head(self.p)
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args())[0], 0)
        (self.p / "broken").write_text("x")
        commit_all(self.p, "wip")
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args(worktree=False))[0], 1)  # the later work is red
        ok, why = gate.green_at(self.p, good)
        self.assertTrue(ok, why)
        ok, why = gate.green_at(self.p, None)
        self.assertFalse(ok)
        self.assertIn("last exited 1", why[0])

    def add_remote(self) -> Path:
        remote = self.ws / "remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(remote))
        sh(self.p, "git", "remote", "add", "origin", str(remote))
        return remote

    def test_an_unknown_release_rule_pushes_nothing(self):
        remote = self.add_remote()
        self.set_gate("true")
        m = c.load_manifest(self.p)
        m["release"]["rule"] = "whenever"
        c.write_json(self.p / ".brain" / "project.json", m)
        commit_all(self.p, "rule")
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args(worktree=False))[0], 0)
        code, out = self.run_cmd(gate.cmd_release, self.release_args())
        self.assertEqual(code, 1, out)
        self.assertIn("not a rule this command knows", out)
        self.assertEqual(sh(remote, "git", "rev-parse", "--verify", "-q", "refs/heads/main").stdout.strip(), "")

    def test_releasing_the_same_commit_twice_says_so_and_logs_once(self):
        self.add_remote()
        self.set_gate("true")
        self.assertEqual(self.run_cmd(gate.cmd_gate, self.gate_args(worktree=False))[0], 0)
        code, out = self.run_cmd(gate.cmd_release, self.release_args())
        self.assertEqual(code, 0, out)
        log = self.p / ".brain" / "log" / "releases.jsonl"
        rows = len(c.read_jsonl(log))
        code, out = self.run_cmd(gate.cmd_release, self.release_args())
        self.assertEqual(code, 0, out)
        self.assertIn("already released", out)
        self.assertEqual(len(c.read_jsonl(log)), rows)

    def test_a_gate_run_does_not_touch_the_projects_exclude_file_and_prune_cleans_a_kept_copy(self):
        self.set_gate("true", gate_carry=["fixtures"])
        (self.p / "fixtures").mkdir()  # not ignored and not committed: real files git must keep showing
        (self.p / "fixtures" / "one").write_text("1")
        exclude = self.p / ".git" / "info" / "exclude"
        before = exclude.read_text() if exclude.exists() else ""
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args())
        self.assertEqual(code, 0, out)
        self.assertEqual(exclude.read_text() if exclude.exists() else "", before)
        self.assertIn("?? fixtures/", sh(self.p, "git", "status", "--short", "fixtures").stdout)
        self.assertIn("carried folders are shared with this checkout", out)
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args(keep=True))
        self.assertIn("/fixtures", exclude.read_text())
        self.assertEqual(self.worktrees(), 2)
        code, out = self.run_cmd(gate.cmd_gate, self.gate_args(prune=True))
        self.assertIn("removed 1 kept clean copy", out)
        self.assertEqual(self.worktrees(), 1)
        self.assertNotIn("/fixtures", exclude.read_text())
        self.assertTrue((self.p / "fixtures" / "one").is_file())  # the carried folder itself is never removed

    def test_a_timeout_kills_everything_the_command_started_and_names_the_right_setting(self):
        import time
        mark = self.ws / "still-running"
        r = gate.run_filtered(f"(sleep 2; touch {mark}) & sleep 30", self.p, self.p, timeout=0.5,
                              longer='raise "timeout" of gate checks in .brain/project.json to allow longer')
        self.assertEqual(r["exit"], 124)
        time.sleep(2.5)
        self.assertFalse(mark.exists())  # the background child died with its group
        self.assertIn(".brain/project.json", Path(r["log"]).read_text())


if __name__ == "__main__":
    unittest.main()
