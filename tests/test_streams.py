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
        self.assertIn("run the merge round", data["next"])
        self.assertIn("from A wait", data["next"])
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


class ReviewFindingsTest(StreamCase):
    """Defects an independent review and two end-to-end runs found on 2026-12-03; each test fails without its fix."""

    def patch_cmd(self, name=None, apply=False, refuse=None):
        return self.run_cmd(st.cmd_patch, file=name, apply=apply, refuse=refuse)

    def test_squashed_and_cherry_picked_work_is_not_waiting_and_the_stream_closes(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.add("B", "claude/b", ["src/b/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "A accepted: one")
        self.on_branch("claude/a", {"src/a/g.py": "2\n"}, "A accepted: two")
        self.on_branch("claude/b", {"src/b/f.py": "1\n"}, "B accepted: one")
        g(self.proj, "checkout", "-q", "integ")
        g(self.proj, "merge", "-q", "--squash", "claude/a")
        g(self.proj, "commit", "-qm", "squash A")
        g(self.proj, "cherry-pick", "claude/b")
        g(self.proj, "checkout", "-q", "main")
        views = {v["id"]: v for v in st.board(self.proj)["streams"]}
        self.assertEqual(views["A"]["waiting"], [])
        self.assertEqual(views["B"]["waiting"], [])
        self.assertEqual(self.run_cmd(st.cmd_close, id="A", force=False, superseded_by=None)[0], 0)
        self.on_branch("claude/b", {"src/b/new.py": "3\n"}, "B accepted: two")  # new work still waits
        self.assertEqual(len(st.board(self.proj)["streams"][0]["waiting"]), 1)

    def test_a_name_with_an_accent_inside_owned_paths_is_not_outside(self):
        self.init()
        self.add("A", "claude/a", ["src/señal"])
        self.on_branch("claude/a", {"src/señal/canción.txt": "x\n"}, "A accepted: first")
        v = st.board(self.proj)["streams"][0]
        self.assertEqual(v["outside"], [])
        self.assertEqual(v["changed"], ["src/señal/canción.txt"])

    def test_a_conflicting_patch_changes_nothing(self):
        self.init()
        self.write("a.txt", "one\ntwo\nthree\n")
        self.commit("a")
        self.write("a.txt", "one\nSTREAM\nthree\n")
        diff = subprocess.run(["git", "-C", str(self.proj), "diff"], capture_output=True, text=True).stdout
        self.write("a.txt", "one\nLEAD\nthree\n")
        self.commit("lead edit")
        self.write(".brain/streams/patches/A-1-a.patch", diff)
        code, out = self.patch_cmd("A-1-a.patch", apply=True)
        self.assertEqual(code, 1)
        self.assertIn("nothing was changed", out)
        self.assertEqual((self.proj / "a.txt").read_text(), "one\nLEAD\nthree\n")
        status = subprocess.run(["git", "-C", str(self.proj), "status", "--porcelain", "a.txt"], capture_output=True, text=True).stdout
        self.assertEqual(status, "")

    def test_only_a_patch_file_in_the_patches_folder_can_be_moved(self):
        self.init()
        for name in ("README.md", str(self.proj / "README.md"), "../../README.md"):
            code, out = self.patch_cmd(name, refuse="oops")
            self.assertEqual(code, 1, out)
        self.assertTrue((self.proj / "README.md").is_file())

    def test_a_second_patch_of_the_same_name_does_not_replace_the_first(self):
        self.init()
        for text in ("FIRST\n", "SECOND\n"):
            self.write(".brain/streams/patches/A-3-x.patch", text)
            self.assertEqual(self.patch_cmd("A-3-x.patch", refuse="no")[0], 0)
        d = self.proj / ".brain/streams/patches/refused"
        self.assertEqual({(d / "A-3-x.patch").read_text(), (d / "A-3-x-2.patch").read_text()}, {"FIRST\n", "SECOND\n"})

    def test_a_patch_belongs_to_the_longest_matching_stream_and_becomes_the_next_line(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.add("A-2", "claude/a2", ["src/b/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "WIP (not accepted)")
        self.on_branch("claude/a2", {"src/b/f.py": "1\n"}, "WIP (not accepted)")
        self.write(".brain/streams/patches/A-2-1-thing.patch", "x\n")
        data = st.board(self.proj)
        views = {v["id"]: v for v in data["streams"]}
        self.assertEqual((views["A"]["patches"], views["A-2"]["patches"]), ([], ["A-2-1-thing.patch"]))
        self.assertIn("brain stream patch A-2-1-thing.patch --apply", data["next"])

    def test_a_patch_committed_on_the_streams_own_branch_reaches_the_lead_and_leaves_when_applied(self):
        self.init()
        self.add("P", "claude/p", ["srcp/"])
        g(self.proj, "checkout", "-q", "-b", "tmp", "integ")
        self.write("README.md", "x\ny\n")
        diff = subprocess.run(["git", "-C", str(self.proj), "diff"], capture_output=True, text=True).stdout
        g(self.proj, "checkout", "-q", "--", "README.md")
        g(self.proj, "checkout", "-q", "main")
        self.on_branch("claude/p", {".brain/streams/patches/P-1-readme.patch": diff}, "P sends a patch")
        self.assertEqual(st.board(self.proj)["streams"][0]["patches"], ["P-1-readme.patch"])
        self.assertIn("1 patch(es) waiting: P-1-readme.patch", self.patch_cmd()[1])
        code, out = self.patch_cmd("P-1-readme.patch", apply=True)
        self.assertEqual(code, 0, out)
        self.assertEqual((self.proj / "README.md").read_text(), "x\ny\n")
        self.assertIn("0 patch(es) waiting", self.patch_cmd()[1])  # the stream's branch still holds the file
        self.assertEqual(st.board(self.proj)["streams"][0]["patches"], [])

    def test_add_and_init_refuse_what_cannot_work(self):
        self.assertEqual(self.init(cap=0)[0], 1)
        self.init()
        self.assertEqual(self.add("E", "integ", ["docs/"])[0], 1)          # the integration branch itself
        self.assertEqual(self.add("Z", "claude/z", [""])[0], 1)            # would own the whole project
        self.assertEqual(self.add("Y", "claude/y", ["."])[0], 1)
        self.assertEqual(self.add("bad id", "claude/x", ["x/"])[0], 1)     # ids become file names
        self.assertEqual(self.add("../up", "claude/x", ["x/"])[0], 1)
        self.assertEqual(st.load(self.proj)["streams"], [])

    def test_the_brief_follows_the_registry(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        brief = self.proj / ".brain/streams/A.md"
        brief.write_text(brief.read_text().replace("## Progress\n", "## Progress\n\n- 2026-12-01T10:00:00Z item one done\n"))
        self.init(integration="trunk", force=True)
        self.run_cmd(st.cmd_set, id="A", owns=["src/a/", "docs/"], session=None, wake=None, model=None, effort=None)
        text = brief.read_text()
        self.assertIn("Merge the integration branch trunk", text)
        self.assertNotIn("integration branch integ", text)
        self.assertIn("- docs/", text)
        self.assertIn("item one done", text)                               # what the chat wrote stays
        self.run_cmd(st.cmd_close, id="A", force=True, superseded_by=None)
        code, out = self.add("A", "claude/a-new", ["src/a/"])
        self.assertIn("Work only on branch claude/a-new.", brief.read_text())
        self.assertNotIn("item one done", brief.read_text())
        self.assertTrue(list((self.proj / ".brain/streams/closed").glob("A*.md")))

    def test_a_stream_that_changes_the_gate_command_is_flagged(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.on_branch("claude/a", {".brain/project.json": '{"contract": 1, "gates": []}'}, "WIP (not accepted) loosen gate")
        self.assertEqual(st.board(self.proj)["streams"][0]["outside"], [".brain/project.json"])

    def test_merging_the_integration_branch_does_not_make_a_stream_stale(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        brief = "## Progress\n\n- 2026-12-01T08:00:00Z item one done\n"
        self.on_branch("claude/a", {"src/a/f.py": "1\n", ".brain/streams/A.md": brief}, "A accepted: one", when="2026-12-01T08:00:00Z")
        self.on_branch("integ", {"lead.txt": "x\n"}, "lead work", when="2026-12-01T11:00:00Z")
        g(self.proj, "checkout", "-q", "claude/a")
        g(self.proj, "merge", "-q", "--no-edit", "integ", when="2026-12-01T11:05:00Z")
        g(self.proj, "checkout", "-q", "main")
        self.assertEqual(st.board(self.proj)["streams"][0]["stale"], "")

    def test_an_unpushed_merge_by_the_lead_counts(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "A accepted: one")
        remote = self.d / "remote.git"
        g(self.d, "init", "-q", "--bare", str(remote))
        g(self.proj, "remote", "add", "origin", str(remote))
        g(self.proj, "push", "-q", "origin", "integ", "claude/a")
        g(self.proj, "checkout", "-q", "integ")
        g(self.proj, "merge", "-q", "--no-ff", "--no-edit", "claude/a")
        g(self.proj, "checkout", "-q", "main")
        self.assertEqual(st.board(self.proj)["streams"][0]["waiting"], [])

    def test_fetch_finds_a_branch_a_single_branch_clone_never_followed(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"])
        self.commit("registry")
        g(self.proj, "checkout", "-q", "integ")
        g(self.proj, "merge", "-q", "--ff-only", "main")
        g(self.proj, "checkout", "-q", "main")
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "A accepted: one")
        remote = self.d / "remote.git"
        g(self.d, "clone", "-q", "--bare", str(self.proj), str(remote))
        clone = self.d / "clone"
        g(self.d, "clone", "-q", "--depth", "1", "-b", "integ", f"file://{remote}", str(clone))
        self.assertFalse(st.board(clone)["streams"][0]["found"])
        self.assertIn("--fetch", st.board(clone)["next"])
        self.assertTrue(st.board(clone, fetch=True)["streams"][0]["found"])

    def test_two_chats_checkpoints_merge_without_conflict(self):
        code, out = self.init()
        self.assertIn(".gitattributes", out)
        for rel in ("STATUS.md", ".brain/STATE.md", ".brain/DECISIONS.md", "NEEDS_YOU.md"):
            self.write(rel, "base\n")
        self.commit("rules and records")
        g(self.proj, "checkout", "-q", "integ")
        g(self.proj, "merge", "-q", "--ff-only", "main")
        g(self.proj, "checkout", "-q", "-b", "claude/a", "integ")
        for rel in ("STATUS.md", ".brain/STATE.md"):
            self.write(rel, "stream A\n")
        self.write(".brain/DECISIONS.md", "base\n- D-1 (aaaa) from A\n")
        self.commit("A checkpoint")
        g(self.proj, "checkout", "-q", "integ")
        for rel in ("STATUS.md", ".brain/STATE.md"):
            self.write(rel, "lead\n")
        self.write(".brain/DECISIONS.md", "base\n- D-1 (bbbb) from the lead\n")
        self.commit("lead checkpoint")
        g(self.proj, "merge", "-q", "--no-edit", "claude/a")                # raises on a conflict
        self.assertEqual((self.proj / "STATUS.md").read_text(), "lead\n")  # this checkout's copy
        both = (self.proj / ".brain/DECISIONS.md").read_text()
        self.assertIn("from A", both)
        self.assertIn("from the lead", both)
        g(self.proj, "checkout", "-q", "main")

    def test_the_wake_up_is_shown_and_patches_on_the_integration_branch_are_listed(self):
        self.init()
        self.add("A", "claude/a", ["src/a/"], wake="trig_123 at 18:00")
        self.on_branch("claude/a", {"src/a/f.py": "1\n"}, "WIP (not accepted)")
        self.on_branch("integ", {".brain/streams/patches/A-1-x.patch": "x\n"}, "a patch arrives")
        code, out = self.board(check=False)
        self.assertIn("wake-up trig_123 at 18:00", out)
        self.assertIn("patches 1", out)


class PathTest(unittest.TestCase):
    def test_overlap_on_components(self):
        self.assertFalse(st.overlaps("src/a", "src/ab"))
        self.assertTrue(st.overlaps("src/a/", "src/a/x/"))
        self.assertTrue(st.overlaps("./src/a", "src/a"))
        self.assertTrue(st.under("src/a/x.py", ["src/a/"]))
        self.assertFalse(st.under("src/ab/x.py", ["src/a"]))


if __name__ == "__main__":
    unittest.main()


class ProgrammeTest(StreamCase):
    """Lead, builder chats and a coordinator: the default for a large project (owner, 2026-12-03)."""

    def three_builders(self):
        self.init()
        outs = [self.add(sid, f"s/{sid.lower()}", [f"src/{sid.lower()}/"]) for sid in ("A", "B", "C")]
        for sid in ("a", "b", "c"):
            g(self.proj, "branch", f"s/{sid}", "integ")
        return outs

    def coordinator(self, **kw):
        return self.add("CO", "s/co", [], role="coordinator", **kw)

    def test_the_third_builder_suggests_a_coordinator_and_it_does_not_use_the_cap(self):
        outs = self.three_builders()
        self.assertNotIn("no coordinator", outs[1][1])
        self.assertIn("3 builder chats and no coordinator", outs[2][1])
        self.assertEqual(self.add("D", "s/d", ["src/d/"])[0], 0)     # the fourth builder: the cap is 4
        code, out = self.coordinator()
        self.assertEqual(code, 0, out)
        self.assertIn("coordinator CO open", out)
        code, out = self.add("E", "s/e", ["src/e/"])
        self.assertEqual(code, 1)                                     # the cap counts builders only
        self.assertIn("4 streams are open and the cap is 4", out)
        code, out = self.add("CO2", "s/co2", [], role="coordinator")
        self.assertEqual(code, 1)
        self.assertIn("already open", out)

    def test_a_coordinator_owns_nothing_and_a_builder_must_own_something(self):
        self.init()
        code, out = self.add("CO", "s/co", ["src/"], role="coordinator")
        self.assertEqual(code, 1)
        self.assertIn("owns no path", out)
        code, out = self.add("A", "s/a", [])
        self.assertEqual(code, 1)
        self.assertIn("needs --owns", out)
        code, out = self.coordinator()
        self.assertEqual(code, 0)
        self.assertIn("fewer than 3 builder chats", out)
        brief = (self.proj / ".brain" / "streams" / "CO.md").read_text()
        self.assertIn("You build nothing", brief)
        self.assertIn("Read status from git", brief)
        self.assertNotIn("Change only the paths under Owns", brief)

    def test_a_coordinator_that_edits_product_files_is_flagged(self):
        self.three_builders()
        self.coordinator()
        self.on_branch("s/co", {"src/a/x.txt": "1\n", ".brain/streams/CO.md": "notes\n"}, "CO: tidy")
        code, out = self.board()
        self.assertEqual(code, 1)
        self.assertIn("CO changed src/a/x.txt outside its paths", out)
        self.assertIn("coordinator CO", out.splitlines()[0])
        self.assertIn("3 open of 4", out.splitlines()[0])

    def test_the_digest_says_what_the_lead_needs_and_nothing_else(self):
        self.three_builders()
        code, out = self.run_cmd(st.cmd_board, check=False, fetch=False, json=False, digest=True)
        self.assertEqual(code, 0)
        self.assertIn("nothing for the lead", out)
        self.on_branch("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1", when="2026-12-01T09:00:00Z")
        self.on_branch("s/b", {"src/b/y.txt": "1\n", "src/a/z.txt": "1\n"}, "WIP (not accepted)")
        code, out = self.run_cmd(st.cmd_board, check=False, fetch=False, json=False, digest=True)
        lines = out.strip().splitlines()
        self.assertLessEqual(len(lines), 6)
        self.assertIn("waits for a merge round: A (1); oldest waits 3h", out)
        self.assertIn("conflicts: B changed src/a/z.txt outside its paths", out)
        self.assertNotIn("nothing for the lead", out)

    def test_the_board_shows_the_lane_to_the_owner(self):
        self.three_builders()
        self.on_branch("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1", when="2026-12-01T06:00:00Z")
        c.append_jsonl(self.proj / ".brain" / "log" / "releases.jsonl", {"at": "2026-11-30T03:00:00Z", "commit": "abc"})
        code, out = self.board(check=False)
        self.assertIn("lane: 1 accepted item(s) wait to merge, oldest 6h; last release 33h ago", out)

    def test_a_new_chat_on_a_stream_gets_a_handoff_check(self):
        self.three_builders()
        code, out = self.run_cmd(st.cmd_set, id="A", owns=None, session="s-1", wake=None, model=None, effort=None)
        self.assertNotIn("handoff check", out)                        # the first chat of a stream is not a handoff
        self.on_branch("s/a", {"src/a/x.txt": "1\n"}, "WIP (not accepted)")
        code, out = self.run_cmd(st.cmd_set, id="A", owns=None, session="s-2", wake=None, model=None, effort=None)
        self.assertIn("handoff check: ", out)
        self.assertIn("no Progress line", out)
        self.assertIn("not accepted work", out)

    def test_builder_briefs_say_git_is_the_status_channel(self):
        self.three_builders()
        brief = (self.proj / ".brain" / "streams" / "A.md").read_text()
        self.assertIn("needs no message", brief)
        self.assertIn("Write times in UTC", brief)
