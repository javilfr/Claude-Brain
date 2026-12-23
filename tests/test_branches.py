"""Which branch holds what, on the layouts the owner's projects really had.

Every layout here was found in one of his repositories by the audit of 22 Dec
2026. The brain's first restore merged the three newest branches it saw, and
its restore hint for unsaved work put old files over newer ones; both are
replayed below."""
import datetime as dt
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from engine import branches as b

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
STATE = "# State\n\nitem: {item}\nsession: {sid}\nupdated: {when}\n{extra}\n\n## Notes\n\n\n## Log\n\n- x\n"


class Layout(unittest.TestCase):
    """A remote and as many containers (clones) as a test needs. Commit times
    move forward a minute per commit, so "newest" means the same every run."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.remote = self.base / "app.git"
        self.clock = 1_798_000_000
        self.old = {k: os.environ.get(k) for k in ("CLAUDE_CODE_SESSION_ID", "BRAIN_SESSION_ID", "BRAIN_NOW", "GIT_AUTHOR_DATE",
                                                   "GIT_COMMITTER_DATE", *ENV)}
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        os.environ.update(ENV)
        self.sh(self.base, "init", "-q", "--bare", "-b", "main", str(self.remote))
        seed = self.clone("seed")
        self.sh(seed, "checkout", "-q", "-B", "main")
        self.put(seed, {"app.js": "v1\n", "README.md": "app\n", ".brain/project.json": "{\"contract\": 1}\n"}, "start")
        self.state(seed, "start", "2026-12-20T10:00:00Z", "s0")
        self.push(seed)

    def tearDown(self):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()

    # -- helpers
    def tick(self, minutes=1):
        self.clock += 60 * minutes
        os.environ["GIT_AUTHOR_DATE"] = os.environ["GIT_COMMITTER_DATE"] = f"{self.clock} +0000"

    def now(self):
        """The time of the last commit here, as a state file writes it."""
        return dt.datetime.fromtimestamp(self.clock, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def sh(self, cwd, *a):
        r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, f"git {' '.join(a)}: {r.stderr}")
        return r.stdout.strip()

    def clone(self, name, branch=None, frm=None, depth=None):
        """A new container: a fresh clone, on its own branch."""
        d = self.base / name / "app"
        d.parent.mkdir()
        self.sh(self.base, "clone", "-q", *(["--depth", str(depth), "--no-single-branch"] if depth else []), f"file://{self.remote}", str(d))
        if branch:
            self.sh(d, "checkout", "-q", "-B", branch, *([frm] if frm else []))
        return d

    def put(self, repo, files, msg):
        for path, text in files.items():
            f = Path(repo) / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        self.tick()
        self.sh(repo, "add", "-A")
        # As in his repositories: a chat signs its commits, the brain's own checkpoints name no chat.
        chat = [] if msg.startswith("chore(brain)") else ["-m", f"Claude-Session: https://claude.ai/code/session_{Path(repo).parent.name}"]
        self.sh(repo, "commit", "-q", "-m", msg, *chat)
        return self.sh(repo, "rev-parse", "HEAD")

    def state(self, repo, item, when, sid="s1", branch=None):
        extra = f"branch: {branch}" if branch else ""
        return self.put(repo, {".brain/STATE.md": STATE.format(item=item, sid=sid, when=when, extra=extra)}, "chore(brain): checkpoint")

    def push(self, repo):
        self.sh(repo, "push", "-q", "-u", "origin", self.sh(repo, "branch", "--show-current"))

    def save(self, repo, sid):
        self.tick()
        return b.snapshot(repo, sid)


class TheRightBranch(Layout):
    def test_one_chat_after_another(self):
        for proof in ("state file", "snapshot"):  # what shows that the chat before had the brain
            with self.subTest(proof=proof):
                self.tearDown()
                self.setUp()
                one = self.clone("one", "claude/one")
                self.put(one, {"app.js": "v2\n"}, "feature")
                if proof == "state file":
                    self.state(one, "feature", "2026-12-21T10:00:00Z", branch="claude/one")
                else:
                    self.save(one, "s-one")
                self.push(one)
                two = self.clone("two", "claude/two")
                said = b.restore(two)
                self.assertIn("restored: claude/one", said[0])
                self.assertEqual((two / "app.js").read_text(), "v2\n")
                self.assertEqual(b.restore(two), [])       # nothing left to do
                self.assertEqual(b.open_lines(two), [])    # and nothing left to say

    def test_the_later_main_chat_that_kept_only_his_page_is_the_lead(self):
        # Catnip: one state file on two branches, written before the brain noted the branch in it.
        # The next main chat never wrote it again, only his page; a chat without the brain wrote neither.
        one = self.clone("one", "claude/one")
        self.put(one, {"app.js": "build 23\n", ".brain/STATE.md": STATE.format(item="build 23", sid="x", when="2026-12-21T02:05:40Z", extra="")}, "build 23")
        self.push(one)
        two = self.clone("two", "claude/two", "origin/claude/one")
        self.put(two, {"app.js": "build 24\n"}, "build 24")
        self.put(two, {"NEEDS_YOU.md": "Build 24 is ready\n"}, "his page: build 24")
        self.push(two)
        self.put(one, {"late.js": "x\n"}, "a late idea in the first chat")
        self.push(one)
        hand = self.clone("hand", "claude/hand", "origin/claude/one")
        self.put(hand, {"half.js": "x\n"}, "half of a part")
        self.push(hand)
        new = self.clone("new", "claude/new")
        self.assertIn("restored: claude/two", b.restore(new)[0])
        self.assertEqual((new / "app.js").read_text(), "build 24\n")
        self.assertFalse((new / "half.js").exists())

    def test_a_chat_cut_off_before_its_first_note_is_the_one_to_go_on_with(self):
        # The day a chat ends at its limit is the day it has no time for a note. Its commits are pushed, its last save says so.
        one = self.clone("one", "claude/one")
        self.put(one, {"app.js": "v2\n"}, "feature")
        self.state(one, "feature", self.now(), branch="claude/one")
        self.push(one)
        self.save(one, "s-one")
        two = self.clone("two", "claude/two")
        self.assertIn("restored: claude/one", b.restore(two)[0])
        self.put(one, {".brain/PROGRESS.md": "- closed\n"}, "chore(brain): closed")  # the chat before ends minutes after this one began
        self.push(one)
        self.put(two, {"b.js": "first half\n"}, "first half")
        self.push(two)
        self.assertEqual(self.save(two, "s-two"), "everything is committed and pushed")
        self.put(two, {"b.js": "both halves\n"}, "second half")
        self.push(two)
        self.save(two, "s-two")
        three = self.clone("three", "claude/three")
        self.assertIn("restored: claude/two", b.restore(three)[0])
        self.assertEqual(((three / "app.js").read_text(), (three / "b.js").read_text(), b.open_lines(three)), ("v2\n", "both halves\n", []))

    def test_the_same_when_the_work_before_it_could_not_be_merged(self):
        # Job-search: work of ten days ago conflicts with main, every chat since starts from main.
        old = self.clone("old", "claude/old")
        self.put(old, {"app.js": "old side\n"}, "ten resumes")
        self.state(old, "resumes", self.now(), branch="claude/old")
        self.push(old)
        seed = self.base / "seed" / "app"
        self.tick(60 * 24 * 10)
        self.put(seed, {"app.js": "main went on\n"}, "the day's data")
        self.push(seed)
        g = self.clone("g", "claude/g")
        self.assertIn("NOT restored: claude/old", b.restore(g)[0])
        self.put(g, {"interview.md": "both halves\n"}, "interview page")
        self.push(g)
        self.save(g, "s-g")
        h = self.clone("h", "claude/h")
        self.assertIn("restored: claude/g", b.restore(h)[0])
        self.assertTrue((h / "interview.md").exists())
        self.assertTrue(b.open_lines(h)[0].startswith("NOT merged yet: claude/old"), b.open_lines(h))

    def test_a_smaller_task_beside_the_main_chat_does_not_take_its_place(self):
        # Two chats with the brain at once: only the main chat writes notes, the other one saves a few minutes later.
        lead = self.clone("lead", "claude/lead")
        self.put(lead, {"plan.md": "the plan\n"}, "plan")
        self.state(lead, "round one", self.now(), branch="claude/lead")
        self.push(lead)
        self.sh(lead, "push", "-q", "origin", "HEAD:main")
        fix = self.clone("fix", "claude/fix")
        self.put(lead, {"plan.md": "round two\n"}, "round two")
        self.push(lead)
        self.save(lead, "s-lead")
        self.put(fix, {"typo.js": "x\n"}, "a typo")
        self.push(fix)
        self.save(fix, "s-fix")
        self.tick(90)
        self.put(fix, {"typo.js": "y\n"}, "another typo")
        self.push(fix)
        self.save(fix, "s-fix")
        new = self.clone("new", "claude/new")
        self.assertIn("restored: claude/lead", b.restore(new)[0])
        self.assertIn("claude/fix", b.open_lines(new)[0], "what it lacks is named")

    def test_nor_does_it_because_of_the_note_that_main_carries(self):
        # Main holds the note of the chat before, whose branch is released, or one from before notes named their branch (all four projects).
        for branch, how in (("claude/old", "pushed"), (None, "pushed"), ("claude/old", "committed"), ("claude/old", "begun")):
            with self.subTest(branch=branch, how=how):
                self.tearDown()
                self.setUp()
                old = self.clone("old", "claude/old")
                self.put(old, {"app.js": "v2\n"}, "part one")
                self.state(old, "part one", self.now(), branch=branch)
                self.push(old)
                self.sh(old, "push", "-q", "origin", "HEAD:main")
                lead, fix = self.clone("lead", "claude/lead"), self.clone("fix", "claude/fix")
                self.put(lead, {"big.js": "half\n"}, "the big thing")
                self.state(lead, "the big thing", self.now(), branch="claude/lead")
                self.push(lead)
                self.save(lead, "s-lead")
                if how == "begun":
                    (fix / "typo.js").write_text("x\n")
                else:
                    self.put(fix, {"typo.js": "x\n"}, "a typo")
                if how == "pushed":
                    self.push(fix)
                self.save(fix, "s-fix")
                new = self.clone("new", "claude/new")
                self.assertIn("restored: claude/lead", b.restore(new)[0])
                self.assertEqual(((new / "big.js").exists(), (new / "typo.js").exists()), (True, False))
                self.assertIn("claude/fix", b.open_lines(new)[0], "what it lacks is named")
                self.sh(lead, "fetch", "-q")
                self.assertIsNone(b.lead_line(lead), "nor is the lead told at its release that another chat leads")
                self.assertEqual(b.restore(lead), [], "or given the typo when it starts again on a new machine")
                self.assertIn("claude/fix", b.open_lines(lead)[0])

    def test_an_old_line_that_was_never_merged_does_not_hide_a_chat_cut_off_before_its_first_note(self):
        old = self.clone("old", "claude/ancient")
        self.put(old, {"idea.js": "x\n"}, "an idea nobody merged")
        self.state(old, "an idea", self.now(), branch="claude/ancient")
        self.push(old)
        self.save(old, "s-ancient")
        self.tick(60 * 24)
        rel = self.clone("rel", "claude/rel")
        self.put(rel, {"app.js": "v2\n"}, "part one")
        self.state(rel, "part one", self.now(), branch="claude/rel")
        self.push(rel)
        self.sh(rel, "push", "-q", "origin", "HEAD:main")
        cut = self.clone("cut", "claude/cut")
        self.put(cut, {"five.js": "five hours\n"}, "five hours of work")
        self.push(cut)
        self.save(cut, "s-cut")
        seed = self.base / "seed" / "app"
        self.sh(seed, "pull", "-q", "origin", "main")
        self.tick()
        self.put(seed, {"data.json": "{}\n"}, "the night's data")
        self.push(seed)
        new = self.clone("new", "claude/new")
        self.assertIn("restored: claude/cut", b.restore(new)[0])
        self.assertTrue((new / "five.js").exists())
        self.assertIn("claude/ancient", b.open_lines(new)[0])

    def taken_over(self, note=True):
        """An old main chat and the one that went on from it, with or without a note of its own yet."""
        old = self.clone("old", "claude/old")
        self.put(old, {"app.js": "v2\n"}, "part one")
        self.state(old, "part one", self.now(), branch="claude/old")
        self.push(old)
        lead = self.clone("lead", "claude/lead")
        self.assertIn("restored: claude/old", b.restore(lead)[0])
        self.put(lead, {"big.js": "half\n", "app.js": "v3\n"}, "the big thing")
        if note:
            self.state(lead, "the big thing", self.now(), branch="claude/lead")
        self.push(lead)
        self.save(lead, "s-lead")
        self.tick(60)
        return old, lead

    def test_a_question_to_the_chat_before_does_not_bring_its_branch_back(self):
        for note in (True, False):
            with self.subTest(note=note):
                self.tearDown()
                self.setUp()
                old, _ = self.taken_over(note)
                (old / ".brain/REQUESTS.md").write_text("# Requests\n\n## 2026-12-22 01:00 UTC\n\nWhat did you do about the menu?\n")
                self.save(old, "s-old")
                new = self.clone("new", "claude/new")
                self.assertIn("restored: claude/lead", b.restore(new)[0])
                self.assertEqual((new / "app.js").read_text(), "v3\n")
                self.assertIn("about the menu", (new / ".brain/REQUESTS.md").read_text())

    def test_a_change_the_chat_before_had_half_done_comes_on_top_of_the_newest_work(self):
        old, lead = self.taken_over()
        for f in ("late.js", "app.js"):  # he asked the old chat for something, and it was cut off before the commit
            (old / f).write_text("asked for late\n")
        self.save(old, "s-old")
        new = self.clone("new", "claude/new")
        said = b.restore(new)
        self.assertIn("restored: claude/lead", said[0])
        self.assertIn("restored unsaved changes, not committed yet: late.js", said)
        self.assertIn("older unsaved versions of app.js were left alone", "\n".join(said))
        self.assertEqual([(new / f).read_text() for f in ("big.js", "app.js", "late.js")], ["half\n", "v3\n", "asked for late\n"])
        said = b.restore(lead)  # and the same when the chat that leads goes on itself
        self.assertEqual(said[0], "restored unsaved changes, not committed yet: late.js")
        self.assertEqual([(lead / f).read_text() for f in ("big.js", "app.js", "late.js")], ["half\n", "v3\n", "asked for late\n"])

    def test_what_the_chat_before_committed_later_is_named_beside_the_newest_line(self):
        old, lead = self.taken_over()
        self.put(old, {"late.js": "asked for late\n"}, "a late wish")
        self.push(old)
        self.save(old, "s-old")
        new = self.clone("new", "claude/new")
        self.assertIn("restored: claude/lead", b.restore(new)[0])
        self.assertEqual(((new / "big.js").exists(), (new / "late.js").exists()), (True, False))
        # how long ago is not looked at: on a busy machine this test takes long enough for the minutes to become hours
        self.assertRegex(b.open_lines(new)[0], r'claude/old went on after this line had taken its work in: 1 commit\(s\) are missing here, the last \d+ (min|h) ago \("a late wish"\)')
        self.assertEqual(b.restore(lead), [])  # the same when the chat that leads goes on itself
        self.assertIsNone(b.lead_line(lead))
        self.assertIn("claude/old went on after this line had taken its work in", b.open_lines(lead)[0])
        (old / "more.js").write_text("x\n")  # and it is cut off in the next one: still beside the newest line, and named
        self.save(old, "s-old")
        later = self.clone("later", "claude/later")
        self.assertIn("restored: claude/lead", b.restore(later)[0])
        self.assertIn("claude/old", "\n".join(b.open_lines(later)))
        self.state(old, "goes on here", self.now(), branch="claude/old")  # with a new note it is the main chat again
        self.push(old)
        last = self.clone("last", "claude/last")
        self.assertIn("restored: claude/old", b.restore(last)[0])
        self.assertIn("not merged: claude/lead (", "\n".join(b.open_lines(last)))

    def test_an_auxiliary_chat_with_the_brain_is_no_main_chat(self):
        lead = self.clone("lead", "claude/lead")
        self.put(lead, {".brain/chats/hall.md": "---\nbranch: claude/app-hall\nstatus: open\n---\n# Hall\n"}, "brief")
        self.push(lead)
        self.save(lead, "s-lead")  # no note yet
        k = self.clone("hall", "claude/app-hall", "origin/claude/lead")
        self.put(k, {"hall.js": "half\n"}, "half")
        self.push(k)
        self.save(k, "s-hall")
        self.assertEqual(b.lead_line(self.clone("new", "claude/new")).name, "claude/lead")

    def test_a_chat_without_the_brain_is_named_and_not_merged(self):
        # The main chat released everything; he opened another chat by hand, and
        # its half of a part is the only open branch of the project.
        lead = self.clone("lead", "claude/lead")
        self.put(lead, {"app.js": "v2\n"}, "feature")
        self.state(lead, "feature", "2026-12-21T10:00:00Z")
        self.push(lead)
        self.sh(lead, "push", "-q", "origin", "HEAD:main")
        hand = self.clone("hand", "claude/hand")
        self.put(hand, {"editor.js": "half\n", ".brain/REQUESTS.md": "his words\n"}, "half of the editor")
        self.push(hand)
        new = self.clone("new", "claude/new")
        self.assertEqual(b.restore(new), [])
        self.assertFalse((new / "editor.js").exists(), "nobody has judged that work")
        self.assertIn("`BRAIN boot --restore --take claude/hand`", b.open_lines(new)[0])
        self.assertIn("restored: claude/hand", b.restore(new, take="claude/hand")[0])

    def fleet(self, field):
        """A main chat, three auxiliary chats cut from its branch, all newer."""
        lead = self.clone("lead", "claude/lead")
        self.put(lead, {"plan.md": "the plan\n"}, "plan")
        self.state(lead, "judging the chats", "2026-12-21T10:00:00Z", branch="claude/lead" if field else None)
        self.push(lead)
        for n in ("geology", "plants", "hub"):
            k = self.clone(n, f"claude/col-{n}", "origin/claude/lead")
            self.put(k, {f"apps/{n}/index.js": "half built\n"}, f"{n}: half built, do not ship")
            self.push(k)
        self.put(lead, {"plan.md": "the plan, second round\n", ".brain/DECISIONS.md": "- 1\n"}, "round two")
        self.push(lead)
        for n in ("geology", "plants", "hub"):   # every auxiliary chat pushes after the main chat
            k = self.base / n / "app"
            self.put(k, {f"apps/{n}/index.js": "still half built\n"}, f"{n}: more")
            self.push(k)

    def test_main_chat_is_restored_and_its_helpers_are_only_named(self):
        for field in (True, False):  # with the branch recorded in the state file, and as older projects have it
            with self.subTest(recorded=field):
                self.tearDown()
                self.setUp()
                self.fleet(field)
                new = self.clone("new", "claude/new")
                said = b.restore(new)
                self.assertIn("restored: claude/lead", said[0])
                self.assertEqual((new / "plan.md").read_text(), "the plan, second round\n")
                self.assertFalse((new / "apps").exists(), "a helper's unfinished work was merged")
                lines = "\n".join(b.open_lines(new))
                for n in ("geology", "plants", "hub"):
                    self.assertIn(f"claude/col-{n}", lines)
                self.assertNotIn("claude/lead (", lines)

    def test_finished_helpers_with_later_commits_do_not_win(self):
        # A real project: helpers stood down four days after the main chat's last word and
        # wrote to .brain last; their state file is an older copy.
        lead = self.clone("lead", "claude/lead")
        self.state(lead, "build 22", "2026-12-21T09:00:00Z")
        self.push(lead)
        k = self.clone("af1", "claude/af1", "origin/claude/lead")
        self.put(lead, {"game.js": "build 24\n"}, "build 24")
        self.state(lead, "build 24", "2026-12-21T12:00:00Z")
        self.push(lead)
        self.tick(6000)
        self.put(k, {".brain/streams/af1.md": "stands down\n", "animals.js": "x\n"}, "stands down")
        self.push(k)
        line = b.lead_line(self.clone("new", "claude/new"))
        self.assertEqual((line.name, line.source), ("claude/lead", "state file"))

    def test_registered_auxiliary_chats_are_never_a_line_of_their_own(self):
        seed = self.base / "seed" / "app"
        self.put(seed, {".brain/chats/hall.md": "---\nbranch: claude/app-hall\nstatus: open\n---\n# Hall\n",
                        ".brain/chats/README.md": "rules\n"}, "brief")
        self.push(seed)
        k = self.clone("hall", "claude/app-hall")
        self.put(k, {"hall.js": "half\n"}, "half")
        self.push(k)
        new = self.clone("new", "claude/new")
        self.assertIsNone(b.lead_line(new))
        self.assertEqual(b.restore(new), [])
        self.assertEqual(b.registered(new, "HEAD"), {"claude/app-hall": "hall"})
        self.assertIn("auxiliary chat hall", "\n".join(b.table(new)))

    def test_two_open_branches_and_no_record_merges_neither(self):
        for n in ("a", "b"):
            r = self.clone(n, f"claude/{n}")
            self.put(r, {f"{n}.js": "x\n"}, f"work {n}")
            self.push(r)
        new = self.clone("new", "claude/new")
        self.assertEqual(b.restore(new), [])
        lines = "\n".join(b.open_lines(new))
        self.assertIn("claude/a", lines)
        self.assertIn("claude/b", lines)
        self.assertIn("restored: claude/a", b.restore(new, take="claude/a")[0])  # named by the request
        self.assertTrue((new / "a.js").exists() and not (new / "b.js").exists())
        self.assertIn("no branch or snapshot called nope", b.restore(new, take="nope")[-1])

    def test_a_side_branch_with_later_work_is_called_newer(self):
        for n in ("a", "b"):
            r = self.clone(n, f"claude/{n}")
            self.put(r, {f"{n}.js": "x\n"}, f"work {n}")
            self.push(r)
        for take, left, newer in (("claude/a", "claude/b", True), ("claude/b", "claude/a", False)):
            new = self.clone("on-" + take[-1], "claude/new-" + take[-1])
            b.restore(new, take=take)
            self.state(new, "later bookkeeping", self.now())  # and a checkpoint of the brain is no newer work
            line = b.open_lines(new)[0]
            self.assertIn(f"not merged: {left} (", line)
            self.assertEqual("newer than the work here" in line, newer, line)

    def test_newer_compares_work_with_work(self):
        """A checkpoint or a merge of main on top of old work is no newer work, and what is not committed here is work of now."""
        for tip in ("checkpoint", "merge", "unsaved here"):
            with self.subTest(tip=tip):
                self.tearDown()
                self.setUp()
                side = self.clone("side", "claude/side")
                self.put(side, {"side.js": "x\n"}, "side work")
                lead = self.clone("lead", "claude/lead")
                self.put(lead, {"lead.js": "x\n"}, "later work here")
                self.push(lead)
                if tip == "merge":
                    seed = self.base / "seed" / "app"
                    self.put(seed, {".brain/x.md": "1\n"}, "main")
                    self.push(seed)
                self.tick(600)
                if tip == "checkpoint":
                    self.state(side, "later", self.now())
                elif tip == "merge":
                    self.sh(side, "fetch", "-q")
                    self.sh(side, "merge", "-q", "--no-ff", "-m", "Merge main", "origin/main")
                else:
                    self.put(side, {"side.js": "y\n"}, "newer than the last commit here")
                self.push(side)
                new = self.clone("new", "claude/new")
                b.restore(new, take="claude/lead")
                if tip == "unsaved here":
                    self.assertIn("newer than the work here", b.open_lines(new)[0])
                    (new / "lead.js").write_text("restored, not committed\n")
                self.assertNotIn("newer than the work here", b.open_lines(new)[0])
                self.assertIn("not merged: claude/side (", b.open_lines(new)[0])

    def test_an_old_branch_behind_a_newer_main_is_not_pulled_in(self):
        old = self.clone("old", "claude/old")
        self.put(old, {"old.js": "abandoned\n"}, "abandoned")
        self.push(old)
        seed = self.base / "seed" / "app"
        self.put(seed, {"app.js": "v9\n"}, "main moved on")
        self.push(seed)
        new = self.clone("new", "claude/new")
        self.assertEqual(b.restore(new), [])
        self.assertIn("claude/old", b.open_lines(new)[0])


class MergedByContent(Layout):
    def test_squashed_picked_and_bookkeeping_only_branches_say_nothing(self):
        for n in ("squash", "pick", "books"):
            r = self.clone(n, f"claude/{n}")
            self.put(r, {".brain/log/releases.jsonl": "{}\n"} if n == "books" else {f"{n}.js": "x\n"}, n)
            self.push(r)
        seed = self.base / "seed" / "app"
        self.sh(seed, "fetch", "-q")
        self.tick()
        self.sh(seed, "merge", "-q", "--squash", "origin/claude/squash")
        self.sh(seed, "commit", "-q", "-m", "squashed")
        self.sh(seed, "cherry-pick", "origin/claude/pick")
        self.push(seed)
        new = self.clone("new", "claude/new")
        self.assertEqual(b.compare(new, "HEAD", "origin/claude/squash").kind, "merged")
        self.assertEqual(b.compare(new, "HEAD", "origin/claude/pick").kind, "merged")
        self.assertEqual(b.compare(new, "HEAD", "origin/claude/books").kind, "records")
        self.assertEqual(b.open_lines(new), [])
        self.assertIn("nothing is missing", b.table(new)[-1])


    def test_a_branch_squashed_by_hand_is_not_missing_when_main_changed_its_file_again(self):
        one = self.clone("one", "claude/one")
        self.put(one, {"app.js": "v2\n", "new.js": "x\n"}, "part one")
        self.state(one, "part one", self.now(), branch="claude/one")
        self.push(one)
        seed = self.base / "seed" / "app"
        self.sh(seed, "fetch", "-q")
        self.sh(seed, "merge", "-q", "--squash", "origin/claude/one")
        self.tick()
        self.sh(seed, "commit", "-q", "-m", "Squash PR 1")
        self.put(seed, {"app.js": "v3\n"}, "the night's data")
        self.push(seed)
        new = self.clone("new", "claude/new")
        for said in (b.restore(new), b.restore(new, take="claude/one")):
            self.assertEqual(said, ["nothing to bring in from claude/one: its files stood here as it left them, and some were changed again since"])
        self.assertEqual((new / "app.js").read_text(), "v3\n")
        self.assertEqual(b.open_lines(new), [])
        self.assertIn("nothing is missing", b.table(new)[-1])
        nxt = self.clone("nxt", "claude/nxt")  # the chat after the squash, cut off before its first note
        self.put(nxt, {"b.js": "x\n"}, "part two")
        self.push(nxt)
        self.save(nxt, "s-nxt")
        self.assertIn("restored: claude/nxt", b.restore(new)[0])
        self.put(one, {"app.js": "v2, better\n"}, "worked on after the squash")  # this one is missing, and said to be
        self.state(one, "part two", self.now(), branch="claude/one")
        self.push(one)
        later = self.clone("later", "claude/later")
        self.assertIn("NOT restored: claude/one", b.restore(later)[0])


class UnsavedWork(Layout):
    def test_a_chat_cut_off_in_the_middle_of_a_merge_says_so(self):
        hall, one = self.clone("hall", "claude/hall"), self.clone("one", "claude/one")
        self.put(hall, {"app.js": "hall side\n", "hall.js": "x\n"}, "the hall")
        self.push(hall)
        self.put(one, {"app.js": "v2\n"}, "part one")
        self.state(one, "merge the hall", self.now(), branch="claude/one")
        self.push(one)
        self.sh(one, "fetch", "-q")
        self.assertNotEqual(subprocess.run(["git", "merge", "--no-edit", "origin/claude/hall"], cwd=one, capture_output=True).returncode, 0)
        self.assertIn("unsaved work pushed", self.save(one, "s-one"))
        said = "\n".join(b.restore(self.clone("two", "claude/two")))
        half = self.sh(hall, "rev-parse", "HEAD")[:12]
        self.assertIn(f"that chat was cut off in the middle of `git merge {half}`: these changes are that merge, half done", said)
        two = self.base / "two" / "app"
        (two / ".brain/REQUESTS.md").write_text("# Requests\n\n## 2026-12-22 01:00 UTC\n\nContinue\n")  # what he wrote to start this chat
        away = re.search(r"Put them away with `(git stash [^`]+)`", said).group(1)
        self.assertEqual(subprocess.run(away, shell=True, cwd=two, capture_output=True).returncode, 0)
        self.assertEqual(((two / "app.js").read_text(), (two / "hall.js").exists()), ("v2\n", False))
        self.assertIn("Continue", (two / ".brain/REQUESTS.md").read_text(), "his message stays where it is")
        again = subprocess.run(["git", "merge", "--no-edit", half], cwd=two, capture_output=True, text=True)
        self.assertIn("CONFLICT (content): Merge conflict in app.js", again.stdout)
        self.assertIn("<<<<<<<", self.sh(two, "show", "stash@{0}:app.js"), "and what was settled is in the stash")
        (one / "app.js").write_text("both\n")
        self.sh(one, "add", "-A")
        self.sh(one, "commit", "-q", "--no-edit")
        self.push(one)
        (one / "next.js").write_text("half\n")
        self.save(one, "s-one")
        said = "\n".join(b.restore(self.clone("three", "claude/three")))
        self.assertIn("restored unsaved changes, not committed yet: next.js", said)
        self.assertNotIn("in the middle of", said)

    def test_a_chat_that_only_answers_leaves_no_trace_where_the_release_branch_has_another_name(self):
        self.sh(self.base / "seed" / "app", "push", "-q", "origin", "main:master")
        self.sh(self.remote, "symbolic-ref", "HEAD", "refs/heads/master")
        self.sh(self.remote, "branch", "-q", "-D", "main")
        q = self.clone("q", "claude/q")
        (q / ".brain/project.json").unlink()
        self.sh(q, "rm", "-q", "--cached", ".brain/project.json")
        self.sh(q, "commit", "-q", "-m", "no manifest")
        self.sh(q, "push", "-q", "origin", "HEAD:master")
        self.assertEqual(self.save(q, "s-q"), "")
        self.assertEqual(self.sh(self.remote, "for-each-ref", "--format=%(refname:lstrip=2)"), "master")

    def test_unsaved_changes_come_back_uncommitted_on_the_newest_commit(self):
        one = self.clone("one", "claude/one")
        self.put(one, {"app.js": "v2\n"}, "feature")
        self.push(one)
        (one / "app.js").write_text("v3 half done\n")
        (one / "new.js").write_text("untracked\n")
        (one / "README.md").unlink()
        self.assertIn("snapshot", self.save(one, "one"))
        self.assertEqual(self.sh(one, "status", "--porcelain").splitlines(), ["D README.md", " M app.js", "?? new.js"])  # untouched
        two = self.clone("two", "claude/two")
        said = b.restore(two)
        self.assertIn("restored: claude/one", said[0])
        self.assertIn("restored unsaved changes, not committed yet", "\n".join(said))
        self.assertEqual((two / "app.js").read_text(), "v3 half done\n")
        self.assertTrue((two / "new.js").exists() and not (two / "README.md").exists())

    # On 22 December a copy of a project whose files had never arrived was saved as 2,599 deletions,
    # on the branch its main chat works on. The next "Continue" would have deleted the project's files.
    def many(self, name="many"):
        q = self.clone(name, f"claude/{name}")
        self.put(q, {f"src/{i}.js": f"{i}\n" for i in range(40)}, "forty files")
        self.push(q)
        return q

    def test_a_folder_that_was_never_filled_is_not_saved_as_deleted(self):
        one = self.many()
        for f in (one / "src").iterdir():
            f.unlink()
        (one / "app.js").write_text("a real change\n")
        said = self.save(one, "s-one")
        self.assertIn("40 files, most of this project, are missing in the folder app: not saved as deleted", said)
        self.assertIn("unsaved work pushed as a snapshot", said)
        two = self.clone("two", "claude/two")
        self.assertIn("restored unsaved changes, not committed yet: app.js", "\n".join(b.restore(two)))
        self.assertEqual(((two / "app.js").read_text(), len(list((two / "src").iterdir()))), ("a real change\n", 40))
        # nothing else changed: it is said, and nothing goes to the server
        three = self.clone("three", "claude/three", "origin/claude/many")
        self.sh(three, "rm", "-q", "-r", "--cached", ".")
        for f in [p for p in three.rglob("*") if p.is_file() and ".git/" not in str(p)]:
            f.unlink()
        self.assertIn("are missing in the folder app", self.save(three, "s-three"))
        self.assertNotIn("s-three", self.sh(self.remote, "for-each-ref", "--format=%(refname)"))

    def test_a_snapshot_of_an_empty_folder_deletes_nothing(self):
        one = self.many()  # as an earlier version of the brain saved it
        head = self.sh(one, "rev-parse", "HEAD")
        (one / "app.js").write_text("a real change\n")
        self.sh(one, "rm", "-q", "-r", "src")
        self.sh(one, "add", "app.js")
        self.tick()
        body = f"{b.MARK} [skip ci] ({self.now()})\n\nBrain-Head: {head}\nBrain-Branch: claude/many\nBrain-Folder: app\nBrain-State: unsaved\n"
        made = self.sh(one, "commit-tree", self.sh(one, "write-tree"), "-p", head, "-m", body)
        self.sh(one, "push", "-q", "origin", f"{made}:refs/heads/brain/wip/old")
        two = self.clone("two", "claude/two")
        said = "\n".join(b.restore(two))
        self.assertIn("restored unsaved changes, not committed yet: app.js", said)
        self.assertIn("40 files, most of the project, were missing in that chat's folder: they were not deleted here", said)
        self.assertEqual(len(list((two / "src").iterdir())), 40)

    def test_a_project_moved_into_another_folder_is_work(self):
        one = self.many()
        (one / "web").mkdir()
        self.sh(one, "mv", "src", "web/src")
        self.assertEqual(self.save(one, "s-one"), "unsaved work pushed as a snapshot to brain/wip/s-one")
        two = self.clone("two", "claude/two")
        b.restore(two)
        self.assertTrue((two / "web/src/7.js").exists() and not (two / "src/7.js").exists())

    def test_an_older_snapshot_never_overwrites_newer_work(self):
        one = self.clone("one", "claude/one")
        (one / "app.js").write_text("v1 edited\n")
        self.save(one, "one")
        self.put(one, {"app.js": "v2 committed\n"}, "v2")
        self.push(one)
        self.sh(one, "push", "-q", "origin", "HEAD:main")   # released, and no later save said so
        other = self.clone("other", "claude/other")
        self.put(other, {"app.js": "v3 by another chat\n"}, "v3")
        self.push(other)
        self.sh(other, "push", "-q", "origin", "HEAD:main")
        new = self.clone("new", "claude/new")
        self.assertEqual(b.restore(new), [])
        self.assertEqual(b.open_lines(new), [])
        self.assertEqual((new / "app.js").read_text(), "v3 by another chat\n")

    def test_without_a_state_file_the_newest_commit_dates_the_checkout(self):
        # The brain's own repository has no state file. 22 Dec: "Continue" there
        # brought back 252 files a chat had left lying 16 days earlier.
        seed = self.base / "seed" / "app"
        self.sh(seed, "rm", "-q", "-r", ".brain")
        self.put(seed, {"app.js": "v2\n"}, "no brain folder any more")
        self.push(seed)
        one = self.clone("one", "claude/one")
        (one / "left_over.txt").write_text("from a trial\n")
        self.save(one, "one")
        new = self.clone("new", "claude/new")
        self.assertIn("left_over.txt", "\n".join(b.restore(new)))  # nothing came after it: this is the newest work
        self.put(seed, {"app.js": "v3\n"}, "days later")
        self.push(seed)
        later = self.clone("later", "claude/later")
        self.assertEqual(b.restore(later), [])
        self.assertFalse((later / "left_over.txt").exists())
        self.assertIn("saved but not here", "\n".join(b.open_lines(later)))  # named, for him or the chat to decide

    def test_commits_that_were_never_pushed_are_found_and_restored(self):
        # A real project, 22 Dec: 54 commits of the main chat and its helpers' folders, no
        # branch pushed, all folders saved into one side branch, the older ones last.
        lead = self.clone("lead", "claude/lead")
        self.put(lead, {"look.css": "one\n"}, "look")
        base = self.sh(lead, "rev-parse", "HEAD")
        chain = None
        self.put(lead, {"look.css": "two\n"}, "look, second")
        top = self.sh(lead, "rev-parse", "HEAD")
        for head in (top, base):   # the old way: one ref, last folder wins
            self.tick()
            tree = self.sh(lead, "rev-parse", f"{head}^{{tree}}")
            parents = [y for p in (chain, head) if p for y in ("-p", p)]
            chain = self.sh(lead, "commit-tree", tree, *parents, "-m", f"{b.MARK} (2026-12-22T04:14:46Z)")
        self.sh(lead, "push", "-q", "origin", f"{chain}:refs/heads/brain/wip/old-chat")
        new = self.clone("new", "claude/new")
        line = b.lead_line(new)
        self.assertEqual((line.sha, line.unpushed), (top, True))
        said = b.restore(new)
        self.assertIn("on no branch, only in a snapshot", said[0])
        self.assertEqual((new / "look.css").read_text(), "two\n")

    def test_a_scheduled_job_on_main_does_not_hide_commits_that_were_never_pushed(self):
        # Job-search: a chat committed, was saved and cut off before its push; at noon the daily job committed to main.
        one = self.clone("one", "claude/one")
        self.state(one, "the new list", self.now(), branch="claude/one")
        self.put(one, {"half.md": "half\n"}, "half of the list")
        self.assertIn("pushed as a snapshot", self.save(one, "s-one"))
        job = self.clone("job")
        self.put(job, {"sweep.txt": "today\n"}, "Job sweep")
        self.push(job)
        new = self.clone("new", "claude/new")
        self.assertIn("restored: claude/one", b.restore(new)[0])
        self.assertTrue((new / "half.md").exists() and (new / "sweep.txt").exists())
        self.state(job, "released since", self.now(), branch="claude/other")  # a chat wrote its records on main after that save
        self.push(job)
        later = self.clone("later", "claude/later")
        self.assertEqual(b.restore(later), [])
        self.assertIn("saved but not here", b.open_lines(later)[0])

    def test_each_working_folder_has_its_own_side_branch(self):
        lead = self.clone("lead", "claude/lead")
        self.put(lead, {"a.js": "a\n"}, "a")
        self.push(lead)
        self.sh(lead, "worktree", "add", "-q", "-b", "wt/engine", str(lead.parent / "wt-engine"), "HEAD")
        (lead.parent / "wt-engine" / "engine.js").write_text("helper's work\n")
        (lead / "a.js").write_text("main chat's edit\n")
        self.save(lead, "s-1")
        self.save(lead.parent / "wt-engine", "s-1")
        refs = self.sh(self.base, "--git-dir", str(self.remote), "for-each-ref", "--format=%(refname:short)", "refs/heads/brain").split()
        self.assertEqual(sorted(refs), ["brain/wip/s-1", "brain/wip/s-1.wt-engine"])
        new = self.clone("new", "claude/new")
        said = "\n".join(b.restore(new))
        self.assertIn("a.js", said)
        self.assertEqual((new / "a.js").read_text(), "main chat's edit\n")
        self.assertFalse((new / "engine.js").exists())
        self.assertIn("folder wt-engine", "\n".join(b.open_lines(new)))

    def test_a_last_save_says_that_everything_is_pushed(self):
        one = self.clone("one", "claude/one")
        (one / "app.js").write_text("v2\n")
        self.assertIn("pushed as a snapshot", self.save(one, "one"))
        self.assertEqual(self.save(one, "one"), "")          # nothing new to push
        self.put(one, {"app.js": "v2\n"}, "v2")
        self.assertIn("pushed as a snapshot", self.save(one, "one"))  # the commit is on no branch yet
        self.push(one)
        self.assertEqual(self.save(one, "one"), "everything is committed and pushed")
        self.assertEqual(self.save(one, "one"), "")
        info = b.snapshot_info(one, "refs/remotes/origin/brain/wip/one")
        self.assertEqual((info["state"], info["branch"], info["folder"]), ("clean", "claude/one", "app"))
        self.assertIn("[skip ci]", self.sh(one, "log", "-1", "--format=%s", "origin/brain/wip/one"))
        tidy = self.clone("tidy", "claude/tidy")  # always pushes before it stops: the next chat has to know that it had the brain
        self.assertEqual(self.save(tidy, "tidy"), "", "nothing but what is released: no trace")
        self.put(tidy, {"app.js": "v3\n"}, "v3")
        self.push(tidy)
        self.assertEqual(self.save(tidy, "tidy"), "everything is committed and pushed")

    def test_secrets_installed_folders_and_big_files_stay_out(self):
        one = self.clone("one", "claude/one")
        key = "sk-ant-" + "api03-" + "a1b2c3d4e5f6g7h8"
        for path, text in {".env": "A=1\n", ".env.example": "A=\n", "cert.pem": "x\n", "node_modules/x/i.js": "x\n", "ok.js": "1\n",
                           "notes.txt": f"the key {key}\n", "app.js": f"const k = '{key}'\n"}.items():
            (one / path).parent.mkdir(parents=True, exist_ok=True)
            (one / path).write_text(text)
        (one / "video.bin").write_bytes(b"0" * (b.BIG + 1))
        os.symlink("/tmp", one / "venv")
        note = self.save(one, "one")
        saved = self.sh(one, "ls-tree", "-r", "--name-only", "origin/brain/wip/one").split()
        self.assertEqual(sorted(saved), [".brain/STATE.md", ".brain/project.json", ".env.example", "README.md", "app.js", "ok.js"])
        self.assertEqual(self.sh(one, "show", "origin/brain/wip/one:app.js"), "v1")   # its committed version
        self.assertIn("NOT saved: ", note)
        self.assertIn("may hold a secret", note)

    def test_what_could_not_be_saved_is_said_now_and_by_the_next_chat(self):
        one = self.clone("one", "claude/one")
        self.put(one, {"app.js": "v2\n"}, "feature")
        self.push(one)
        (one / "scan.bin").write_bytes(b"0" * (b.BIG + 1))
        self.assertEqual(self.save(one, "one"), "NOT saved: scan.bin (10 MB)")   # and never "everything is committed and pushed"
        self.assertEqual(self.save(one, "one"), "NOT saved: scan.bin (10 MB)")
        (one / "app.js").write_text("v3\n")
        self.assertIn("pushed as a snapshot", self.save(one, "one"))
        two = self.clone("two", "claude/two")
        said = "\n".join(b.restore(two))
        self.assertEqual((two / "app.js").read_text(), "v3\n")
        self.assertIn("never saved and are gone with its machine: scan.bin (10 MB)", said)

    def test_a_folder_of_pictures_does_not_hold_up_the_save(self):
        one = self.clone("one", "claude/one")
        for i in range(8):
            (one / f"p{i}.png").write_bytes(b"0" * (1000 + i))
        (one / "code.js").write_text("new\n")
        old, b.ALL = b.ALL, 5000
        try:
            note = self.save(one, "one")
        finally:
            b.ALL = old
        saved = self.sh(one, "ls-tree", "-r", "--name-only", "origin/brain/wip/one").split()
        self.assertIn("code.js", saved)                       # the smallest first: code always gets through
        self.assertEqual([p for p in saved if p.endswith(".png")], ["p0.png", "p1.png", "p2.png", "p3.png"])
        self.assertIn("p4.png (0 MB, more than", note)
        self.assertIn("(+1)", note)

    def test_an_interrupted_push_does_not_silence_the_next_save(self):
        one = self.clone("one", "claude/one")
        (one / "app.js").write_text("v2\n")
        self.sh(one, "remote", "set-url", "--push", "origin", "/nowhere")
        self.assertIn("NOT pushed", self.save(one, "one"))
        self.sh(one, "config", "--unset", "remote.origin.pushurl")
        self.assertIn("pushed as a snapshot", self.save(one, "one"))   # the same files, and now they are really there

    def test_a_thousand_refused_files_are_one_question_to_git(self):
        one = self.clone("one", "claude/one")
        for i in range(60):
            f = one / f"node_modules/m{i}/i.js"
            f.parent.mkdir(parents=True)
            f.write_text("x\n")
        (one / "ok.js").write_text("1\n")
        calls, real = [], b.run
        b.run = lambda project, *a, **k: calls.append(a[0]) or real(project, *a, **k)
        try:
            self.save(one, "one")
        finally:
            b.run = real
        self.assertEqual(calls.count("reset"), 1)
        self.assertLess(len(calls), 40)

    def test_his_messages_come_back_when_this_chat_already_has_some(self):
        one = self.clone("one", "claude/one")
        self.put(one, {"app.js": "v2\n"}, "feature")
        self.push(one)
        (one / ".brain/REQUESTS.md").write_text("# Requests\n\n## 2026-12-22 01:00 UTC\n\nthe gate must be oak\n")
        self.save(one, "one")
        two = self.clone("two", "claude/two")
        (two / ".brain/REQUESTS.md").write_text("# Requests\n\n## 2026-12-22 09:00 UTC\n\nContinue\n")
        b.restore(two)
        words = (two / ".brain/REQUESTS.md").read_text()
        self.assertIn("the gate must be oak", words)
        self.assertIn("Continue", words)

    def test_a_restarted_machine_finds_its_own_work(self):
        one = self.clone("one", "claude/one")
        self.put(one, {"mine.js": "x\n"}, "mine, not pushed")
        self.save(one, "same-chat")
        lead = self.clone("lead", "claude/lead")
        self.state(lead, "the main chat", "2026-12-22T10:00:00Z", branch="claude/lead")
        self.push(lead)
        back = self.clone("back", "claude/one")
        self.assertEqual(b.lead_line(back, "same-chat").name, "claude/one")
        self.assertIn("claude/one", b.restore(back, "same-chat")[0])


class Merging(Layout):
    def two_sides(self, ours, theirs):
        a = self.clone("a", "claude/a")
        self.put(a, theirs, "theirs")
        self.push(a)
        n = self.clone("n", "claude/n")
        self.put(n, ours, "ours")
        self.sh(n, "fetch", "-q")
        return n

    def test_bookkeeping_conflicts_are_joined_by_rule(self):
        feats = lambda *p: json.dumps([{"id": f"F{i + 1}", "passes": x} for i, x in enumerate(p)], indent=2) + "\n"
        seed = self.base / "seed" / "app"
        self.put(seed, {".brain/features.json": feats(False, False, True)}, "the list")
        self.push(seed)
        n = self.two_sides(
            {".brain/PROGRESS.md": "- ours\n", ".brain/checks.jsonl": "{\"id\": 1}\n{\"id\": 2}\n", ".brain/features.json": feats(True, False, False, True),
             ".brain/STATE.md": STATE.format(item="ours", sid="x", when="2026-12-21T01:00:00Z", extra=""), "ours.js": "1\n"},
            {".brain/PROGRESS.md": "- theirs\n", ".brain/checks.jsonl": "{\"id\": 1}\n{\"id\": 3}\n", ".brain/features.json": feats(False, True, True, False, False),
             ".brain/STATE.md": STATE.format(item="theirs", sid="y", when="2026-12-21T02:00:00Z", extra=""), "theirs.js": "1\n"})
        ok, why = b.merge(n, "origin/claude/a")
        self.assertTrue(ok, why)
        self.assertEqual(sorted((n / ".brain/PROGRESS.md").read_text().split("\n")[:2]), ["- ours", "- theirs"])
        self.assertEqual((n / ".brain/checks.jsonl").read_text().count("\n"), 3)     # the shared line once
        # each side finished one; the third was set back here, and stays so; the fourth was judged differently by both
        self.assertEqual([f["passes"] for f in json.loads((n / ".brain/features.json").read_text())], [True, True, False, False, False])
        self.assertIn("item: theirs", (n / ".brain/STATE.md").read_text())           # the later one
        self.assertTrue((n / "ours.js").exists() and (n / "theirs.js").exists())
        self.assertEqual(self.sh(n, "status", "--porcelain"), "")

    def test_a_conflict_in_the_work_is_undone_and_named(self):
        n = self.two_sides({"app.js": "ours\n", ".brain/PROGRESS.md": "- ours\n"}, {"app.js": "theirs\n", ".brain/PROGRESS.md": "- theirs\n"})
        head = self.sh(n, "rev-parse", "HEAD")
        said = b.restore(n, take="claude/a")
        self.assertIn("NOT restored: claude/a", said[0])
        self.assertIn("conflicts in app.js", said[0])
        self.assertIn("its changes are missing here; where that work stands (2026-12-20T10:00): item: start", said[0])
        self.assertEqual((self.sh(n, "diff", "--name-only", head, "HEAD"), self.sh(n, "status", "--porcelain")), (b.UNMERGED, ""))

    def test_the_warning_of_a_failed_merge_outlives_the_chat_that_got_it(self):
        n = self.two_sides({"app.js": "ours\n"}, {"app.js": "theirs\n"})
        self.state(n, "ours", "2026-12-20T11:00:00Z", branch="claude/n")
        self.sh(n, "checkout", "-q", "claude/n")
        self.assertIn("NOT restored: claude/a", b.restore(n, take="claude/a")[0])
        self.assertIn("NOT restored: claude/a", b.restore(n, take="claude/a")[0])
        self.assertEqual(len((n / b.UNMERGED).read_text().splitlines()), 1, "one line, however often it is tried")
        self.state(n, "goes on without it", "2026-12-22T10:00:00Z", branch="claude/n")
        self.push(n)
        later = self.clone("later", "claude/later")
        self.assertIn("restored: claude/n", b.restore(later)[0])
        said = b.open_lines(later)
        self.assertEqual(len([l for l in said if "claude/a" in l]), 1, said)
        self.assertTrue(said[0].startswith("NOT merged yet: claude/a, the main chat's earlier work ("), said)
        self.assertIn("conflicts in app.js). It is his", said[0])
        hall = self.clone("hall", "claude/app-hall", "origin/claude/n")  # a chat of the main chat, with the brain beside it
        self.put(hall, {".brain/chats/hall.md": "---\nbranch: claude/app-hall\nstatus: open\n---\n# Hall\n"}, "brief")
        self.assertEqual([l for l in b.open_lines(hall) if "claude/a" in l], [], "the main chat merges it, nobody else")
        self.sh(later, "merge", "-q", "-s", "ours", "--no-edit", "origin/claude/a")
        self.assertEqual(b.open_lines(later), [], "it is in: nothing left to say")

    def test_what_came_to_main_comes_in_although_earlier_work_did_not_merge(self):
        n = self.two_sides({"app.js": "ours\n"}, {"app.js": "theirs\n"})
        self.sh(n, "checkout", "-q", "claude/n")
        job = self.clone("job")
        self.put(job, {"data.json": "today\n"}, "the day's data")
        self.push(job)
        said = b.restore(n, take="claude/a")
        self.assertIn("NOT restored: claude/a", said[0])
        self.assertIn("took in 1 commit(s) that others put on main", said)

    def test_what_others_put_on_main_comes_in_at_the_start(self):
        # Job-search: a scheduled job commits to main every day, and a chat stays open overnight.
        n = self.clone("n", "claude/n")
        self.put(n, {"mine.js": "1\n"}, "mine")
        self.push(n)
        job = self.clone("job")
        self.put(job, {"data.json": "today\n"}, "the day's data")
        self.push(job)
        self.sh(n, "fetch", "-q")
        from engine import state
        self.assertIn("main has 1 commit(s) that are not here: `BRAIN boot --restore`", state.unrestored(n)[0])
        (n / "app.js").write_text("half\n")
        self.assertIn("app.js changed here and not committed: commit, then `git merge origin/main`", b.restore(n)[0])
        self.sh(n, "checkout", "--", "app.js")
        (n / ".brain/STATE.md").write_text("touched by boot\n")
        self.assertEqual(b.restore(n), ["took in 1 commit(s) that others put on main"])
        self.assertEqual(((n / "data.json").read_text(), b.open_lines(n), b.restore(n)), ("today\n", [], []))
        self.put(job, {"app.js": "theirs\n"}, "the other side")
        self.push(job)
        head = self.put(n, {"app.js": "ours\n"}, "this side")
        self.assertIn("main has 1 commit(s) that do not merge here by themselves: conflicts in app.js", b.restore(n)[0])
        self.assertEqual((self.sh(n, "rev-parse", "HEAD"), self.sh(n, "status", "--porcelain")), (head, ""))
        self.assertNotIn("main", " ".join(b.open_lines(n)), "main is nobody's unfinished work")

    def test_changed_files_stop_the_merge_but_a_saved_request_does_not(self):
        a = self.clone("a", "claude/a")
        self.put(a, {"a.js": "x\n", ".brain/REQUESTS.md": "# Requests\n\nold\n"}, "work")
        self.push(a)
        n = self.clone("n", "claude/n")
        (n / "app.js").write_text("edited here\n")
        self.assertIn("not restored: app.js changed here", b.restore(n, take="claude/a")[0])
        self.assertEqual((n / "app.js").read_text(), "edited here\n")
        self.sh(n, "checkout", "--", "app.js")
        (n / ".brain/STATE.md").write_text("touched by boot\n")
        self.assertIn("restored: claude/a", b.restore(n, take="claude/a")[0])

    def test_a_shallow_clone_and_an_unborn_main(self):
        a = self.clone("a", "claude/a")
        for i in range(6):
            self.put(a, {"a.js": f"{i}\n"}, f"step {i}")
        self.state(a, "step 5", "2026-12-21T10:00:00Z", branch="claude/a")
        self.push(a)
        new = self.clone("new", "claude/new", depth=1)
        self.assertEqual(self.sh(new, "rev-parse", "--is-shallow-repository"), "true")
        self.assertIn("restored: claude/a", b.restore(new)[0])
        self.assertEqual((new / "a.js").read_text(), "5\n")
        # a repository whose main does not exist yet
        empty = self.base / "empty.git"
        self.sh(self.base, "init", "-q", "--bare", "-b", "main", str(empty))
        first = self.base / "first"
        self.sh(self.base, "clone", "-q", str(empty), str(first))
        self.sh(first, "checkout", "-q", "-b", "claude/first")
        self.put(first, {"index.html": "<p>\n"}, "app")
        self.sh(first, "push", "-q", "origin", "claude/first")
        fresh = self.base / "fresh"
        self.sh(self.base, "clone", "-q", str(empty), str(fresh))
        self.assertIn("restored: claude/first", b.restore(fresh)[0])
        self.assertTrue((fresh / "index.html").exists())


class Reading(Layout):
    def test_his_first_message_does_not_keep_the_last_chats_work_away(self):
        # The list of his words is new on both sides: a hook saved "Continue" before the work was brought back.
        from engine import said
        lead = self.clone("lead", "claude/lead")
        said.add(lead, [("2026-12-20T10:10:00Z", "Build the garden shop please")])
        self.put(lead, {"shop.js": "1\n"}, "shop")
        self.state(lead, "shop", "2026-12-20T10:20:00Z", "s1")
        self.push(lead)
        new = self.clone("new", "claude/new")
        said.add(new, [("2026-12-21T10:10:00Z", "Continue with the shop now")])
        self.assertIn("restored: claude/lead", b.restore(new)[0])
        self.assertTrue((new / "shop.js").is_file())
        self.assertEqual([w for _, w in said.entries((new / said.REQUESTS).read_text())], ["Build the garden shop please", "Continue with the shop now"])

    def test_a_file_moved_out_of_the_brain_folder_counts_as_work(self):
        one = self.clone("one", "claude/one")
        self.put(one, {".brain/tool.js": "a tool\nof two lines\n"}, "tool")
        self.sh(one, "mv", ".brain/tool.js", "tool.js")
        self.assertIn("tool.js", [p for _, p in b.changed(one)])
        self.assertTrue(any(not b.is_bookkeeping(p) for _, p in b.changed(one)))

    def test_a_failed_git_command_is_not_an_empty_answer(self):
        self.assertNotEqual(b.run(self.base, "status").returncode, 0)
        self.assertEqual(b.run(self.base / "seed" / "app", "log", timeout=0.00001).returncode, 124)
        self.assertIn("could not reach the remote", self.unreachable())

    def unreachable(self):
        one = self.clone("one", "claude/one")
        self.sh(one, "remote", "set-url", "origin", str(self.base / "gone.git"))
        return b.fetch(one)


if __name__ == "__main__":
    unittest.main()
