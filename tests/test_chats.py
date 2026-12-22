"""One main chat and its auxiliary chats, in the layout he really uses: each in
its own container, sharing nothing but the project's repository."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from engine import branches as br, chats, common as c, contract, said

ROOT = Path(__file__).resolve().parents[1]
ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
BODY = """# Menu

## Goal

A menu that opens with one thumb.

## Decided

A sheet from below, because the phone is held at its foot.

## Done when

`test -f menu/index.html`
"""


def sh(cwd, *cmd, ok=True):
    r = subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, env=dict(os.environ, **ENV))
    if ok and r.returncode:
        raise AssertionError(f"{cmd}: {r.stdout}{r.stderr}")
    return r.stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name)
        env = mock.patch.dict(os.environ, {**ENV, "BRAIN_HOOK_STATE": str(self.base / "marks"), "BRAIN_SESSION_ID": "main-chat",
                                           "BRAIN_TRANSCRIPT": str(self.base / "none.jsonl")})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        role = mock.patch.object(c, "role", lambda n: {"model": "claude-x-1", "effort": "medium" if "simple" in n else "high"})
        role.start()
        self.addCleanup(role.stop)
        self.origin = self.base / "origin.git"
        sh(self.base, "git", "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.p = self.base / "work" / "garden"
        self.p.mkdir(parents=True)
        sh(self.p, "git", "init", "-q", "-b", "main")
        sh(self.p, "git", "remote", "add", "origin", str(self.origin))
        contract.init(self.p, "Garden", "software")
        (self.p / "menu").mkdir()
        (self.p / "menu" / "old.html").write_text("old\n")
        (self.p / "shared.css").write_text("a{}\n")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "start")
        sh(self.p, "git", "push", "-q", "origin", "main")
        sh(self.p, "git", "checkout", "-q", "-b", "claude/lead")

    def brain(self, *args, text=""):
        """One command as the main chat types it: (exit code, output)."""
        import argparse
        parser = argparse.ArgumentParser()
        chats.register(parser.add_subparsers())
        a = parser.parse_args(["chats", *args, "--project", str(self.p)])
        with contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.object(sys, "stdin", io.StringIO(text)):
            code = a.func(a)
        return code, out.getvalue()

    def opened(self, name="menu", paths="menu/", check="test -f menu/index.html", body=BODY):
        code, out = self.brain("new", name, "--paths", paths, "--check", check, text=body)
        self.assertEqual(code, 0, out)
        code, out = self.brain("open", name)
        self.assertEqual(code, 0, out)
        fields = json.loads(next(l for l in out.splitlines() if l.startswith("{")))
        self.assertEqual(self.brain("opened", f"{name}=session_01{name}")[0], 0)
        return fields

    def child(self, fields):
        """What the service does with those fields: a container of its own."""
        d = self.base / "containers" / fields["outcome_branch"].replace("/", "-")
        sh(self.base, "git", "clone", "-q", "-b", fields["source_revision"], str(self.origin), str(d))
        sh(d, "git", "checkout", "-q", "-b", fields["outcome_branch"])
        return d

    def push(self, d, files, message="work"):
        for name, text in files.items():
            (d / name).parent.mkdir(parents=True, exist_ok=True)
            (d / name).write_text(text)
        sh(d, "git", "add", "-A")
        sh(d, "git", "commit", "-qm", message)
        sh(d, "git", "push", "-q", "origin", "HEAD")

    def stands(self, name="menu"):
        br.fetch(self.p)
        all_ = chats.load(self.p)
        chats.look(self.p, all_)
        return chats.standing(chats.find(all_, name))


class Opening(Base):
    def test_an_unfinished_brief_opens_no_chat_and_says_what_is_missing(self):
        code, out = self.brain("new", "Menu for one thumb")
        self.assertEqual(code, 0)
        self.assertIn("brief .brain/chats/menu-for-one-thumb.md · branch claude/garden-menu-for-one-thumb · effort high", out)
        self.assertIn("still missing: no `paths`", out)
        self.assertIn("still missing: not filled in: <one or two sentences", out)
        code, out = self.brain("open")
        self.assertEqual(code, 1)
        self.assertIn("nothing opened", out)
        self.assertNotIn("claude/lead", sh(self.origin, "git", "branch"))

    def test_two_chats_may_not_own_the_same_files(self):
        self.opened()
        self.brain("new", "sheet", "--paths", "menu/sheet.js", "--check", "true", text=BODY)
        code, out = self.brain("open", "sheet")
        self.assertEqual(code, 1)
        self.assertIn("same files as menu (menu/sheet.js and menu/)", out)

    def test_open_pushes_the_brief_and_prints_every_field_of_the_new_chat(self):
        f = self.opened()
        self.assertEqual((f["model"], f["effort"], f["permission_mode"]), ("claude-x-1", "high", "auto"))
        self.assertEqual((f["source_revision"], f["outcome_branch"]), ("claude/lead", "claude/garden-menu"))
        self.assertEqual(f["title"], "Garden · Menu")
        self.assertIn("Read .brain/chats/README.md, then .brain/chats/menu.md", f["prompt"])
        there = sh(self.origin, "git", "show", "claude/lead:.brain/chats/menu.md")
        self.assertIn("A sheet from below", there)
        self.assertIn("session: session_01menu", there)
        d = self.child(f)  # everything a chat without the brain needs is in its clone
        for need in (".brain/chats/README.md", ".brain/hooks/chat.py", ".brain/look/proof.js", ".brain/look/faults.js", ".brain/.gitattributes",
                     ".claude/settings.json", "CLAUDE.md"):
            self.assertTrue((d / need).is_file(), need)
        self.assertEqual(br.registered(d, "HEAD"), {"claude/garden-menu": "menu"})

    def test_the_kit_keeps_what_the_project_wrote_and_is_added_once(self):
        (self.p / ".claude").mkdir()
        (self.p / ".claude" / "settings.json").write_text(json.dumps({"env": {"A": "1"}, "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "mine"}]}]}}))
        (self.p / "CLAUDE.md").write_text(c.read_text(self.p / "CLAUDE.md").replace("What his long projects taught", "An older text") + "\n## Ours\nTabs, never spaces.\n")
        first = contract.ensure_kit(self.p)
        self.assertIn(".brain/chats/README.md", first)
        self.assertEqual(contract.ensure_kit(self.p), [])
        s = json.loads((self.p / ".claude" / "settings.json").read_text())
        self.assertEqual(s["env"], {"A": "1"})
        self.assertEqual(s["hooks"]["Stop"][0]["hooks"][0]["command"], "mine")
        self.assertEqual(sorted(s["hooks"]), ["SessionStart", "Stop", "UserPromptSubmit"])
        text = (self.p / "CLAUDE.md").read_text()
        self.assertIn("What his long projects taught", text)
        self.assertNotIn("An older text", text)
        self.assertTrue(text.endswith("## Ours\nTabs, never spaces.\n"))
        with open(self.p / ".brain/chats/README.md", "a") as f:
            f.write("\n## Fonts\nOnly ours.\n")
        self.assertEqual(contract.refresh_kit(self.p), [])

    def test_an_auxiliary_chat_cannot_open_or_merge(self):
        d = self.child(self.opened())
        self.p = d
        for args in (["merge", "menu"], ["new", "more"], ["answer", "menu", "--text", "x"]):
            code, out = self.brain(*args)
            self.assertEqual(code, 1)
            self.assertIn("only the main chat", out)


class Following(Base):
    def test_the_board_follows_the_branch_from_opened_to_done(self):
        f = self.opened()
        self.assertEqual(self.stands(), "opened")
        d = self.child(f)
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: working\nThe sheet opens; the list is next.\n"})
        self.assertEqual(self.stands(), "working")
        self.push(d, {".brain/chats/menu/open.webp": "x"})
        self.assertEqual(self.stands(), "pictures")
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2100-01-01T00:00:00Z"}):
            self.brain("answer", "menu", "--text", "The second one, darker.")
            self.assertEqual(self.stands(), "silent")  # answered long after its last push
        self.assertIn("## Answer of", sh(self.origin, "git", "show", "claude/lead:.brain/chats/menu.md"))
        self.push(d, {".brain/chats/menu.report.md": "state: done\nThe menu opens with one thumb.\n"})
        self.assertEqual(self.stands(), "done")
        _, out = self.brain()
        self.assertIn('- menu: done · pushed 1 min ago, 3 commit(s), 1 file(s) · "The menu opens with one thumb." → `BRAIN chats merge menu`', out)
        self.assertIn("chats: done menu", chats.summary(self.p))

    def test_a_question_is_open_until_it_is_answered(self):
        d = self.child(self.opened())
        self.push(d, {".brain/chats/menu.report.md": "state: question\nLeft or right hand first? I went on with right.\n"})
        self.assertEqual(self.stands(), "question")
        code, out = self.brain("answer", "menu", text="Right. The password is hunter2222.")
        self.assertEqual(code, 0)
        self.assertIn("session_01menu", out)
        self.assertNotIn("hunter2222", (self.p / ".brain/chats/menu.md").read_text())
        with mock.patch.dict(os.environ, {"BRAIN_NOW": c.now_iso()}):
            ch = chats.load(self.p)
            chats.look(self.p, ch)
            ch[0].answered = "2100-01-01T00:00:00Z"
            self.assertEqual(chats.standing(ch[0]), "working")

    def test_a_new_main_chat_on_another_branch_tells_the_running_chats_where_answers_are(self):
        self.opened()
        _, out = self.brain("answer", "menu", "--text", "Right hand first.")
        self.assertIn("A working chat finds it after its next push", out)
        sh(self.p, "git", "checkout", "-q", "-b", "claude/lead-two")
        _, out = self.brain("answer", "menu", "--text", "Both hands.")
        self.assertIn("still looks for answers on claude/lead,", out)
        self.assertIn("git fetch -q origin claude/lead-two", out)
        there = sh(self.origin, "git", "show", "claude/lead-two:.brain/chats/menu.md")
        self.assertIn("main: claude/lead-two", there)
        _, out = self.brain("answer", "menu", "--text", "And the left one.")
        self.assertIn("A working chat finds it after its next push", out)

    def test_waiting_returns_on_news_once_and_never_for_nothing(self):
        d = self.child(self.opened())
        out = "\n".join(chats.wait(self.p, 0))
        self.assertIn("no news; still working: menu", out)
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: question\nLeft or right hand first?\n"})
        self.assertTrue(chats.wait(self.p, 10)[0].startswith("news from menu"))
        self.assertIn("no chat is working: nothing to wait for", chats.wait(self.p, 10)[0])  # shown already, nobody else works
        self.push(d, {".brain/chats/menu.report.md": "state: done\nBoth hands.\n"})
        self.assertTrue(chats.wait(self.p, 10)[0].startswith("news from menu"))

    def test_pictures_are_copied_out_to_be_opened(self):
        d = self.child(self.opened())
        (d / ".brain/chats/menu").mkdir()
        (d / ".brain/chats/menu/open.webp").write_bytes(b"RIFF\x00\xff\x01")
        self.push(d, {})
        _, out = self.brain("pictures", "menu")
        self.assertEqual(Path(out.splitlines()[0]).read_bytes(), b"RIFF\x00\xff\x01")


class Merging(Base):
    REPORT = """state: done
