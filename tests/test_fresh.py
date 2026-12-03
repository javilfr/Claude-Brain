"""Boot freshness (is this checkout where the work is?) and the context
meter, on throwaway git repositories with a local bare remote."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from engine import fresh

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "PATH": "/usr/bin:/bin:/usr/local/bin"}


def git(cwd, *args, date=None):
    env = dict(ENV)
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def state(project, updated):
    (project / ".brain").mkdir(exist_ok=True)
    (project / ".brain" / "STATE.md").write_text(f"# State\nupdated: {updated}\nstage: BUILD\n")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        t = Path(self.tmp.name)
        self.remote = t / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remote)], check=True, env=ENV)
        self.a = t / "a"
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.a)], check=True, env=ENV)
        git(self.a, "remote", "add", "origin", str(self.remote))
        state(self.a, "2026-11-20T10:00:00Z")
        (self.a / "app.txt").write_text("one\n")
        git(self.a, "add", "-A")
        git(self.a, "commit", "-q", "-m", "start", date="2026-11-20T10:00:00Z")
        git(self.a, "push", "-q", "-u", "origin", "main")

    def clone(self, name="b"):
        b = Path(self.tmp.name) / name
        subprocess.run(["git", "clone", "-q", str(self.remote), str(b)], check=True, env=ENV)
        return b


class FreshnessTest(Base):
    def test_current_checkout_says_nothing(self):
        self.assertEqual(fresh.lines(self.a), [])

    def test_no_git_no_remote_never_raises(self):
        plain = Path(self.tmp.name) / "plain"
        plain.mkdir()
        self.assertEqual(fresh.lines(plain), [])
        lone = Path(self.tmp.name) / "lone"
        subprocess.run(["git", "init", "-q", "-b", "main", str(lone)], check=True, env=ENV)
        self.assertEqual(fresh.lines(lone), [])

    def test_behind_the_remote_is_said_with_the_command(self):
        b = self.clone()
        (self.a / "app.txt").write_text("two\n")
        git(self.a, "commit", "-q", "-am", "more", date="2026-11-20T11:00:00Z")
        git(self.a, "push", "-q")
        out = fresh.lines(b)
        self.assertEqual(len(out), 1)
        self.assertIn("1 commit(s) behind origin/main", out[0])
        self.assertIn("git merge --ff-only origin/main", out[0])
        self.assertEqual(fresh.lines(b, fetch=False)[:1], out[:1])  # already fetched: same answer offline

    def test_a_shallow_single_branch_clone_still_sees_a_newer_branch(self):
        # Verification 2026-12-03: a cloud chat's clone fetched only FETCH_HEAD, so the integration branch was never seen.
        b = Path(self.tmp.name) / "shallow"
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--single-branch", "--branch", "main",
                        "file://" + str(self.remote), str(b)], check=True, env=ENV)
        git(self.a, "checkout", "-q", "-b", "integration")
        state(self.a, "2026-11-21T10:00:00Z")
        git(self.a, "add", "-A")
        git(self.a, "commit", "-q", "-m", "integration work", date="2026-11-21T10:00:00Z")
        git(self.a, "push", "-q", "-u", "origin", "integration")
        (b / ".brain").mkdir(exist_ok=True)
        (b / ".brain" / "streams.json").write_text('{"integration": "integration", "streams": []}')
        out = " ".join(fresh.lines(b))
        self.assertIn("integration", out)
        self.assertEqual(git(b, "rev-parse", "--verify", "-q", "refs/remotes/origin/integration"),
                         git(self.a, "rev-parse", "integration"))

    def test_newer_checkpoint_on_the_integration_branch_is_said(self):
        git(self.a, "checkout", "-q", "-b", "integration")
        state(self.a, "2026-11-27T09:00:00Z")
        (self.a / ".brain" / "streams.json").write_text(json.dumps({"integration": "integration"}))
        git(self.a, "add", "-A")
        git(self.a, "commit", "-q", "-m", "checkpoint", date="2026-11-27T09:00:00Z")
        git(self.a, "push", "-q", "-u", "origin", "integration")
        b = self.clone()                                   # lands on main, six days behind the work
        (b / ".brain" / "streams.json").write_text(json.dumps({"integration": "integration"}))
        out = fresh.lines(b)
        self.assertEqual(len(out), 1)
        self.assertIn("integrated on integration", out[0])
        self.assertIn("git fetch origin integration && git checkout integration", out[0])
        (b / ".brain" / "streams.json").unlink()
        git(b, "checkout", "-q", "integration")
        self.assertEqual(fresh.lines(b), [])               # on it: nothing to say

    def test_without_a_register_the_newest_known_branch_is_named(self):
        git(self.a, "checkout", "-q", "-b", "claude/work")
        state(self.a, "2026-11-27T09:00:00Z")
        git(self.a, "commit", "-q", "-am", "checkpoint", date="2026-11-27T09:00:00Z")
        git(self.a, "push", "-q", "-u", "origin", "claude/work")
        b = self.clone()                                   # the default branch, left behind
        out = fresh.lines(b)
        self.assertEqual(len(out), 1)
        self.assertIn("branch claude/work holds a newer checkpoint", out[0])
        self.assertEqual(fresh.lines(self.a), [])          # the branch with the newest state is quiet

    def test_checkpoint_older_than_the_work_is_said(self):
        (self.a / "app.txt").write_text("three\n")
        git(self.a, "commit", "-q", "-am", "work", date="2026-11-26T10:00:00Z")
        out = fresh.lines(self.a, fetch=False)
        self.assertTrue(any("6 day(s) older than the newest work commit" in l for l in out), out)

    def test_bookkeeping_commits_do_not_count_as_work(self):
        (self.a / "STATUS.md").write_text("status\n")
        git(self.a, "add", "-A")
        git(self.a, "commit", "-q", "-m", "status", date="2026-11-30T10:00:00Z")
        self.assertFalse(any("older than the newest work" in l for l in fresh.lines(self.a, fetch=False)))


class ContextTest(unittest.TestCase):
    def transcript(self, rows):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = Path(d.name) / "s.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return p

    def turn(self, fresh_in, write, read, model="claude-opus-5-5"):
        return {"type": "assistant", "message": {"model": model, "usage": {
            "input_tokens": fresh_in, "cache_creation_input_tokens": write, "cache_read_input_tokens": read,
            "output_tokens": 50}}}

    def test_context_is_what_the_last_turn_sent_in(self):
        p = self.transcript([self.turn(10, 1000, 0), {"type": "user", "message": {"content": "hi"}},
                             self.turn(20, 500, 250_000), self.turn(0, 0, 0, model="<synthetic>")])
        self.assertEqual(fresh.context_tokens(p), 250_520)

    def test_missing_transcript_is_zero(self):
        self.assertEqual(fresh.context_tokens(None), 0)
        self.assertEqual(fresh.context_tokens("/nonexistent/x.jsonl"), 0)

    def test_line_only_past_the_mark_and_prices_the_reread(self):
        from unittest import mock
        small = self.transcript([self.turn(10, 0, 50_000)])
        big = self.transcript([self.turn(10, 0, 300_000)])
        with mock.patch("engine.common.transcript_paths", return_value=(small, [])):
            self.assertEqual(fresh.context_line("s"), "")
        with mock.patch("engine.common.transcript_paths", return_value=(big, [])):
            line = fresh.context_line("s")
        self.assertIn("context: 300K tokens", line)
        self.assertIn("$0.06", line)   # 300,010 tokens at $0.20 per million re-read
        self.assertIn("hand over", line)


if __name__ == "__main__":
    unittest.main()
