"""`brain stream`: the registry refuses collisions, and the board finds lost or
doubled work from real git repositories (no hand-kept index)."""
import argparse
import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from engine import common as c
from engine import streams as st

T0 = "2026-12-01T10:00:00Z"


def g(cwd, *a, when=T0):
    env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, check=True, env=env)


class StreamCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.proj = self.d / "proj"
        self.brain = self.d / "brain"
        (self.brain / "stats" / "ledger").mkdir(parents=True)
        (self.proj / ".brain").mkdir(parents=True)
        (self.proj / ".brain" / "project.json").write_text('{"contract": 1}')
        g(self.d, "init", "-q", "-b", "main", str(self.proj))
        g(self.proj, "config", "user.email", "t@example.invalid")
        g(self.proj, "config", "user.name", "t")
        self.write("README.md", "x\n")
        self.commit("base")
        g(self.proj, "branch", "integ")
        self.env = mock.patch.dict(os.environ, {"BRAIN_PROJECT": "none", "BRAIN_NOW": "2026-12-01T12:00:00Z"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def write(self, rel, text):
        p = self.proj / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def commit(self, msg, when=T0, paths=("-A",)):
        g(self.proj, "add", *paths)
        g(self.proj, "commit", "-qm", msg, when=when)

    def run_cmd(self, func, **kw):
        ns = argparse.Namespace(project=str(self.proj), brain_root=str(self.brain), **kw)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = func(ns)
        return code, buf.getvalue()

    def init(self, cap=None, integration="integ", force=False):
        return self.run_cmd(st.cmd_init, integration=integration, cap=cap, force=force)

    def add(self, sid, branch, owns, **kw):
        base = dict(id=sid, title=f"stream {sid}", branch=branch, owns=owns, session=None, model=None, effort=None, wake=None)
        base.update(kw)
        return self.run_cmd(st.cmd_add, **base)

    def board(self, check=True, as_json=False):
        return self.run_cmd(st.cmd_board, check=check, fetch=False, json=as_json)

    def on_branch(self, branch, files, msg, when=T0, start="integ"):
        """Commit files on branch (created from start when new), then return to main."""
        exists = subprocess.run(["git", "-C", str(self.proj), "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], capture_output=True).returncode == 0
        g(self.proj, "checkout", "-q", branch) if exists else g(self.proj, "checkout", "-q", "-b", branch, start)
        for rel, text in files.items():
            self.write(rel, text)
        self.commit(msg, when=when, paths=("--", *files))
        g(self.proj, "checkout", "-q", "main")


class RegistryTest(StreamCase):
    def test_add_refuses_overlap_duplicate_and_over_cap_and_cap_raises_it(self):
        self.assertEqual(self.init(cap=2)[0], 0)
        code, out = self.add("A", "claude/a", ["src/a/", "tests/a/"])
        self.assertEqual(code, 0, out)
        self.assertTrue((self.proj / ".brain/streams/A.md").is_file())
        brief = (self.proj / ".brain/streams/A.md").read_text()
        for head in ("# A: stream A", "## Goal", "## Owns", "## Rules", "## Items", "## Progress", "## For the lead"):
            self.assertIn(head, brief)
        self.assertIn("Merge the integration branch integ", brief)
        code, out = self.add("B", "claude/b", ["src/a/x/"])
        self.assertEqual(code, 1)
        self.assertIn("stream A", out)
        self.assertEqual(self.add("B", "claude/b", ["src/ab"])[0], 0)  # src/a and src/ab do not overlap
        self.assertIn("already open", self.add("A", "claude/a2", ["docs/"])[1])
        self.assertIn("already belongs", self.add("C", "claude/b", ["docs/"])[1])
        code, out = self.add("C", "claude/c", ["docs/"])
        self.assertEqual(code, 1)
        self.assertIn("brain stream cap", out)
        code, out = self.run_cmd(st.cmd_cap, n=3)
        self.assertEqual(code, 0)
        self.assertIn("2 -> 3", out)
        self.assertEqual(self.add("C", "claude/c", ["docs/"])[0], 0)
        self.assertEqual([s["id"] for s in st.open_streams(self.proj)], ["A", "B", "C"])
        # set re-checks owns
        self.assertEqual(self.run_cmd(st.cmd_set, id="C", owns=["src/a/y"], session=None, wake=None, model=None, effort=None)[0], 1)
        self.assertEqual(self.run_cmd(st.cmd_set, id="C", owns=None, session="s1", wake=None, model=None, effort=None)[0], 0)
        self.assertEqual(st.load(self.proj)["streams"][2]["session"], "s1")

    def test_cost_line_needs_five_ledger_rows(self):
        self.init()
        rows = [{"models": {"m": {"cost": float(i)}}} for i in range(1, 6)]
        c.write_jsonl(self.brain / "stats/ledger/2026-12.jsonl", rows[:4])
        self.assertNotIn("per chat", self.add("A", "claude/a", ["a/"])[1])
        c.write_jsonl(self.brain / "stats/ledger/2026-12.jsonl", rows)
        out = self.add("B", "claude/b", ["b/"])[1]
        self.assertIn("about $3.00 per chat so far (median of 5", out)

    def test_init_refuses_to_rename_integration(self):
        self.init()
        code, out = self.init(integration="other")
        self.assertEqual(code, 1)
        self.assertIn("--force", out)
        self.assertEqual(st.load(self.proj)["integration"], "integ")
        self.assertEqual(self.init(integration="other", force=True)[0], 0)
        self.assertEqual(st.load(self.proj)["integration"], "other")

    def test_owner(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.assertIn("A (claude/a)", self.run_cmd(st.cmd_owner, path="src/a/x.py")[1])
        self.assertIn("the lead", self.run_cmd(st.cmd_owner, path="src/ab/x.py")[1])

    def test_boot_line_with_and_without_registry(self):
        self.assertEqual(st.boot_line(self.proj), "")
        self.assertEqual(st.boot_line(None), "")
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "A accepted: item one")
        line = st.boot_line(self.proj)
        self.assertTrue(line.startswith("streams: 1 open of 4 on integ"), line)
        self.assertIn("1 with accepted work waiting", line)


class BoardTest(StreamCase):
    def test_waiting_outside_overlap_and_check(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.add("B", "claude/b", ["src/b/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "A accepted: item one")
        self.on_branch("claude/b", {"src/b/g.py": "1\n"}, "WIP (not accepted)")
        self.assertEqual(self.board()[0], 1)  # A has accepted work waiting
        data = st.board(self.proj)
        a, b = data["streams"]
        self.assertEqual((a["ahead"], len(a["waiting"]), a["outside"], a["overlap"]), (1, 1, [], {}))
        self.assertEqual((b["ahead"], b["waiting"]), (1, []))
        self.assertIn("merge A's accepted work", data["next"])
        # merge A: the board is clean
        g(self.proj, "checkout", "-q", "integ")
        g(self.proj, "merge", "-q", "--no-edit", "claude/a")
        g(self.proj, "checkout", "-q", "main")
        code, out = self.board()
        self.assertEqual(code, 0, out)
        self.assertIn("behind 1", out)  # B is behind integ by A's commit
        # B breaks ownership and overlaps A's next change
        self.on_branch("claude/b", {"src/shared.py": "b\n"}, "B: shared")
        self.on_branch("claude/a", {"src/shared.py": "a\n", ".brain/streams/A.md": "x\n"}, "A: shared")
        data = st.board(self.proj)
        a, b = data["streams"]
        self.assertEqual(a["outside"], ["src/shared.py"])  # bookkeeping not counted
        self.assertEqual(b["overlap"], {"A": ["src/shared.py"]})
        self.assertIn("outside its paths", data["next"])
        code, out = self.board()
        self.assertEqual(code, 1)
        self.assertIn("outside 1: src/shared.py", out)
        self.assertIn("overlap with A", out)
        board_md = (self.proj / ".brain/streams/BOARD.md").read_text()
        self.assertTrue(board_md.startswith("Generated by `brain stream board`"))
        code, out = self.board(as_json=True)
        self.assertEqual(json.loads(out)["streams"][0]["id"], "A")
        self.assertEqual(self.run_cmd(st.cmd_board, check=False, fetch=False, json=False)[0], 0)

    def test_stale_progress_and_unanswered_request(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        brief = (self.proj / ".brain/streams/A.md").read_text()
        brief = brief.replace("## Progress\n\n", "## Progress\n\n- 2026-11-30T08:00:00Z item one: ready\n")
        brief = brief.replace("## For the lead\n\n", "## For the lead\n\n- [x] to lead: old answered\n- [ ] to B: please export foo\n- [ ] to lead: second\n")
        self.on_branch("claude/a", {".brain/streams/A.md": brief, "src/a/f.py": "1\n"}, "WIP (not accepted)", when="2026-12-01T09:00:00Z")
        v = st.board(self.proj)["streams"][0]
        self.assertIn("since the last Progress", v["stale"])
        self.assertEqual(v["requests"], ["to B: please export foo", "to lead: second"])
        code, out = self.board()
        self.assertEqual(code, 0)  # stale and requests are reported, not failed
        self.assertIn("requests 2, oldest: to B: please export foo", out)
        self.assertIn("answer A's request", out)
        # a fresh Progress line clears it
        fresh = brief.replace("- 2026-11-30T08:00:00Z item one: ready\n", "- 2026-11-30T08:00:00Z item one: ready\n- 2026-12-01T09:30:00Z item two: ready\n")
        self.on_branch("claude/a", {".brain/streams/A.md": fresh}, "WIP (not accepted)", when="2026-12-01T10:00:00Z")
        self.assertEqual(st.board(self.proj)["streams"][0]["stale"], "")
        # an old tip is stale while open
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-03T12:00:00Z"}):
            self.assertIn("no commit for", st.board(self.proj)["streams"][0]["stale"])

    def test_missing_branch_is_reported_not_raised(self):
        self.init()
        self.add("A", "claude/never", ["src/a/"])
        code, out = self.board()
        self.assertEqual(code, 1)
        self.assertIn("A claude/never: branch not found", out)
        self.assertIn("1 branch not found", st.boot_line(self.proj))

    def test_prefers_origin_when_it_exists(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "WIP (not accepted)")
        remote = self.d / "remote.git"
        g(self.d, "init", "-q", "--bare", str(remote))
        g(self.proj, "remote", "add", "origin", str(remote))
        g(self.proj, "push", "-q", "origin", "integ", "claude/a")
        self.on_branch("claude/a", {"src/a/f.py": "2\n"}, "A accepted: local only")
        v = st.board(self.proj)["streams"][0]
        self.assertEqual(v["ref"], "refs/remotes/origin/claude/a")
        self.assertEqual(v["waiting"], [])  # not pushed, so not yet visible to the lead
        code, out = self.run_cmd(st.cmd_board, check=False, fetch=True, json=False)
        self.assertEqual(code, 0, out)

    def test_patches_waiting_are_listed(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "WIP (not accepted)")
        self.write(".brain/streams/patches/A-1-readme.patch", "x")
        self.assertEqual(st.board(self.proj)["streams"][0]["patches"], ["A-1-readme.patch"])
        self.assertIn("patches 1", self.board()[1])


class CloseAndPatchTest(StreamCase):
    def test_close_refuses_with_waiting_work(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "A accepted: item one")
        code, out = self.run_cmd(st.cmd_close, id="A", superseded_by=None, force=False)
        self.assertEqual(code, 1)
        self.assertIn("A accepted: item one", out)
        self.assertEqual(len(st.open_streams(self.proj)), 1)
        code, out = self.run_cmd(st.cmd_close, id="A", superseded_by="A2", force=True)
        self.assertEqual(code, 0)
        self.assertEqual(st.open_streams(self.proj), [])
        rec = st.load(self.proj)["streams"][0]
        self.assertEqual((rec["status"], rec["superseded_by"]), ("closed", "A2"))
        self.assertTrue(rec["closed"])

    def test_patch_apply_moves_the_file_and_a_failing_patch_stays(self):
        self.init()
        g(self.proj, "checkout", "-q", "-b", "work")
        self.write("README.md", "x\ny\n")
        good = subprocess.run(["git", "-C", str(self.proj), "diff"], capture_output=True, text=True).stdout
        g(self.proj, "checkout", "-q", "--", "README.md")
        pdir = self.proj / ".brain/streams/patches"
        pdir.mkdir(parents=True)
        (pdir / "A-1-readme.patch").write_text(good)
        (pdir / "A-2-bad.patch").write_text(good.replace("+y", "+z").replace(" x", " nope"))
        code, out = self.run_cmd(st.cmd_patch, file=None, apply=False, refuse=None)
        self.assertIn("2 patch(es) waiting", out)
        code, out = self.run_cmd(st.cmd_patch, file="A-1-readme.patch", apply=True, refuse=None)
        self.assertEqual(code, 0, out)
        self.assertTrue((pdir / "applied/A-1-readme.patch").is_file())
        self.assertFalse((pdir / "A-1-readme.patch").exists())
        self.assertEqual((self.proj / "README.md").read_text(), "x\ny\n")
        code, out = self.run_cmd(st.cmd_patch, file=".brain/streams/patches/A-2-bad.patch", apply=True, refuse=None)
        self.assertEqual(code, 1)
        self.assertIn("left in place", out)
        self.assertTrue((pdir / "A-2-bad.patch").is_file())
        code, out = self.run_cmd(st.cmd_patch, file="A-2-bad.patch", apply=False, refuse="does not apply")
        self.assertEqual(code, 0)
        self.assertTrue((pdir / "refused/A-2-bad.patch").is_file())
        self.assertIn("does not apply", (pdir / "refused/A-2-bad.txt").read_text())


class PathTest(unittest.TestCase):
    def test_overlap_on_components(self):
        self.assertFalse(st.overlaps("src/a", "src/ab"))
        self.assertTrue(st.overlaps("src/a/", "src/a/x/"))
        self.assertTrue(st.overlaps("./src/a", "src/a"))
        self.assertTrue(st.under("src/a/x.py", ["src/a/"]))
        self.assertFalse(st.under("src/ab/x.py", ["src/a"]))


if __name__ == "__main__":
    unittest.main()
