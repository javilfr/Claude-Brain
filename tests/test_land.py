"""Everything a chat records reaches the brain's main: ``land``, the records
of a close, ``learn collect`` and folding from several checkouts at once.
Real git repositories in temporary folders, a bare one as the remote."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import types
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

from engine import branches as br
from engine import common as c
from engine import land, learn, state
from tests.test_learn import FakeML, item, note, outcome

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_CONFIG_GLOBAL": os.devnull}
ROOT = Path(__file__).resolve().parents[1]
LESSONS = ["Run migrations twice to prove they are safe", "Pin library versions in the lockfile", "Screenshot phone layouts before review",
           "Keep build logs out of the conversation", "Write handover files before long work", "Check totals add up after every rerun"]


def git(cwd, *args) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout.strip()


def ledger(session, tokens, cost=1.0, at="2026-11-10T12:00:00Z"):
    return {"kind": "ledger", "session": session, "at": at, "task_class": "build", "models": {"m": {"in": tokens, "out": 0, "cost": cost}}}


class BrainRemote(unittest.TestCase):
    """A small brain on a bare remote, and any number of clones of it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for p in (mock.patch.dict(os.environ, {**ENV, "BRAIN_NOW": "2026-11-10T12:00:00Z", "BRAIN_SESSION_ID": "me"}),
                  mock.patch.object(land, "WAIT", 0), mock.patch.object(learn, "MLEARN", FakeML())):
            p.start()
            self.addCleanup(p.stop)
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        self.remote = self.tmp / "brain.git"
        git(self.tmp, "init", "-q", "--bare", "-b", "main", str(self.remote))
        seed = self.clone("seed", "main")
        c.write_json(seed / "VERSION.json", {"learned_zone_locked": True})
        c.write_text(seed / "CLAUDE.md", "kernel\n")
        c.write_jsonl(seed / "memory/items.jsonl", [item("pb-one", "Weigh the sources before calling a claim settled")])
        git(seed, "add", "-A")
        git(seed, "commit", "-qm", "seed")
        git(seed, "push", "-q", "origin", "main")

    def clone(self, name, branch="", *args) -> Path:
        git(self.tmp, "clone", "-q", *args, f"file://{self.remote}", str(self.tmp / name))
        git(self.tmp / name, "checkout", "-q", "-B", branch or f"claude/{name}")
        return self.tmp / name

    def inbox(self, root, session, *rows) -> Path:
        path = root / f"learning/inbox/2026-11-10-{session}.jsonl"
        c.write_jsonl(path, [learn.with_id(dict(r, session=session)) for r in rows])
        return path

    def on_main(self, path) -> str:
        return subprocess.run(["git", "-C", str(self.remote), "show", f"main:{path}"], capture_output=True, text=True).stdout

    def main_items(self) -> list[dict]:
        return [json.loads(x) for x in self.on_main("memory/items.jsonl").splitlines()]

    def pushed(self, name, *rows):
        """A branch somebody pushed and nobody merged, holding these rows."""
        root = self.clone(name)
        self.inbox(root, name, *rows)
        git(root, "add", "-A")
        git(root, "commit", "-qm", "records")
        git(root, "push", "-q", "origin", "HEAD")
        return root

    def fold(self, root, **kw) -> tuple[int, str]:
        out = StringIO()
        with redirect_stdout(out):
            code = learn.cmd_consolidate(types.SimpleNamespace(brain_root=str(root), **kw))
        return code, out.getvalue()

    def refuse_main(self):
        hook = self.remote / "hooks/pre-receive"
        hook.write_text('#!/bin/sh\nwhile read a b ref; do [ "$ref" = refs/heads/main ] && echo "main is protected" >&2 && exit 1; done\nexit 0\n')
        hook.chmod(0o755)


