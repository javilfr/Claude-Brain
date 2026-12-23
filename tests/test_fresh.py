"""A chat that stays open for days gets the brain's newer versions, told once
what to read again (`engine/fresh.py`). Through the real command line, on a
copy of this brain with a bare remote of its own."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.test_learn import note

ROOT = Path(__file__).resolve().parents[1]
LEFT_OUT = (".git", "__pycache__", "*.pyc", "node_modules", "evals", "tests", "docs", "site", "inbox", "deltas", "digest", "stats")
RULE = "- A rule of his from another chat."


def git(cwd, *args, check=True) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=check).stdout.strip()


class Fresh(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.made = tempfile.TemporaryDirectory()
        # A cloud container signs every commit through a service, and that can hang: nothing here uses its settings.
        settings = Path(cls.made.name) / "gitconfig"
        settings.write_text("[user]\n name = t\n email = t@example.invalid\n[init]\n defaultBranch = main\n[advice]\n detachedHead = false\n")
        cls.own = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(settings)})
        cls.own.start()
        cls.seed = Path(cls.made.name) / "seed"
        shutil.copytree(ROOT, cls.seed, ignore=shutil.ignore_patterns(*LEFT_OUT))
        (cls.seed / "learning/manifest.jsonl").unlink(missing_ok=True)
        git(cls.seed, "init", "-q", "-b", "main")
        git(cls.seed, "add", "-A")
        git(cls.seed, "commit", "-qm", "the brain")

    @classmethod
    def tearDownClass(cls):
        cls.own.stop()
        cls.made.cleanup()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "BRAIN_PROJECT", "BRAIN_HANDS_OFF", "BRAIN_FROM")}
        self.env |= {"BRAIN_SESSION_ID": "days", "BRAIN_TRANSCRIPT": str(self.ws / "none.jsonl"), "BRAIN_HOOK_STATE": str(self.ws / "marks")}
        self.remote = self.ws / "remotes/brain.git"
        git(self.ws, "clone", "-q", "--bare", str(self.seed), str(self.remote))
        self.brain = self.ws / "home/Claude-Brain"
        git(self.ws, "clone", "-q", str(self.remote), str(self.brain))
        git(self.brain, "checkout", "-q", "--no-track", "-b", "claude/long-project")
        self.project = self.ws / "home/shells"
        git(self.ws, "init", "-q", "--bare", "-b", "main", str(self.ws / "remotes/shells.git"))
        git(self.ws, "clone", "-q", str(self.ws / "remotes/shells.git"), str(self.project))
        git(self.project, "checkout", "-q", "-b", "claude/lead")
        self.brain_cmd("init", str(self.project), "--family", "software", "--title", "Shells")
        git(self.project, "add", "-A")
        git(self.project, "commit", "-qm", "start", check=False)
        git(self.project, "push", "-q", "origin", "claude/lead", "claude/lead:main")

    def brain_cmd(self, *args, code=0) -> str:
        r = subprocess.run([sys.executable, str(self.brain / "bin/brain"), *args], cwd=self.ws / "home", capture_output=True, text=True, env=self.env)
        self.assertEqual(r.returncode, code, f"{args}\n{r.stdout}\n{r.stderr}")
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout

    def python(self, code: str, *args) -> str:
        """A few lines run inside this chat's copy of the brain."""
        r = subprocess.run([sys.executable, "-c", "import json, sys; sys.path.insert(0, sys.argv[1]); from engine import common as c, land, learn, ledger\n" + code,
                            str(self.brain), *args], cwd=self.ws / "home", capture_output=True, text=True, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def close(self, **said) -> dict:
        """The cost record that `brain close` and the end of a turn write, as the next one finds it."""
        return json.loads(self.python("ledger.capture(c.BRAIN_ROOT, 'days', None, None, None, **json.loads(sys.argv[2]))\n"
                                      "print(json.dumps([r for r in learn.pending_session_records(c.BRAIN_ROOT, 'days') if r['kind'] == 'ledger']))", json.dumps(said)))

    def records(self, lesson: str) -> None:
        """What a lesson noted in this chat leaves in its inbox file."""
        self.python("c.append_jsonl(learn._writable_session_file(c.BRAIN_ROOT, 'days'), learn.with_id(json.loads(sys.argv[2])))", json.dumps(note(lesson)))

    def inbox(self) -> dict[str, str]:
        return {p.name: p.read_text(encoding="utf-8") for p in (self.brain / "learning/inbox").glob("*.jsonl")}

    def on_main(self, change, message="better") -> str:
        """Another chat changes the brain and releases it."""
        other = self.ws / "other"
        shutil.rmtree(other, ignore_errors=True)
        git(self.ws, "clone", "-q", str(self.remote), str(other))
        change(other)
        git(other, "add", "-A", "-f")
        git(other, "commit", "-qm", message)
        git(other, "push", "-q", "origin", "main")
        return git(other, "rev-parse", "HEAD")

    @staticmethod
    def better(brain: Path) -> None:
        for rel, line in (("CLAUDE.md", "A new line."), (".claude/rules/owner.md", RULE), (".claude/skills/brain-chats/SKILL.md", "One more thing.")):
            p = brain / rel
            p.write_text(p.read_text(encoding="utf-8").rstrip("\n") + "\n" + line + "\n", encoding="utf-8")
        p = brain / "engine/state.py"   # the program itself is another one too
        p.write_text(p.read_text(encoding="utf-8").replace('print("Before the next edit read again', 'print("THE NEW PROGRAM. Before the next edit read again'), encoding="utf-8")

    def stands_on(self) -> str:
        return git(self.brain, "rev-parse", "HEAD")

    def test_after_a_compaction_it_works_with_the_newest_and_says_once_what_to_read_again(self):
        self.assertNotIn("brought up to date", self.brain_cmd("resume"), "nothing is newer yet")
        gone = git(self.brain, "grep", "-h", "-m1", "^- ", "--", ".claude/rules/owner.md")
        new = self.on_main(lambda b: (self.better(b), (b / ".claude/rules/owner.md").write_text(
            (b / ".claude/rules/owner.md").read_text(encoding="utf-8").replace(gone + "\n", ""), encoding="utf-8")))
        said = self.brain_cmd("resume")
        self.assertEqual(self.stands_on(), new)
        self.assertTrue(said.startswith("the brain here was brought up to date (1 commits)"), said)
        self.assertIn(f"read this again now, it has changed: {self.brain}/CLAUDE.md", said)
        self.assertIn("go on working by it: brain-chats\n", said)
        self.assertIn("his standing rule, new for you: A rule of his from another chat.", said)
        self.assertIn("no longer his rule: " + gone[2:], said)
        self.assertIn("THE NEW PROGRAM", said, "the new program did the work, not the one that was loaded")
        self.assertIn("shells on claude/lead", said)
        self.assertEqual(git(self.brain, "status", "--porcelain"), "")
        again = self.brain_cmd("resume")
        self.assertNotIn("brought up to date", again)
        self.assertNotIn("new for you", again)

    def test_continue_and_a_new_round_of_chats_do_it_too_and_other_commands_do_not(self):
        new = self.on_main(self.better)
        for words in (("save",), ("status",), ("checkpoint", "--item", "x")):
            self.brain_cmd(*words)
        self.assertNotEqual(self.stands_on(), new, "in the middle of work nothing changes under a chat")
        self.assertIn("read this again now", self.brain_cmd("boot", "--restore", "Continue"))
        self.assertEqual(self.stands_on(), new)
        newer = self.on_main(lambda b: (b / "engine/note.txt").write_text("x"))
        said = self.brain_cmd("chats", "open", code=1)   # no brief is planned
        self.assertIn("nothing you have read of it has changed", said)
        self.assertIn("no planned brief", said)
        self.assertEqual(self.stands_on(), newer)

    def test_a_brain_somebody_is_working_on_is_left_alone(self):
        self.on_main(self.better)
        before = self.stands_on()
        p = self.brain / "README.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nMine.\n", encoding="utf-8")
        said = self.brain_cmd("resume")
        self.assertRegex(said, r"^note: this copy of the brain stays at its version of .+ ago: it has changes of its own \(README\.md\)\. .*release yours, or take away")
        self.assertIn("shells on claude/lead", said, "the command itself goes on")
        self.assertEqual(self.stands_on(), before)
        git(self.brain, "commit", "-qam", "mine")
        self.assertIn("it has changes of its own (README.md)", self.brain_cmd("resume"))
        self.assertIn("Mine.", p.read_text(encoding="utf-8"))
        git(self.brain, "checkout", "-q", "--detach", before)   # a trial that pins one version
        self.assertNotIn("this copy of the brain", self.brain_cmd("resume"))
        self.assertEqual(self.stands_on(), before)

    def test_a_repair_made_here_that_main_has_by_now_holds_nothing_back(self):
        def repair(b: Path) -> None:
            (b / "README.md").write_text((b / "README.md").read_text() + "\nA repair both of them made.\n")

        repair(self.brain)
        git(self.brain, "commit", "-q", "-am", "repaired here")
        self.on_main(lambda b: (repair(b), self.better(b)))
        said = self.brain_cmd("resume")
        self.assertNotIn("changes of its own", said)
        self.assertEqual(self.stands_on(), git(self.brain, "rev-parse", "origin/main"))

    def test_a_repair_main_has_only_in_part_still_holds_it(self):
        def repair(b: Path, more: str = "") -> None:
            (b / "README.md").write_text((b / "README.md").read_text() + "\nA repair both of them made.\n" + more)

        repair(self.brain, "And a sentence only this chat has.\n")
        git(self.brain, "commit", "-q", "-am", "repaired here")
        here = self.stands_on()
        self.on_main(repair)
        self.assertIn("take main's with `git reset --keep origin/main`", self.brain_cmd("resume"))
        self.assertEqual(self.stands_on(), here)
        (self.brain / "README.md").write_text("not committed\n")
        self.assertIn("it has changes of its own (README.md)", self.brain_cmd("resume"))

    def test_what_the_chat_recorded_is_kept_and_leaves_no_branch_behind(self):
        self.records("Pin library versions in the lockfile before a long build")
        self.on_main(self.better)
        self.brain_cmd("resume")   # lands the note, and takes it in again with everything else
        self.assertIn("Pin library versions", git(self.remote, "grep", "-h", "Pin library", "main", "--", "learning/inbox"))
        self.records("Screenshot phone layouts before a review")
        self.on_main(lambda b: (b / "engine/note.txt").write_text("x"))
        self.brain_cmd("checkpoint", "--item", "x", "--push")
        self.assertEqual(git(self.brain, "status", "--porcelain"), "")
        self.assertIn("brought up to date", self.brain_cmd("resume"), "records of its own do not hold it back")
        on = git(self.remote, "grep", "-h", "-c", "", "main", "--", "learning/inbox")
        self.assertEqual(on.split(), ["1", "1"], "two notes, each once")
        self.assertEqual(git(self.remote, "for-each-ref", "--format=%(refname:short)", "refs/heads"), "main", "no side branch in the public repository")
        self.assertEqual(git(self.brain, "status", "--porcelain"), "")

    def test_a_record_kept_on_this_chats_own_branch_does_not_hold_it_back(self):
        self.records("Pin library versions in the lockfile before a long build")
        hook = self.remote / "hooks/pre-receive"
        hook.write_text('#!/bin/sh\nwhile read a b ref; do [ "$ref" = refs/heads/main ] && exit 1; done; exit 0\n')
        hook.chmod(0o755)
        self.brain_cmd("checkpoint", "--item", "x", "--push")
        self.assertIn("claude/long-project", git(self.remote, "for-each-ref", "--format=%(refname:short)", "refs/heads"))
        hook.unlink()
        self.on_main(self.better)
        self.assertIn("read this again now", self.brain_cmd("resume"))
        self.assertIn("Pin library versions", git(self.remote, "grep", "-h", "Pin library", "main", "--", "learning/inbox"))
        self.assertNotIn("not pushed", self.brain_cmd("handover"), "the commits of main are nobody's unsaved work")

    def test_a_file_in_the_way_and_no_network_stop_nothing(self):
        self.records("Pin library versions in the lockfile before a long build")
        before, had = self.stands_on(), self.inbox()
        self.on_main(lambda b: (b / "SOMETHING.txt").write_text("theirs"))
        (self.brain / "SOMETHING.txt").write_text("mine")
        said = self.brain_cmd("resume")
        self.assertRegex(said, r"^note: this copy of the brain stays at its version of .+ ago: .*SOMETHING\.txt")
        self.assertIn("shells on claude/lead", said)
        self.assertEqual((self.brain / "SOMETHING.txt").read_text(), "mine")
        self.assertEqual((self.stands_on(), self.inbox()), (before, had), "what the chat recorded is still here too")
        self.remote.rename(self.ws / "gone.git")
        self.assertIn("shells on claude/lead", self.brain_cmd("resume"))

    def test_a_new_part_of_the_brain_that_somebody_writes_here_counts_as_their_work(self):
        self.on_main(self.better)
        before = self.stands_on()
        (self.brain / "engine/newthing.py").write_text("# hours of work\n")
        self.assertIn("it has changes of its own (engine/newthing.py)", self.brain_cmd("resume"))
        self.assertEqual(self.stands_on(), before)

    def test_files_that_only_lie_around_do_not_keep_a_chat_on_the_old_version(self):
        self.on_main(self.better)
        stray = (".claude/settings.local.json", ".claude/scheduled_tasks.json", ".claude/scheduled_tasks.lock", "docs/picture.png", "evals/results/run.json",
                 "kits/look/node_modules/thing/index.js", "kits/look/package-lock.json", "site/.vercel/project.json", "engine/note.txt")
        for rel in stray:
            (self.brain / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.brain / rel).write_text("{}\n")
        self.assertIn("read this again now", self.brain_cmd("resume"))
        self.assertTrue(all((self.brain / rel).read_text() == "{}\n" for rel in stray), "and they still lie there")

    def test_a_module_of_the_projects_own_does_not_stop_the_update(self):
        """A data project has a `random.py`; the new version was tried in the chat's folder and took it for Python's."""
        self.on_main(self.better)
        for name in ("random.py", "token.py", "statistics.py"):
            (self.project / name).write_text("X = 1\n")
        r = subprocess.run([sys.executable, str(self.brain / "bin/brain"), "resume"], cwd=self.project, capture_output=True, text=True, env=self.env)
        self.assertTrue(r.stdout.startswith("the brain here was brought up to date (1 commits)"), r.stdout + r.stderr)

    def test_a_command_that_is_stopped_leaves_a_brain_that_starts_and_the_news_for_the_next_one(self):
        before, seen, good = self.stands_on(), self.ws / "it-is-tried", (self.brain / "engine/state.py").read_text(encoding="utf-8")
        self.on_main(lambda b: (b / "engine/state.py").write_text(f"open({str(seen)!r}, 'w').close()\nimport time\ntime.sleep(60)\n", encoding="utf-8"))
        running = subprocess.Popen([sys.executable, str(self.brain / "bin/brain"), "resume"], cwd=self.ws / "home", env=self.env,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(400):
            if seen.exists():
                break
            time.sleep(0.05)
        self.assertTrue(seen.exists(), "the new version was never tried")
        self.assertEqual((self.stands_on(), git(self.brain, "status", "--porcelain")), (before, ""), "it is tried somewhere else, not here")
        os.killpg(running.pid, 9)
        running.wait()
        self.assertEqual((self.brain / "engine/state.py").read_text(encoding="utf-8"), good)
        new = self.on_main(lambda b: ((b / "engine/state.py").write_text(good, encoding="utf-8"), self.better(b)))
        self.python("from engine import fresh; print(fresh.update(c.BRAIN_ROOT))")   # stopped after the switch: nobody was told
        self.assertEqual(self.stands_on(), new)
        self.assertNotIn("new for you", self.brain_cmd("status"), "only where a new stretch of work begins")
        self.assertIn("his standing rule, new for you: A rule of his from another chat.", self.brain_cmd("resume"))
        self.assertNotIn("new for you", self.brain_cmd("resume"))

    def test_a_version_that_does_not_start_is_not_taken_and_its_repair_is(self):
        """One faulty push to the brain's ``main`` would have ended every open main chat for good."""
        self.records("Pin library versions in the lockfile before a long build")
        before, had = self.stands_on(), self.inbox()
        good = {n: (ROOT / n).read_text(encoding="utf-8") for n in ("engine/common.py", "engine/week.py", "bin/brain")}
        for name, broken in (("engine/common.py", "def broken(:\n"), ("engine/week.py", "import a_module_nobody_has\n"), ("bin/brain", "raise SystemExit('no')\n")):
            self.on_main(lambda b: [(b / n).write_text(broken if n == name else text, encoding="utf-8") for n, text in good.items()])
            said = self.brain_cmd("resume")
            self.assertRegex(said, r"^note: this copy of the brain stays at its version of .+ ago: the newest one does not start here \(.+\)", name)
            self.assertIn("shells on claude/lead", said, "the command goes on with the program that works")
            self.assertEqual((self.stands_on(), self.inbox(), git(self.brain, "status", "--porcelain", "--untracked-files=no")), (before, had, ""), name)
        repaired = self.on_main(lambda b: [(b / n).write_text(text, encoding="utf-8") for n, text in good.items()])
        self.assertIn("brought up to date (5 commits)", self.brain_cmd("resume"), "three broken ones, its repair and the note of this chat")
        self.assertEqual(self.stands_on(), repaired)

    def test_what_is_said_after_an_update_replaces_what_was_said_before_it(self):
        for n, said in enumerate(({"tier": 3, "outcome": "one", "classes": ["software.fix"]}, {"tier": 2, "outcome": "two"}, {"tier": 3, "outcome": "three"})):
            self.assertEqual([r["outcome"] for r in self.close(**said)], [said["outcome"]])
            self.on_main(lambda b: (b / "engine/note.txt").write_text(str(n)))
            self.assertIn("brought up to date", self.brain_cmd("resume"))
        now = self.close()   # the end of a turn: it repeats nothing and keeps what was said last
        self.assertEqual([(r["tier"], r["outcome"], r["classes"]) for r in now], [(3, "three", ["software.fix"])])
        self.assertEqual(len(self.inbox()), 4, "a file that is on main is never written again")
        rows = self.python("d, _ = learn.build_consolidation(c.BRAIN_ROOT); w = learn.Workspace(c.BRAIN_ROOT)\n"
                           "[w.apply_op(o, d['at']) for o in d['ops']]\n"
                           "print(json.dumps([json.loads(l) for f, t in w.text.items() if f.startswith('stats/ledger/') for l in t.splitlines()]))")
        self.assertEqual([r["outcome"] for r in json.loads(rows) if r["session"] == "days"], ["three"])

    def test_what_the_radar_has_seen_here_is_not_shown_again(self):
        path = self.brain / "learning/radar/state.json"
        state = json.loads(path.read_text(encoding="utf-8"))
        name, other = sorted(state)[:2]
        state[name]["seen"].append("seen-here")
        state["only-here"] = {"hash": "h", "seen": ["x"]}
        path.write_text(json.dumps(state), encoding="utf-8")
        def theirs(b):
            f = b / "learning/radar/state.json"
            s = json.loads(f.read_text(encoding="utf-8"))
            s[name]["seen"].append("seen-there")
            s[other]["hash"] = "newer"
            f.write_text(json.dumps(s), encoding="utf-8")
        self.on_main(theirs)
        self.assertIn("brought up to date", self.brain_cmd("resume"))
        now = json.loads(path.read_text(encoding="utf-8"))
        self.assertLessEqual({"seen-here", "seen-there"}, set(now[name]["seen"]))
        self.assertEqual((now[other]["hash"], now["only-here"]["seen"]), ("newer", ["x"]))
        path.write_text("not json at all", encoding="utf-8")   # a write cut off in the middle
        self.on_main(self.better)
        self.assertIn("brought up to date", self.brain_cmd("resume"))
        self.assertIn(name, json.loads(path.read_text(encoding="utf-8")))

    def test_every_page_that_changed_is_named(self):
        many = [f"method/dod/part-{n}.md" for n in range(9)]
        def more(b):
            for rel in ("method/dod/screen.md", ".claude/agents/reviewer.md", ".claude/hooks/README.md", *many):
                p = b / rel
                p.write_text((p.read_text(encoding="utf-8") if p.exists() else "") + "\nOne more line.\n", encoding="utf-8")
        self.on_main(more)
        said = self.brain_cmd("resume")
        self.assertIn("also changed, read again what you work by: .claude/agents/reviewer.md, " + ", ".join(many) + ", method/dod/screen.md\n", said)
        self.assertNotIn("nothing you have read", said)

    def test_with_only_the_brain_attached_the_brain_is_the_work(self):
        self.on_main(self.better)
        before = self.stands_on()
        shutil.rmtree(self.project)
        self.assertNotIn("brought up to date", self.brain_cmd("boot", "How does the brain work?"))
        self.assertEqual(self.stands_on(), before)

    def test_the_project_gets_the_texts_of_the_newer_brain(self):
        def longer(b):
            p = b / "contract/template/.brain/chats/README.md"
            text = p.read_text(encoding="utf-8")
            line = next(l for l in text.splitlines() if l.startswith("- Invent nothing"))
            p.write_text(text.replace(line, line + "\n- One more line for every auxiliary chat."), encoding="utf-8")
        self.brain_cmd("chats", "new", "area", "--paths", "src/area/", "--check", "true")
        self.brain_cmd("chats", "open", code=1)   # its brief is not written yet, but the common part is there now
        self.on_main(longer)
        self.brain_cmd("resume")
        self.assertIn("One more line for every auxiliary chat.", (self.project / ".brain/chats/README.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((self.project / ".brain/project.json").read_text(encoding="utf-8"))["project"]["title"], "Shells")


if __name__ == "__main__":
    unittest.main()