The menu opens with one thumb.

## He said

- 22 Dec, 1:20 am: "Make the handle wider"

## Decisions

- The handle is 48 px wide, because he asked for it.

## Lessons

- When a sheet opens, lock the page behind it, because iOS scrolls both.

## For the main chat

shared.css needs `.sheet { z-index: 5 }`.
"""

    def test_a_finished_chat_is_merged_checked_and_its_report_kept(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": self.REPORT})
        code, out = self.brain("merge")
        self.assertEqual(code, 0, out)
        self.assertIn("menu: merged, `test -f menu/index.html` passes", out)
        self.assertIn("for you: shared.css needs", out)
        self.assertTrue((self.p / "menu/index.html").is_file())
        self.assertIn("Make the handle wider", (self.p / said.REQUESTS).read_text())
        self.assertIn("in the chat menu", (self.p / said.REQUESTS).read_text())
        self.assertIn("The handle is 48 px wide", (self.p / ".brain/DECISIONS.md").read_text())
        self.assertIn("lock the page behind it", (self.p / ".brain/memory/lessons.jsonl").read_text())
        self.assertEqual(self.stands(), "merged")
        self.assertEqual(sh(self.p, "git", "status", "--porcelain"), "")
        self.assertEqual(sh(self.p, "git", "rev-parse", "HEAD"), sh(self.origin, "git", "rev-parse", "claude/lead"))
        self.assertEqual(self.brain("audit")[0], 0)
        self.push(d, {"menu/index.html": "<nav><b>", ".brain/chats/menu.report.md": self.REPORT + "\nmore\n"})
        self.assertEqual(self.stands(), "done")  # it went on after the merge: that work is not forgotten
        self.assertEqual(self.brain("audit")[0], 1)

    def test_a_red_check_leaves_the_branch_as_it_was(self):
        d = self.child(self.opened(check="echo 'Error: menu is empty'; exit 3"))
        self.push(d, {"menu/index.html": "", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        before = sh(self.p, "git", "rev-parse", "HEAD")
        code, out = self.brain("merge", "menu")
        self.assertEqual(code, 1)
        self.assertIn("Error: menu is empty", out)
        self.assertIn("the merge was undone", out)
        self.assertEqual(sh(self.p, "git", "rev-parse", "HEAD"), before)
        self.assertFalse((self.p / "menu/index.html").exists())
        code, out = self.brain("merge", "menu", "--keep")
        self.assertEqual(code, 1)
        self.assertTrue((self.p / "menu/index.html").exists())

    def test_what_is_not_done_or_not_its_own_is_not_merged_by_itself(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", "shared.css": "b{}\n", ".brain/chats/menu.report.md": "state: working\nHalf of it.\n"})
        code, out = self.brain("merge", "menu")
        self.assertEqual(code, 1)
        self.assertIn("its report says `working`", out)
        self.push(d, {".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        code, out = self.brain("merge", "menu")
        self.assertEqual(code, 1)
        self.assertIn("it changed files that are not its own: shared.css", out)
        self.assertEqual(self.brain("merge", "menu", "--force")[0], 0)
        self.assertEqual((self.p / "shared.css").read_text(), "b{}\n")

    def test_two_chats_that_both_wrote_the_projects_lists_merge_without_a_conflict(self):
        one, two = self.opened(), self.opened("list", "list/", "true")
        a, b = self.child(one), self.child(two)
        said.add(a, [("2026-12-22T03:00:00Z", "Wider handle please")], who="in the chat on claude/garden-menu")
        said.add(b, [("2026-12-22T03:00:10Z", "Sort the list by name")], who="in the chat on claude/garden-list")
        self.push(a, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": 'state: done\nAll.\n\n## He said\n\n- 21 Dec, 10:00 pm: "Wider handle please"\n'})
        self.push(b, {"list/index.html": "<ul>", ".brain/chats/list.report.md": "state: done\nAll.\n"})
        code, out = self.brain("merge")
        self.assertEqual(code, 0, out)
        text = (self.p / said.REQUESTS).read_text()
        self.assertEqual(text.count("Wider handle please"), 1)  # its hook and its report both kept it
        self.assertIn("Sort the list by name", text)

    def test_a_chat_merged_with_plain_git_counts_as_merged(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll.\n"})
        sh(self.p, "git", "fetch", "-q")
        sh(self.p, "git", "merge", "-q", "--squash", "origin/claude/garden-menu")
        sh(self.p, "git", "commit", "-qm", "menu, squashed")
        self.assertEqual(self.stands(), "merged")
        self.assertEqual(self.brain("audit")[0], 0)

    def test_uncommitted_work_of_the_main_chat_is_never_swept_into_a_merge(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll.\n"})
        (self.p / "shared.css").write_text("half done\n")
        code, out = self.brain("merge")
        self.assertEqual(code, 1)
        self.assertIn("uncommitted changes here: shared.css", out)


class NothingLeftBehind(Base):
    def test_a_branch_nobody_explains_is_named_until_it_is_merged_or_closed(self):
        d = self.base / "stray"
        sh(self.base, "git", "clone", "-q", str(self.origin), str(d))
        sh(d, "git", "checkout", "-q", "-b", "claude/forgotten")
        self.push(d, {"found.txt": "good work\n"}, "A finished thing nobody merged")
        code, out = self.brain("audit")
        self.assertEqual(code, 1)
        self.assertIn('no brief: claude/forgotten, 1 min ago, 1 file(s), "A finished thing nobody merged"', out)
        code, out = self.brain("close", "claude/forgotten", "--why", "replaced by the new menu")
        self.assertEqual(code, 0, out)
        self.assertIn("nothing was deleted", out)
        self.assertEqual(self.brain("audit")[0], 0)
        self.assertIn("claude/forgotten", sh(self.origin, "git", "branch"))


    def test_a_new_chat_gets_the_lessons_other_chats_wrote_on_their_branches(self):
        d = self.base / "older"
        sh(self.base, "git", "clone", "-q", str(self.origin), str(d))
        sh(d, "git", "checkout", "-q", "-b", "claude/older")
        rows = [{"lesson": "When the menu folder changes, rebuild the icons, because the build does not", "paths": ["menu/"]},
                {"text": "The weather service needs a pause of one second between calls"}]
        self.push(d, {".brain/memory/lessons.jsonl": "".join(json.dumps(r) + "\n" for r in rows)}, "Lessons")
        br.fetch(self.p)
        self.brain("new", "menu", "--paths", "menu/", "--check", "true", text=BODY)
        code, out = self.brain("open", "menu")
        self.assertIn("menu: 1 lesson(s) of this project added to the brief", out)
        brief = sh(self.p, "git", "show", "origin/claude/lead:.brain/chats/menu.md")
        self.assertIn("## Learned earlier\n\n- When the menu folder changes, rebuild the icons", brief)
        self.assertNotIn("weather", brief)
        self.assertIn("weather", sh(self.p, "git", "show", "origin/claude/lead:.brain/memory/lessons.jsonl"), "every lesson is kept")

    def test_the_handover_names_what_the_next_main_chat_takes_over(self):
        from engine import state
        self.opened()
        d = self.base / "stray"
        sh(self.base, "git", "clone", "-q", str(self.origin), str(d))
        sh(d, "git", "checkout", "-q", "-b", "claude/forgotten")
        self.push(d, {"found.txt": "good work\n"}, "A finished thing nobody merged")
        br.fetch(self.p)
        said_ = "\n".join(state.open_elsewhere(self.p))
        self.assertIn("Auxiliary chats: opened menu", said_)
        self.assertIn("claude/forgotten (A finished thing nobody merged)", said_)


class TheBrainsTextsInTheProject(Base):
    """A project keeps the block, the common brief and the hook of the brain it
    was set up with; its auxiliary chats read only those."""

    def boot(self):
        import argparse
        from engine import detect
        with contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.object(c, "BRAIN_ROOT", self.brain_dir()):
            detect.cmd_boot(argparse.Namespace(request="Continue", name=None, project=str(self.p), restore=True, take=None))
        return out.getvalue()

    def brain_dir(self):
        d = self.base / "work" / "Claude-Brain"
        if not d.exists():
            (d / "memory").mkdir(parents=True)
            (d / "VERSION.json").write_text((ROOT / "VERSION.json").read_text())
            (d / "memory" / "models.json").write_text((ROOT / "memory" / "models.json").read_text())
        return d

    def age(self):
        f = self.p / "CLAUDE.md"
        text = f.read_text()
        self.assertIn(contract.BEGIN, text)
        i, j = text.index(contract.BEGIN), text.index(contract.END)
        f.write_text("# His own notes\n\n" + text[:i] + contract.BEGIN + "\nold words\n" + text[j:] + "\nHis last line.\n")
        sh(self.p, "git", "commit", "-qam", "old block")
        return f

    def test_a_main_chat_brings_them_up_to_date_and_keeps_his_own_lines(self):
        f = self.age()
        (self.p / "shared.css").write_text("half done\n")
        self.assertIn("are now up to date: CLAUDE.md", self.boot())
        text = f.read_text()
        self.assertNotIn("old words", text)
        self.assertTrue(text.startswith("# His own notes") and text.rstrip().endswith("His last line."))
        self.assertEqual(sh(self.p, "git", "show", "--name-only", "--format=%s", "HEAD").split("\n")[-1], "CLAUDE.md")
        self.assertIn("shared.css", sh(self.p, "git", "status", "--short"), "somebody's unfinished work is not committed with it")
        self.assertNotIn("are now up to date", self.boot())

    def test_nothing_is_touched_in_an_auxiliary_chat_on_main_or_while_somebody_edits_them(self):
        f = self.age()
        sh(self.p, "git", "push", "-q", "origin", "HEAD:main", "HEAD")
        f.write_text(f.read_text() + "typing\n")
        self.assertEqual(contract.update_texts(self.p), "")
        sh(self.p, "git", "checkout", "-q", "--", "CLAUDE.md")
        sh(self.p, "git", "checkout", "-q", "main")
        sh(self.p, "git", "reset", "-q", "--hard", "claude/lead")
        self.assertEqual(contract.update_texts(self.p), "")
        sh(self.p, "git", "checkout", "-q", "claude/lead")
        self.assertTrue(contract.update_texts(self.p))

    def test_a_setting_that_compacts_too_early_is_named_once(self):
        from engine import detect
        f = self.p / ".claude" / "settings.json"
        f.parent.mkdir(exist_ok=True)
        for text, said_ in (('{"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "250000"}}', True), ('{"autoCompactWindow": 200000}', True),
                            ('{"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "400000"}}', False), ('{"env": []}', False), ("{broken", False), ("{}", False)):
            f.write_text(text)
            self.assertEqual("compact too early" in detect.early_compaction(self.p), said_, text)


class TheProjectsOwnHook(Base):
    def run_hook(self, d, **payload):
        r = subprocess.run([sys.executable, str(d / ".brain/hooks/chat.py")], input=json.dumps(payload), capture_output=True, text=True, cwd=d)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return r.stdout

    def test_his_words_in_an_auxiliary_chat_reach_the_projects_list(self):
        d = self.child(self.opened())
        self.run_hook(d, hook_event_name="UserPromptSubmit", prompt=chats.first_message(self.p, chats.load(self.p)[0]))
        self.run_hook(d, hook_event_name="UserPromptSubmit", prompt="<task-notification>x</task-notification>")
        self.assertFalse((d / said.REQUESTS).exists())
        self.run_hook(d, hook_event_name="UserPromptSubmit", prompt="Make the handle wider, the password is hunter2222")
        text = (d / said.REQUESTS).read_text()
        self.assertIn("Make the handle wider", text)
        self.assertNotIn("hunter2222", text)
        self.assertRegex(text, r"## \d{4}-\d\d-\d\d \d\d:\d\d UTC \(\d+:\d\d [ap]m Miami, in the chat on claude/garden-menu\)")
        self.assertEqual(len(said.entries(text)), 1)
        self.assertEqual(self.run_hook(d, hook_event_name="SessionStart", source="startup"), "")
        self.assertIn("your brief `.brain/chats/menu.md`", self.run_hook(d, hook_event_name="SessionStart", source="compact"))
        self.assertEqual(self.run_hook(d, nonsense=1), "")

    def test_it_removes_the_same_secrets_as_the_engine(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("chat_hook", ROOT / "contract/template/.brain/hooks/chat.py")
        hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(hook)
        for text in ("use sk-ant-abcdefghijklmnop123456 now", "vcp_abcdefghij1234567890", "AIzaSyA1234567890abcdefghijklmnopqrstuv", "wk_live_ABC123def456",
                     "postgres://me:pa55word@host/db", "a1b2c3d4" * 6, "the password is hunter2222", 'my api key: "zz-top-1234"', "ghp_abcdefghijklmnop1234"):
            self.assertIn("[secret removed]", hook.clean(text), text)
            self.assertIn("[secret removed]", c.strip_secrets(text), text)
        for text in ("Build a site for my-company-website please", "the secret to good design is patience", "sort the tokens by name"):
            self.assertEqual(hook.clean(text), text)
            self.assertEqual(c.strip_secrets(text), text)
        moment = "2026-07-04T16:05:00Z"
        self.assertEqual(hook.miami(said.parse_time(moment)), "12:05 pm")


if __name__ == "__main__":
    unittest.main()