class LandTest(BrainRemote):
    def test_files_land_and_the_checkout_does_not_change(self):
        a = self.clone("a")
        c.write_text(a / "CLAUDE.md", "half an edit\n")
        c.write_text(a / "staged.txt", "staged\n")
        git(a, "add", "staged.txt")
        before = git(a, "status", "--porcelain"), git(a, "rev-parse", "HEAD")
        self.assertEqual(land.files(a, {"docs/x.md": "text\n", "b.bin": b"\x00\xff"}, "two files"), (True, "on main"))
        self.assertEqual((git(a, "status", "--porcelain"), git(a, "rev-parse", "HEAD")), before)
        self.assertEqual(git(self.remote, "show", "--name-only", "--format=%s", "main").split(), ["two", "files", "b.bin", "docs/x.md"])
        self.assertEqual(land.files(a, {"docs/x.md": "text\n"}, "again"), (True, "already on main"))

    def test_a_lost_race_is_built_again_on_what_came_in(self):
        a, b = self.clone("a"), self.clone("b")
        land.files(b, {"log.txt": "one\n"}, "first")
        real, raced = br.run, []

        def run(root, *args, **kw):
            if args[0] == "push" and not raced:
                raced.append(1)
                real(b, "pull", "-q", "--rebase", "origin", "main")
                self.assertTrue(land.files(b, {"log.txt": "two\n"}, "faster", union=["log.txt"])[0])
            return real(root, *args, **kw)
        with mock.patch.object(br, "run", run):
            self.assertEqual(land.files(a, {"log.txt": "three\none\n"}, "slower", union=["log.txt"]), (True, "on main"))
        self.assertEqual(self.on_main("log.txt"), "one\ntwo\nthree\n")

    def test_failures_say_what_remains_and_where(self):
        a = self.clone("a")
        self.refuse_main()
        ok, note_ = land.files(a, {"x.txt": "x\n"}, "x")
        self.assertFalse(ok)
        self.assertIn("main is protected", note_)
        self.assertIn("still in this checkout: x.txt", note_)
        git(a, "remote", "set-url", "origin", str(self.tmp / "gone.git"))
        ok, note_ = land.files(a, {"x.txt": "x\n"}, "x")
        self.assertFalse(ok)
        self.assertIn("could not fetch main", note_)
        git(a, "remote", "remove", "origin")
        self.assertEqual(land.files(a, {"x.txt": "x\n"}, "x"), (False, ""))


class NoTestTouchesTheRealBrain(BrainRemote):
    def test_a_push_to_a_real_server_goes_nowhere(self):
        a = self.clone("a")
        for url in ("https://github.com/x/y", "http://127.0.0.1:9/x/y", "ssh://git@github.com/x/y", "git@github.com:x/y", "git://github.com/x/y"):
            git(a, "remote", "set-url", "origin", url)
            self.assertTrue(git(a, "remote", "get-url", "--push", "origin").startswith("file:///no-test-pushes/"), url)
        self.assertNotEqual(subprocess.run(["git", "push", "origin", "HEAD:main"], cwd=a, capture_output=True).returncode, 0)

    def test_what_the_chat_that_runs_the_tests_recorded_stays_where_it_is(self):
        self.assertEqual(os.environ.get("BRAIN_HANDS_OFF"), str(ROOT))
        a = self.clone("a")
        self.inbox(a, "me", ledger("me", 10))
        before = git(self.remote, "rev-parse", "main")
        with mock.patch.dict(os.environ, {"BRAIN_HANDS_OFF": str(a.resolve())}):
            self.assertEqual(state.push_brain_records(a), "")
        self.assertEqual((git(self.remote, "rev-parse", "main"), git(a, "log", "-1", "--format=%s")), (before, git(a, "log", "-1", "--format=%s", "origin/main")))
        self.assertEqual(state.push_brain_records(a), "brain records on main (1 file)")


class RecordsTest(BrainRemote):
    def test_records_land_alone_and_leave_nothing_unsaved(self):
        a = self.clone("a")
        self.inbox(a, "me", ledger("me", 10))
        c.write_text(a / "CLAUDE.md", "edited\n")
        self.assertEqual(state.push_brain_records(a), "brain records on main (1 file)")
        self.assertIn('"in": 10', self.on_main("learning/inbox/2026-11-10-me.jsonl"))
        self.assertEqual(self.on_main("CLAUDE.md"), "kernel\n")
        self.assertEqual(git(a, "status", "--porcelain"), "M CLAUDE.md")
        self.assertEqual(state.push_brain_records(a), "", "nothing new: nothing said")

    def test_a_grown_cost_row_replaces_its_line_and_a_folded_file_gets_a_sequel(self):
        a, b = self.clone("a"), self.clone("b")
        self.inbox(a, "me", ledger("me", 10))
        state.push_brain_records(a)
        self.inbox(a, "me", ledger("me", 20))
        state.push_brain_records(a)
        self.assertEqual(self.on_main("learning/inbox/2026-11-10-me.jsonl").count("ledger"), 1)
        self.assertEqual(self.fold(b)[0], 0)
        self.inbox(a, "me", ledger("me", 30))   # a does not know that its file was folded
        state.push_brain_records(a)
        self.assertIn('"in": 30', self.on_main("learning/inbox/2026-11-10-me-n2.jsonl"))
        self.assertEqual(self.fold(b)[0], 0)
        rows = [json.loads(x) for x in self.on_main("stats/ledger/2026-11.jsonl").splitlines()]
        self.assertEqual([r["models"]["m"]["in"] for r in rows], [30], "one row per session, the fullest")

    def test_when_main_refuses_the_branch_keeps_them_and_collect_finds_them(self):
        a = self.clone("a")
        self.inbox(a, "me", note(LESSONS[0]))
        self.refuse_main()
        said = state.push_brain_records(a)
        self.assertIn("saved on claude/a", said)
        self.assertIn("learn collect", said)
        self.assertEqual(git(a, "status", "--porcelain"), "")
        (self.remote / "hooks/pre-receive").unlink()
        self.assertEqual(self.fold(self.clone("b"))[0], 0)
        self.assertIn(LESSONS[0], self.on_main("memory/items.jsonl"))

    def test_without_the_network_it_says_so(self):
        a = self.clone("a")
        self.inbox(a, "me", note(LESSONS[0]))
        git(a, "remote", "set-url", "origin", str(self.tmp / "gone.git"))
        said = state.push_brain_records(a)
        self.assertIn("PUSH FAILED", said)
        self.assertIn("they stay in this checkout: learning/inbox/2026-11-10-me.jsonl", said)

    def test_a_landed_file_that_grew_and_failed_to_land_is_shown_as_unsaved(self):
        a = self.clone("a")
        self.inbox(a, "me", note(LESSONS[0]))
        state.push_brain_records(a)
        self.assertEqual(git(a, "status", "--porcelain"), "")
        self.inbox(a, "me", note(LESSONS[0]), note(LESSONS[1]))
        git(a, "remote", "set-url", "origin", str(self.tmp / "gone.git"))
        state.push_brain_records(a)
        self.assertIn("learning/", git(a, "status", "--porcelain"))

    def test_a_record_with_a_key_never_leaves(self):
        a = self.clone("a")
        self.inbox(a, "me", {"kind": "outcome", "at": "2026-11-10T12:00:00Z", "why": "ghp_" + "a1B2" * 9})
        said = state.push_brain_records(a)
        self.assertIn("may hold a key", said)
        self.assertNotIn("ghp_", said + git(self.remote, "log", "--all", "-p"))

    def test_a_record_that_came_past_the_commands_is_checked_before_it_lands(self):
        a = self.clone("a")
        self.inbox(a, "me", note("When Marla Quigg calls, stop the build first"), note(LESSONS[0]),
                   outcome("me", "career.offer", family="career", gate_runs=[{"gate": "zorbtech-letter", "exit": 0}], evidence=["gate:zorbtech-letter exit 0"]))
        said = state.push_brain_records(a)
        self.assertIn("brain records on main (1 file)", said)
        self.assertIn("1 record(s) taken out", said)
        landed = self.on_main("learning/inbox/2026-11-10-me.jsonl")
        self.assertIn(LESSONS[0], landed)
        self.assertIn('"task_class": "personal"', landed)
        self.assertNotRegex(git(self.remote, "log", "--all", "-p"), "Quigg|zorbtech|career")
        self.assertEqual(state.push_brain_records(a), "", "the second time there is nothing to do")

    def test_many_chats_closing_at_once_all_land(self):
        roots = [self.clone(f"c{i}") for i in range(6)]
        for i, r in enumerate(roots):
            self.inbox(r, f"s{i}", ledger(f"s{i}", i + 1))
        said = [""] * len(roots)
        gate = threading.Barrier(len(roots))

        def close(i):
            gate.wait()
            said[i] = land.records(roots[i])
        ts = [threading.Thread(target=close, args=(i,)) for i in range(len(roots))]
        [t.start() for t in ts], [t.join() for t in ts]
        self.assertEqual(set(said), {"brain records on main (1 file)"})
        names = git(self.remote, "ls-tree", "-r", "--name-only", "main", "learning/inbox/").split()
        self.assertEqual(names, [f"learning/inbox/2026-11-10-s{i}.jsonl" for i in range(6)])


class CollectTest(BrainRemote):
    def test_it_takes_by_line_what_no_merge_brought(self):
        one = self.pushed("one", note(LESSONS[0]), ledger("one", 5, 2.0), outcome("one"),
                          {"kind": "lead", "at": "2026-11-10T12:00:00Z", "title": "news", "trust": "official"})
        # squashed: the same lines are on main already, under another commit
        done = self.pushed("done", note(LESSONS[1]))
        land.files(done, {"learning/inbox/2026-11-10-done.jsonl": (done / "learning/inbox/2026-11-10-done.jsonl").read_text()}, "squash")
        git(one, "checkout", "-q", "-B", "claude/one-more")   # a second branch with the same file and a fuller cost row
        self.inbox(one, "one", note(LESSONS[0]), ledger("one", 9, 3.0))
        git(one, "commit", "-qam", "more")
        git(one, "push", "-q", "origin", "HEAD")
        here = self.clone("here")
        code, out = self.fold(here)
        self.assertEqual(code, 0, out)
        self.assertIn("1 session(s) worth $3 at list prices, 1 note(s), 1 outcome(s); left there: 1 radar lead(s)", out)
        self.assertIn("2 lesson(s) and fact(s) added", out)
        self.assertIn("landed: on main", out)
        self.assertEqual({r["text"] for r in self.main_items()[1:]}, set(LESSONS[:2]))
        self.assertEqual(git(here, "status", "--porcelain"), "")
        fresh = self.clone("fresh", "main")
        ok, lines = learn.verify(fresh, git(fresh, "rev-list", "--max-parents=0", "HEAD"))
        self.assertTrue(ok, lines)
        tip = git(self.remote, "rev-parse", "main")
        code, out = self.fold(here)
        self.assertEqual((code, git(self.remote, "rev-parse", "main")), (0, tip), "a second run changes nothing")
        self.assertIn("nothing new", out)

    def test_what_he_said_about_his_life_is_not_carried_to_main(self):
        his = {"trust": "owner-stated", "evidence": ["owner:turn@2026-11-10T10:00:00Z#0123456789ab"]}
        self.pushed("one", note(LESSONS[0]), note("Always list local places first in his job search", **his),
                    note("Never propose a place that needs relocating", trust="observed"), note(LESSONS[1] + ", it saved $40", trust="observed"))
        code, out = self.fold(self.clone("here"))
        self.assertEqual(code, 0, out)
        self.assertIn("2 note(s) with something personal of his not taken over, still public on: claude/one", out)
        log = git(self.remote, "log", "-p", "main")
        self.assertNotIn("job search", log)
        self.assertNotIn("relocating", log)
        self.assertIn("it saved $40", log)  # what work cost is not about him

    def test_work_on_his_own_life_comes_in_without_its_kind(self):
        self.pushed("one", dict(ledger("one", 5), task_class="career.offer", classes=["career.offer", "career.search"], family="career"),
                    outcome("one", "finance.personal", family="finance"), {"kind": "hire", "at": "2026-11-10T12:00:00Z", "task_class": "career.interview", "family": "career"},
                    {"kind": "correction", "at": "2026-11-10T12:00:00Z", "correction": "quality", "item": "pb-one", "text": "Always ask Marla Quigg first",
                     "evidence": ["owner:turn@2026-11-10T10:00:00Z#0123456789ab"]})
        code, out = self.fold(self.clone("here"))
        self.assertEqual(code, 0, out)
        self.assertNotRegex(git(self.remote, "log", "-p", "main"), "career|finance|Quigg")
        self.assertIn('"task_class": "personal"', self.on_main("stats/ledger/2026-11.jsonl"))
        self.assertEqual(self.main_items()[0]["status"], "active")

    def test_a_fold_that_takes_too_long_is_left_for_the_next_close(self):
        self.pushed("one", note(LESSONS[0]))
        here = self.clone("here")
        with mock.patch.object(learn, "FOLD_LIMIT", 0.3), mock.patch.object(learn, "stranded", lambda *_: time.sleep(20)):
            began = time.monotonic()
            said = learn.fold_when_due(here)
        self.assertLess(time.monotonic() - began, 10)
        self.assertIn("left for the next close", said)
        self.assertEqual(git(here, "worktree", "list").count("\n"), 0, "its working copy is gone")
        self.assertIn("1 lesson(s) and fact(s) added", learn.fold_when_due(here))

    def test_dry_run_writes_nothing(self):
        self.pushed("one", note(LESSONS[0]))
        tip = git(self.remote, "rev-parse", "main")
        code, out = self.fold(self.clone("here"), dry_run=True)
        self.assertEqual((code, git(self.remote, "rev-parse", "main")), (0, tip))
        self.assertIn("1 note(s)", out)

    def test_a_shallow_checkout_does_not_take_merged_work_for_new(self):
        root = self.pushed("one", note(LESSONS[0]))
        git(root, "push", "-q", "origin", "HEAD:main")
        for i in range(3):
            land.files(root, {"n.txt": f"{i}\n"}, "later work")
        self.assertEqual(self.fold(self.clone("first"))[0], 0)
        here = self.clone("here", "", "--depth", "1", "--no-single-branch")
        code, out = self.fold(here)
        self.assertEqual(code, 0, out)
        self.assertIn("nothing", out)
        self.assertEqual(git(here, "rev-parse", "--is-shallow-repository"), "false")

    def test_no_network_is_not_nothing_there(self):
        here = self.clone("here")
        git(here, "remote", "set-url", "origin", str(self.tmp / "gone.git"))
        code, out = self.fold(here)
        self.assertEqual(code, 1)
        self.assertIn("consolidation not run, nothing changed", out)

    def test_the_weekly_fold_happens_by_itself_and_not_before(self):
        me = self.clone("me")
        self.inbox(me, "me", note(LESSONS[0]), ledger("me", 100))
        land.records(me)
        self.assertIn("weekly fold of the lessons", learn.fold_when_due(me))
        self.assertIn(LESSONS[0], [i["text"] for i in self.main_items()])
        other = self.clone("other")
        self.inbox(other, "other", note(LESSONS[1]))
        with mock.patch.dict(os.environ, {"BRAIN_SESSION_ID": "other", "BRAIN_NOW": "2026-11-15T12:00:00Z"}):
            land.records(other)
            self.assertEqual(learn.fold_when_due(other), "", "five days after the last one")
        with mock.patch.dict(os.environ, {"BRAIN_SESSION_ID": "other", "BRAIN_NOW": "2026-11-17T12:00:00Z"}):
            self.assertIn("weekly fold", learn.fold_when_due(other))
        self.assertIn(LESSONS[1], [i["text"] for i in self.main_items()])
        lone = self.tmp / "lone"
        lone.mkdir()
        git(lone, "init", "-q")
        self.assertEqual(learn.fold_when_due(lone), "", "a brain without a remote has nobody to share with")

    def test_two_folds_at_once_lose_nothing(self):
        for i in range(2):
            land.files(self.clone(f"r{i}"), {f"learning/inbox/2026-11-10-r{i}.jsonl": c.dump_jsonl([learn.with_id(note(LESSONS[i], f"r{i}"))])}, "r")
        a, b = self.clone("a"), self.clone("b")
        real, raced = br.run, []

        def run(root, *args, **kw):
            # The moment a pushes its fold, b lands one more record and folds everything first.
            if args[0] == "push" and not raced:
                raced.append(1)
                land.files(b, {"learning/inbox/2026-11-10-r2.jsonl": c.dump_jsonl([learn.with_id(note(LESSONS[2], "r2"))])}, "r2")
                self.assertEqual(self.fold(b)[0], 0)
                land.files(b, {"learning/inbox/2026-11-10-r3.jsonl": c.dump_jsonl([learn.with_id(note(LESSONS[3], "r3"))])}, "r3")
            return real(root, *args, **kw)
        with mock.patch.object(br, "run", run):
            code, out = self.fold(a)
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(r["text"] for r in self.main_items()[1:]), sorted(LESSONS[:4]), "each once")
        self.assertEqual(len(self.on_main("learning/manifest.jsonl").splitlines()), 2)
        fresh = self.clone("fresh", "main")
        ok, lines = learn.verify(fresh, git(fresh, "rev-list", "--max-parents=0", "HEAD"))
        self.assertTrue(ok, lines)

    def test_a_record_that_came_in_meanwhile_does_not_cost_a_second_fold(self):
        a, b = self.clone("a"), self.clone("b")
        land.files(a, {"learning/inbox/2026-11-10-r.jsonl": c.dump_jsonl([learn.with_id(note(LESSONS[0], "r"))])}, "r")
        real, pushes, built = br.run, [], []
        real_build = learn.build_consolidation

        def run(root, *args, **kw):
            if args[0] == "push" and not pushes:
                pushes.append(1)
                land.files(b, {"learning/inbox/2026-11-10-late.jsonl": c.dump_jsonl([learn.with_id(note(LESSONS[1], "late"))])}, "late")
            return real(root, *args, **kw)
        with mock.patch.object(br, "run", run), mock.patch.object(learn, "build_consolidation", lambda *a: built.append(1) or real_build(*a)):
            self.assertEqual(self.fold(a)[0], 0)
        self.assertEqual(len(built), 1)
        self.assertIn(LESSONS[1], self.on_main("learning/inbox/2026-11-10-late.jsonl"), "left for the next fold")


if __name__ == "__main__":
    unittest.main()
