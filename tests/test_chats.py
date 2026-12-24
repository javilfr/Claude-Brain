"""One main chat and its auxiliary chats, in the layout he really uses: each in
its own container, sharing nothing but the project's repository."""
import contextlib
import datetime as dt
import io
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from engine import branches as br, chats, common as c, contract, said, state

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


TAUGHT = next(l for l in c.read_text(contract.TEMPLATE / "CLAUDE.stub.md").splitlines() if l.startswith("What his long projects taught"))
OLD = "This project is built with Claude Brain, contract v1. Its state, plan and decisions live in `.brain/`."  # from an earlier block


def still(text: str) -> str:
    """Without the minutes: on a busy machine a test takes longer than one."""
    return re.sub(r"\b\d+ (min|h) ago", "N min ago", text)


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
        self.assertEqual((code, "  complete: `BRAIN chats open " in out), (0, True), out)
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

    def later(self, seconds):
        """The clock of every container, moved on."""
        t = c.now() + dt.timedelta(seconds=seconds)
        return mock.patch.dict(os.environ, {"BRAIN_NOW": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "GIT_COMMITTER_DATE": f"{int(t.timestamp())} +0000"})

    def looked(self):
        br.fetch(self.p)
        all_ = chats.load(self.p)
        chats.look(self.p, all_)
        return all_

    def stands(self, name="menu"):
        return chats.standing(chats.find(self.looked(), name))


class Opening(Base):
    def test_a_line_left_open_does_not_hold_a_new_brief_up(self):
        # A chat's tool leaves one when a call holds several commands: the brief was waited for until the tool gave up.
        near, far = socket.socketpair()
        with near, far:
            got = subprocess.run([sys.executable, str(ROOT / "bin/brain"), "chats", "new", "menu", "--paths", "menu/", "--check", "true", "--project", str(self.p)],
                                 stdin=near, capture_output=True, text=True, timeout=60)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertIn("still missing", got.stdout)

    def test_a_text_is_taken_in_whole_however_it_is_handed_over(self):
        read = [sys.executable, "-c", f"import sys; sys.path.insert(0, {str(ROOT)!r}); from engine import common as c; print(repr(c.handed_over(wait=.5, pipe=3)))"]
        long = "Ñandú, 18 €\n" * 20000
        self.assertEqual(subprocess.run(read, input=long.encode(), capture_output=True).stdout.decode().strip(), repr(long.strip()))
        (self.base / "text").write_text(long, encoding="utf-8")
        with open(self.base / "text", "rb") as f:
            self.assertEqual(subprocess.run(read, stdin=f, capture_output=True).stdout.decode().strip(), repr(long.strip()))
        self.assertEqual(subprocess.run(read, stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout, "''\n")
        slow = subprocess.Popen(read, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)  # its writer thinks for longer than an open line gets
        time.sleep(1.5)
        slow.stdin.write("late")
        slow.stdin.flush()       # and never closes
        self.assertEqual(slow.stdout.read(), "'late'\n")
        slow.stdin.close()
        slow.stdout.close()
        slow.wait()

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

    def test_a_brief_opened_from_main_takes_nothing_unchecked_online(self):
        """A new project stands on main: opening a chat there pushed all that main held here, and "go back" then brought back the red version."""
        sh(self.p, "git", "switch", "-q", "main")
        self.brain("new", "menu", "--paths", "menu/", "--check", "true", text=BODY)
        (self.p / "shared.css").write_text("half\n")
        sh(self.p, "git", "commit", "-qam", "not checked")
        for command in (("open", "menu"), ("close", "menu", "--why", "x")):
            code, out = self.brain(*command)
            self.assertEqual((code, sh(self.origin, "git", "show", "main:shared.css")), (1, "a{}"), out)
            self.assertIn("`git switch -c claude/<short name>`", out)
        self.assertNotIn("{", out)
        sh(self.p, "git", "switch", "-qc", "claude/two")
        self.brain("new", "boats", "--paths", "boats/", "--check", "true", text=BODY.replace("# Menu", "# Boats"))
        code, out = self.brain("open", "boats")
        self.assertEqual((code, sh(self.origin, "git", "show", "main:shared.css")), (0, "a{}"), out)
        self.assertIn("main: claude/two", sh(self.origin, "git", "show", "claude/two:.brain/chats/boats.md"))

    def test_the_share_of_the_week_is_said_before_the_chats_are_opened(self):
        from engine import week
        self.brain("new", "menu", "--paths", "menu/", "--check", "true", text=BODY)
        with mock.patch.object(week, "read", return_value={"used": 0.91, "resets": 1798074000}):
            lines = self.brain("open", "menu")[1].splitlines()
        at = next(i for i, l in enumerate(lines) if l.startswith("the week: 91%"))
        self.assertLess(at, next(i for i, l in enumerate(lines) if l.startswith("{")))
        self.assertIn("open nothing new that he is not waiting for", lines[at + 1])

    def test_two_chats_may_not_own_the_same_files(self):
        self.opened()
        self.brain("new", "sheet", "--paths", "menu/sheet.js", "--check", "true", text=BODY)
        code, out = self.brain("open", "sheet")
        self.assertEqual(code, 1)
        self.assertIn("same files as menu (menu/sheet.js and menu/)", out)

    def test_new_chats_summarize_themselves_at_the_cheapest_size_unless_the_project_says_otherwise(self):
        from engine.chats import new_chats_settings
        self.opened()
        there = lambda: json.loads(sh(self.origin, "git", "show", "claude/lead:.claude/settings.json"))
        self.assertEqual(there()["env"], {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "400000", "FORCE_PROMPT_CACHING_5M": "1"}, "on the branch the new chat starts from")
        self.assertIn("hooks", there(), "and what stood there still does")
        f = self.p / ".claude" / "settings.json"
        for said_ in ('{"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "900000", "FORCE_PROMPT_CACHING_5M": "0", "A": "1"}}', '{"autoCompactWindow": 300000, "ultracode": true}', '{"env": ["odd"]}', "{broken", "[1]"):
            f.write_text(said_)
            self.assertEqual((new_chats_settings(self.p, False), f.read_text()), ([], said_), "his own word stands, and what cannot be read is not replaced")
        f.write_text('{"env": {"A": "1"}}')
        self.assertEqual(new_chats_settings(self.p, True), [".claude/settings.json"])
        self.assertEqual(json.loads(f.read_text()), {"env": {"A": "1", "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "400000"}, "ultracode": True})
        self.assertEqual(new_chats_settings(self.p, True), [], "once")
        self.assertEqual(new_chats_settings(self.p, False), [], "ultracode stays until he takes it back, and with it the long memory: such a chat waits for its workflows")
        f.write_text('{"env": {"A": "1", "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "400000"}}')
        self.assertEqual(new_chats_settings(self.p, False), [".claude/settings.json"])
        self.assertEqual(json.loads(f.read_text())["env"]["FORCE_PROMPT_CACHING_5M"], "1")
        self.assertEqual(new_chats_settings(self.p, False), [], "once")
        self.assertEqual(new_chats_settings(self.p, True), [".claude/settings.json"])
        self.assertNotIn("FORCE_PROMPT_CACHING_5M", json.loads(f.read_text())["env"])
        f.unlink()
        self.assertEqual(new_chats_settings(self.p, False), [".claude/settings.json"])

    def test_a_setting_that_makes_the_new_chats_dear_is_named_before_they_open(self):
        self.assertNotIn("compact too early", self.brain_text("menu"))
        (self.p / ".claude").mkdir(exist_ok=True)
        settings = c.read_json(self.p / ".claude/settings.json", {}) or {}
        c.write_json(self.p / ".claude/settings.json", {**settings, "env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "250000"}})
        self.assertIn("CLAUDE_CODE_AUTO_COMPACT_WINDOW = 250000", self.brain_text("shop", "shop/"))

    def brain_text(self, name, paths="menu/") -> str:
        self.brain("new", name, "--paths", paths, "--check", "test -f menu/index.html", text=BODY)
        return self.brain("open", name)[1]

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
        for need in (".brain/chats/README.md", ".brain/hooks/chat.py", ".brain/look/README.md", ".brain/look/proof.js", ".brain/look/faults.js", ".brain/look/picture.md", ".brain/look/level.jpg", ".brain/look/hands/world.py",
                     ".brain/look/taken.json", ".brain/look/photos.js", ".brain/look/plates.js", ".brain/look/cut.py", ".brain/look/package.json", ".brain/.gitattributes", ".claude/settings.json", "CLAUDE.md",
                     ".brain/hooks/named_helpers.py", ".claude/agents/reader.md", ".claude/agents/eye.md", ".claude/agents/guest.md", ".claude/agents/builder.md",
                     ".claude/agents/illustrator.md", ".claude/agents/reviewer.md"):
            self.assertTrue((d / need).is_file(), need)
        self.assertEqual(br.registered(d, "HEAD"), {"claude/garden-menu": "menu"})

    def test_he_wants_the_chats_in_ultracode_and_says_it_once(self):
        # A new chat does not inherit the mode: ten chats of a real project had to be opened twice for it.
        self.opened()
        kept = json.loads((self.p / ".claude" / "settings.json").read_text())
        self.assertEqual(kept["env"].pop("FORCE_PROMPT_CACHING_5M"), "1", "gone with ultracode: such a chat waits for its workflows")
        self.brain("new", "gate", "--paths", "gate/", "--check", "test -f gate/index.html", text=BODY)
        out = self.brain("open", "gate", "--ultracode")[1]
        self.assertNotIn("uncommitted here", out)
        there = lambda: json.loads(sh(self.origin, "git", "show", "claude/lead:.claude/settings.json"))
        self.assertEqual(there(), {**kept, "ultracode": True}, "on the branch the new chats start from, everything else as it was")
        self.assertIn('"prompt": "You are an auxiliary chat of Garden', out)
        self.brain("new", "bed", "--paths", "bed/", "--check", "test -f bed/index.html", text=BODY)
        self.brain("open", "bed", "--ultracode")
        self.assertEqual(there(), {**kept, "ultracode": True})
        self.assertEqual(sh(self.p, "git", "status", "--porcelain"), "")

    def test_a_picture_of_the_kit_travels_byte_by_byte(self):
        contract.ensure_kit(self.p)
        there = self.p / ".brain/look/level.jpg"
        ours = (contract.LOOK / "level.jpg").read_bytes()
        self.assertEqual(there.read_bytes(), ours)
        there.write_bytes(ours[:-9])
        self.assertEqual(contract.refresh_kit(self.p), [".brain/look/level.jpg"])
        self.assertEqual(there.read_bytes(), ours)
        self.assertEqual(contract.refresh_kit(self.p), [])

    def test_the_kit_keeps_what_the_project_wrote_and_is_added_once(self):
        (self.p / ".claude").mkdir()
        (self.p / ".claude" / "settings.json").write_text(json.dumps({"env": {"A": "1"}, "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "mine"}]}]}}))
        (self.p / "CLAUDE.md").write_text(c.read_text(self.p / "CLAUDE.md").replace(TAUGHT, OLD) + "\n## Ours\nTabs, never spaces.\n")
        first = contract.ensure_kit(self.p)
        self.assertIn(".brain/chats/README.md", first)
        self.assertEqual(contract.ensure_kit(self.p), [])
        s = json.loads((self.p / ".claude" / "settings.json").read_text())
        self.assertEqual(s["env"], {"A": "1"})
        self.assertEqual(s["hooks"]["Stop"][0]["hooks"][0]["command"], "mine")
        self.assertEqual(sorted(s["hooks"]), ["PreToolUse", "SessionStart", "Stop", "UserPromptSubmit"])
        text = (self.p / "CLAUDE.md").read_text()
        self.assertIn("What his long projects taught", text)
        self.assertNotIn(OLD, text)
        self.assertTrue(text.endswith("## Ours\nTabs, never spaces.\n"))
        with open(self.p / ".brain/chats/README.md", "a") as f:
            f.write("\n## Fonts\nOnly ours.\n")
        self.assertEqual(contract.refresh_kit(self.p), [])
        gone = sorted(set(contract.LOOK_TOOLS) - {".brain/look/proof.js"})
        for name in gone:  # an older brain had put only one file of the tool here
            (self.p / name).unlink()
        self.assertEqual(sorted(contract.refresh_kit(self.p)), gone)

    def test_a_helper_of_the_projects_own_is_never_overwritten(self):
        mine = "---\nname: reader\ndescription: ours\n---\nReads the ledger.\n"
        (self.p / ".claude/agents").mkdir(parents=True)
        (self.p / ".claude/agents/reader.md").write_text(mine)
        contract.ensure_kit(self.p)
        eye = self.p / ".claude/agents/eye.md"
        self.assertTrue(eye.read_text().startswith(f"---\n{contract.OURS}\nname: eye\n"))
        eye.write_text(eye.read_text() + "an older text\n")
        self.assertEqual(contract.refresh_kit(self.p), [".claude/agents/eye.md"])
        self.assertNotIn("an older text", eye.read_text())
        self.assertEqual((self.p / ".claude/agents/reader.md").read_text(), mine)

    def test_a_tool_the_brain_gives_no_longer_leaves_the_project(self):
        # Every project of the days of 0.13.8 to 0.13.12 has the tool that told a maker when to stop drawing.
        contract.ensure_kit(self.p)
        old = self.p / ".brain/look/meter.js"
        self.assertFalse(old.exists())
        old.write_text("// stop\n")
        self.assertEqual(contract.refresh_kit(self.p), [], "git never had it: gone, and nothing to commit")
        self.assertFalse(old.exists())
        old.write_text("// stop\n")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "as it was")
        self.assertIn(".brain/look/meter.js", contract.update_texts(self.p))
        self.assertFalse(old.exists())
        self.assertEqual(sh(self.p, "git", "status", "--porcelain"), "")

    def test_a_project_gets_the_text_on_visual_work_without_what_only_a_main_chat_does(self):
        contract.ensure_kit(self.p)
        text = (self.p / ".brain/look/README.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# "), text[:80])
        self.assertIn("`LOOK` is `.brain/look`", text)
        for only_main in ("<!--", "BRAIN release", "BRAIN close", "BRAIN init", "<brain>"):
            self.assertNotIn(only_main, text)

    def test_a_brief_as_the_skill_lists_it_is_taken_and_an_empty_one_is_not(self):
        listed = "- **Goal**: A menu for one thumb.\n- **Decided**: a sheet from below,\n  because of the thumb\n- **Done when**: `true`\n"
        code, out = self.brain("new", "one", "--paths", "one/", "--check", "true", text=listed)
        self.assertEqual((code, "complete: `BRAIN chats open one`" in out), (0, True), out)
        self.assertEqual(chats.section(c.read_text(self.p / ".brain/chats/one.md"), "Decided"), "a sheet from below,\n  because of the thumb")
        _, out = self.brain("new", "two", "--paths", "two/", "--check", "true", text="## Goal\n\n## Decided\n\n## Done when\n")
        for name in ("Goal", "Decided", "Done when"):
            self.assertIn(f'still missing: nothing under "{name}"', out)
        _, out = self.brain("new", "three", "--paths", "three/", text=BODY)
        self.assertIn("still missing: no `check`", out)
        manifest = self.p / ".brain/project.json"
        data = json.loads(manifest.read_text())
        data.setdefault("commands", {})["check_fast"] = "true"
        manifest.write_text(json.dumps(data))
        _, out = self.brain("new", "four", "--paths", "four/", text=BODY)
        self.assertIn("complete: `BRAIN chats open four`", out)  # the project's own quick check is one

    def test_a_section_is_all_that_stands_under_its_heading(self):
        text = ("# Goal and months\n\n## Goal\n\n### For him\nA bar that fills.\n\n## Decided\n\n### Look\nA sheet.\n\n```sh\n# build it\nmake\n```\n\n### Data\nIn metres.\n\n"
                "## Done when\n\n`true`\n")
        self.assertEqual(chats.section(text, "Goal"), "### For him\nA bar that fills.")  # not the title, which begins with the same word
        self.assertEqual(chats.section(text, "Decided"), "### Look\nA sheet.\n\n```sh\n# build it\nmake\n```\n\n### Data\nIn metres.")
        self.assertEqual(chats.section("# Goal\nOne thumb.\n# Decided\nA sheet.\n", "Goal"), "One thumb.")
        self.assertEqual(chats.section("## Decisions\n- Metres\n\n### Lessons\n- When cold, wait\n", "Decisions"), "- Metres")  # a neighbour written one level too deep
        self.assertEqual(chats.section("## Goal\n\n## Decided\nA sheet.\n", "Goal"), "")
        _, out = self.brain("new", "months", "--paths", "months/", "--check", "true", text=text)
        self.assertIn("complete: `BRAIN chats open months`", out)
        ch = chats.Chat("months", branch="claude/m", paths=["months/"])
        chats.collect(self.p, ch, "state: done\n## Decisions\n### About the bars\n- Bars start at zero, because lengths are compared\n")
        kept = c.read_text(self.p / ".brain" / "DECISIONS.md")
        self.assertIn("Bars start at zero", kept)
        self.assertNotIn("About the bars", kept)

    def test_the_model_and_effort_he_names_are_the_ones_the_chat_gets(self):
        code, out = self.brain("new", "menu", "--paths", "menu/", "--check", "true", "--effort", "xhigh", "--model", "fable", text=BODY)
        self.assertEqual(code, 0, out)
        self.assertIn("effort xhigh", out)
        _, out = self.brain("open", "menu")
        fields = json.loads(next(l for l in out.splitlines() if l.startswith("{")))
        self.assertEqual((fields["effort"], fields["model"]), ("xhigh", c.model_named("fable")))
        self.assertTrue(fields["model"].startswith("claude-fable-"))
        code, out = self.brain("new", "list", "--paths", "list/", "--check", "true", "--model", "gigant", text=BODY)
        self.assertEqual((code, "no model called gigant" in out), (1, True), out)
        self.assertFalse((self.p / ".brain/chats/list.md").exists())

    def test_a_chat_that_died_is_opened_again_where_it_stopped(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: working\nThe sheet opens.\n"})
        _, out = self.brain("open", "menu")
        fields = json.loads(next(l for l in out.splitlines() if l.startswith("{")))
        self.assertEqual((fields["source_revision"], fields["outcome_branch"]), ("claude/garden-menu", "claude/garden-menu"))
        self.assertIn("An earlier chat began this", fields["prompt"])
        again = self.base / "again"
        sh(self.base, "git", "clone", "-q", "-b", fields["source_revision"], str(self.origin), str(again))
        self.push(again, {"menu/list.html": "<ul>"})  # neither lost nor refused
        self.assertTrue((again / "menu/index.html").is_file())

    def test_what_an_earlier_chat_pushed_is_not_shown_as_the_new_ones(self):
        # Ten chats of a real project were opened twice within two minutes; the board then showed the pictures and
        # the reports of the first ten as news of the second.
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu/before.webp": "x", ".brain/chats/menu.report.md": "state: question\nWhich handle?\n"})
        self.assertEqual(self.stands(), "question")
        with self.later(120):
            self.brain("open", "menu")
            self.brain("opened", "menu=session_02menu")
            self.assertEqual(self.stands(), "opened")
            self.assertIn("1 commit(s) of the chat before it", "\n".join(chats.board(self.p, self.looked())))
        with self.later(240):
            self.push(d, {"menu/list.html": "<ul>"})
            self.assertEqual(self.stands(), "working")  # neither the old question nor the old picture
        with self.later(360):
            self.push(d, {".brain/chats/menu/list.webp": "y"})
            self.assertEqual(self.stands(), "pictures")
            self.assertEqual(chats.find(self.looked(), "menu").pictures, [".brain/chats/menu/list.webp"])
        with self.later(480):
            self.push(d, {".brain/chats/menu.report.md": "state: question\nThe left handle or the right one?\n"})
            self.assertEqual(self.stands(), "question")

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
        self.brain("answer", "menu", "--text", "The second one, darker.")
        self.assertEqual(self.stands(), "working")
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2100-01-01T00:00:00Z"}):
            self.assertEqual(self.stands(), "silent")  # long after its last push and the answer
        self.assertIn("## Answer of", sh(self.origin, "git", "show", "claude/lead:.brain/chats/menu.md"))
        with self.later(10):
            self.push(d, {".brain/chats/menu.report.md": "state: done\nThe menu opens with one thumb.\n"})
        self.assertEqual(self.stands(), "done")
        _, out = self.brain()
        self.assertIn('- menu: done · pushed N min ago, 3 commit(s), 1 file(s) · "The menu opens with one thumb." → `BRAIN chats merge menu`', still(out))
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
        self.assertTrue(chats.wait(self.p, 0)[0].startswith("news from menu"))
        self.assertIn("no chat is working: nothing to wait for", chats.wait(self.p, 0.2)[0])  # shown already, nobody else works
        self.brain("answer", "menu", "--text", "Both.")
        with self.later(10):
            self.push(d, {".brain/chats/menu.report.md": "state: working\nBoth hands.\n", ".brain/chats/menu/open.webp": "x"})
            self.assertTrue(chats.wait(self.p, 0)[0].startswith("news from menu"))
            self.assertIn("no news; still working: menu", chats.wait(self.p, 0)[0])  # its pictures were shown; it goes on meanwhile
        with self.later(9000):
            self.assertTrue(chats.wait(self.p, 0)[0].startswith("news from menu"))
            self.assertIn("no news; still working: menu", chats.wait(self.p, 0)[0])  # silent for long, and said once
        with self.later(20):
            self.push(d, {".brain/chats/menu.report.md": "state: done\nBoth hands.\n"})
            self.assertTrue(chats.wait(self.p, 0)[0].startswith("news from menu"))

    def test_a_wait_that_the_machine_ends_says_what_it_knows(self):
        import signal
        was = signal.getsignal(signal.SIGTERM)
        self.addCleanup(signal.signal, signal.SIGTERM, was)
        self.opened()
        with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit) as end:
            now = chats._say_when_stopped()
            chats.wait(self.p, 0, now=now)
            os.kill(os.getpid(), signal.SIGTERM)
        self.assertEqual(end.exception.code, 0)
        self.assertIn("still working: menu. Start it again in the background with `timeout` 3600000", out.getvalue())

    def test_work_that_is_sent_back_is_open_again_until_its_next_report(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        with self.later(10):
            _, out = self.brain("answer", "menu", "--text", "No: too small to read. As cards.")
            self.assertIn("Set `state: working` in your report", out)
            self.assertIn("If you only approved it, merge it as it is: `BRAIN chats merge menu --force`", out)
            self.assertEqual(self.stands(), "working")
            code, out = self.brain("merge")
            self.assertEqual((code, "no chat is done" in out), (1, True), "the version he rejected is not merged by itself")
            code, out = self.brain("merge", "menu")
            self.assertEqual((code, "older than your last answer" in out), (1, True))
            self.assertIn("still working: menu", chats.wait(self.p, 0)[0])
        with self.later(20):
            self.push(d, {"menu/index.html": "<ul>", ".brain/chats/menu.report.md": "state: done\nAs cards.\n"})
            self.assertEqual(self.brain("merge")[0], 0)
            self.assertEqual(self.brain("audit")[0], 0)
        with self.later(30):  # and once more, after the merge
            self.brain("answer", "menu", "--text", "The handle is gone, bring it back.")
            self.assertEqual(self.stands(), "opened")
            self.assertEqual(self.brain("audit")[0], 1)
            code, out = self.brain("merge", "menu")
            self.assertEqual((code, "nothing new since your answer" in out), (1, True))
        with self.later(40):
            self.push(d, {"menu/index.html": "<ul><i>", ".brain/chats/menu.report.md": "state: question\nLeft or right side?\n", ".brain/chats/menu/open.webp": "x"})
            self.assertEqual(self.stands(), "question")
            self.assertIn("1 new picture(s): `BRAIN chats pictures menu`", self.brain()[1])
        with self.later(50):
            self.push(d, {".brain/chats/menu.report.md": "state: done\nOn the right.\n"})
            self.assertEqual(self.brain("merge")[0], 0)
            self.assertEqual((self.p / "menu/index.html").read_text(), "<ul><i>")
            self.assertEqual(self.brain("audit")[0], 0)

    def test_what_he_starts_in_a_merged_chat_is_seen_before_it_is_done(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        self.assertEqual(self.brain("merge")[0], 0)
        self.push(d, {".brain/REQUESTS.md": "- a word\n"})
        self.assertEqual(self.stands(), "merged")  # records alone open nothing
        with self.later(10):
            self.push(d, {"menu/index.html": "<nav><b>", ".brain/chats/menu.report.md": "state: question\nWhich blue?\n"})
            self.assertEqual(self.stands(), "question")

    def test_what_he_types_in_a_merged_chat_reaches_the_main_chat(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        self.assertEqual(self.brain("merge")[0], 0)
        with self.later(10):  # an order only the main chat may carry out, as the common brief says to pass it on
            said.add(d, [("2026-12-22T05:00:00Z", "Release the shop now, and never green buttons")], who="in the chat on claude/garden-menu")
            self.push(d, {".brain/chats/menu.report.md": "state: question\nAll of it.\n\n## For the main chat\n\n- He says: release the shop now.\n"})
            self.assertEqual(self.stands(), "question")
            self.assertIn("chats: question menu", chats.summary(self.p))
            head = chats.wait(self.p, 0)
            self.assertTrue(head[0].startswith("news from menu"), head)
            self.assertIn("he wrote in the chat menu: Release the shop now, and never green buttons", "\n".join(head))
            text = (self.p / said.REQUESTS).read_text()
            self.assertEqual(text.count("never green buttons"), 1)
            self.assertEqual(self.brain("audit")[0], 1)
            self.brain("answer", "menu", "--text", "It is out.")
        with self.later(20):  # words alone, without a new report: nothing is open, the words arrive all the same
            said.add(d, [("2026-12-22T05:10:00Z", "And the fence white")], who="in the chat on claude/garden-menu")
            self.push(d, {".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
            _, out = self.brain()
            self.assertIn("he wrote in the chat menu: And the fence white", out)
            code, out = self.brain("merge")
            self.assertEqual(code, 0, out)
            text = (self.p / said.REQUESTS).read_text()
            self.assertEqual((text.count("And the fence white"), text.count("never green buttons")), (1, 1))
            self.assertNotIn("he wrote in the chat", self.brain()[1])  # said once

    def test_words_the_main_chat_took_out_do_not_come_back_from_a_branch(self):
        said.add(self.p, [("2026-12-22T04:00:00Z", "The gate code is on the fridge, forget I said it")])
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "his message")
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>"})
        (self.p / said.REQUESTS).write_text(said.TITLE)
        self.brain()
        self.assertNotIn("fridge", (self.p / said.REQUESTS).read_text())

    def test_work_pushed_after_a_chat_was_closed_is_named(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: working\nHalf of it.\n"})
        self.assertEqual(self.brain("close", "menu", "--why", "he prefers a list")[0], 0)
        self.assertEqual((self.stands(), self.brain("audit")[0]), ("dropped", 0))
        with self.later(10):
            self.push(d, {"menu/index.html": "<nav><b>", ".brain/chats/menu.report.md": "state: done\nHe wants it after all.\n"})
            self.assertEqual((self.stands(), self.brain("audit")[0]), ("done", 1))
            self.assertIn("closed before: he prefers a list", self.brain()[1])
            self.assertEqual(self.brain("merge")[0], 0)
        self.assertEqual((self.stands(), self.brain("audit")[0]), ("merged", 0))

    def test_what_a_chat_finished_after_its_merge_is_in_every_line_about_chats(self):
        from engine import state
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        self.assertEqual(self.brain("merge")[0], 0)
        self.assertEqual(chats.summary(self.p), "")
        with self.later(10):
            self.push(d, {"menu/index.html": "<nav><b>", ".brain/chats/menu.report.md": "state: done\nBold too.\n"})
        br.fetch(self.p)
        self.assertIn("chats: done menu", chats.summary(self.p))
        self.assertIn("chats: done menu", "\n".join(state.resume_lines(self.p)))
        self.assertIn("Auxiliary chats: done menu", "\n".join(state.open_elsewhere(self.p)))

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
        self.assertIn("  for you:\n    shared.css needs `.sheet { z-index: 5 }`.\n", out)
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
        self.assertIn("repair it here, commit, then `BRAIN chats merge menu` again", out)
        code, out = self.brain("merge", "menu")  # nothing repaired: still red, and never called merged
        self.assertEqual((code, "its check fails" in out, self.stands()), (1, True, "by hand"))
        self.assertTrue((self.p / "menu/index.html").exists())

    def test_what_the_main_chat_commits_while_a_check_runs_is_never_thrown_away(self):
        d = self.child(self.opened(check="echo mine > mine.md; git add mine.md; git commit -qm 'my own small commit'; exit 1"))
        other = self.child(self.opened("sharing", "sharing/", "true", BODY.replace("# Menu", "# Sharing")))
        self.push(d, {"menu/index.html": "", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        self.push(other, {"sharing/index.html": "", ".brain/chats/sharing.report.md": "state: done\nAll of it.\n"})
        code, out = self.brain("merge")
        self.assertEqual(code, 1)
        self.assertIn("not looked at yet: sharing. First repair what is red here", out)
        self.assertEqual(self.stands("sharing"), "done", "its check would have run on code that is known to be red")
        self.assertTrue((self.p / "mine.md").is_file())
        self.assertIn("change nothing in this folder", out)
        self.assertIn("not undone, because you committed on top of it", out)
        self.assertNotIn("the merge was undone", out)
        self.assertEqual(self.stands(), "by hand")
        self.assertIn("its commits are in this branch", self.brain()[1])

    def test_while_a_merge_is_checked_no_other_command_takes_it_online(self):
        self.opened("boats", "boats/", "true", BODY.replace("# Menu", "# Boats"))
        told, brain = self.base / "told.txt", f"{sys.executable} {ROOT}/bin/brain"
        each = (f"{brain} {words} --project ." for words in ("chats answer boats --text red", "chats close boats --why x", "chats open boats", "checkpoint --next x --push", "release --push"))
        d = self.child(self.opened(check=f"( {'; '.join(each)} ) > {told} 2>&1; exit 1"))
        self.push(d, {"menu/index.html": "", ".brain/chats/menu.report.md": "state: done\nAll of it.\n"})
        code, out = self.brain("merge", "menu")
        self.assertEqual(code, 1)
        self.assertIn("the merge was undone", out)
        self.assertEqual((told.read_text().count("a merge is being checked in this folder"), told.read_text().count("already running here: a merge")), (4, 1), told.read_text())
        self.assertNotIn("menu/index.html", sh(self.origin, "git", "ls-tree", "-r", "--name-only", "claude/lead"), "red, and on the server")
        self.assertEqual(self.brain("answer", "boats", "--text", "red")[0], 0)

    def test_a_decision_under_a_heading_that_begins_like_a_part_of_the_report_is_kept(self):
        d = self.child(self.opened())
        report = ("state: done\nAll of it.\n\n## Decisions\n\n### The bars\n\n- Bars start at zero, because lengths are compared\n\n### Left menu\n\n"
                  "- The menu stays closed on the phone, because it hides the map\n\n### Works offline\n\n- The map is stored, because the trail has no signal\n\n"
                  "### Lessons\n\n- When a map is stored, limit it to the trail, because the phone fills up\n")
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": report})
        code, out = self.brain("merge")
        self.assertEqual((code, "3 decision(s) added" in out), (0, True), out)
        text = (self.p / ".brain/DECISIONS.md").read_text()
        self.assertEqual([w in text for w in ("Bars start at zero", "stays closed on the phone", "the trail has no signal", "limit it to the trail")], [True, True, True, False])

    def test_the_way_back_after_a_forced_merge_is_the_same_command(self):
        d = self.child(self.opened(check="exit 3"))
        self.push(d, {"menu/index.html": "", ".brain/chats/menu.report.md": "state: working\nHalf of it.\n"})
        other = self.child(self.opened("sharing", "sharing/", "true", BODY.replace("# Menu", "# Sharing")))
        self.push(other, {"sharing/index.html": "", ".brain/chats/sharing.report.md": "state: done\nAll of it.\n"})
        code, out = self.brain("merge", "menu", "sharing", "--force")
        self.assertEqual((code, "`BRAIN chats merge menu --force --keep`" in out), (1, True), out)
        self.assertEqual((self.stands("menu"), self.stands("sharing")), ("working", "merged"), "a merge that was undone holds up no other")

    def test_nothing_said_and_nothing_decided_are_not_recorded_as_if_they_were(self):
        d = self.child(self.opened())
        (self.p / ".brain/DECISIONS.md").write_text("# Decisions\n")
        report = ("state: done\nAll of it.\n\n## He said\n\n- (nothing typed in this chat)\n- None.\n- 21 Dec, 11:52 pm: \"No green, please\"\n"
                  "- 22 Dec, 1:20 am: The handle wider\n\n## Decisions\n\n- None beyond the brief.\n- No tab bar: the sheet holds everything.\n"
                  "- Nothing is saved before he taps Done, because he tries things out.\n\n## Lessons\n\n- Nothing new so far.\n- No further ones.\n")
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": report})
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-22T09:00:00Z"}):
            code, out = self.brain("merge")
        self.assertEqual(code, 0, out)
        self.assertIn("2 message(s) he typed there", out)
        self.assertIn("2 decision(s) added", out)
        self.assertNotIn("lesson(s) kept", out)
        words = said.entries((self.p / said.REQUESTS).read_text())
        self.assertEqual([(h[:16], b) for h, b in words], [("2026-12-22 04:52", "No green, please"), ("2026-12-22 06:20", "The handle wider")])
        text = (self.p / ".brain/DECISIONS.md").read_text()
        self.assertIn("No tab bar", text)
        self.assertIn("Nothing is saved before", text)
        self.assertNotIn("None beyond", text)

    def test_after_a_conflict_the_rest_of_the_merge_is_done_all_the_same(self):
        d = self.child(self.opened(paths="menu/, shared.css"))
        self.push(d, {"menu/index.html": "<nav>", "shared.css": "theirs{}\n", ".brain/chats/menu.report.md": self.REPORT})
        (self.p / "shared.css").write_text("ours{}\n")
        sh(self.p, "git", "commit", "-qam", "ours")
        code, out = self.brain("merge")
        self.assertEqual((code, "conflicts in shared.css" in out), (1, True))
        sh(self.p, "git", "merge", "-q", "origin/claude/garden-menu", ok=False)
        (self.p / "shared.css").write_text("ours{} theirs{}\n")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "both")
        self.assertIn("menu: by hand", self.brain()[1])
        code, out = self.brain("merge", "menu")
        self.assertEqual(code, 0, out)
        self.assertIn("`test -f menu/index.html` passes", out)
        self.assertIn("for you:", out)
        self.assertIn("The handle is 48 px wide", (self.p / ".brain/DECISIONS.md").read_text())
        self.assertIn("lock the page behind it", (self.p / ".brain/memory/lessons.jsonl").read_text())
        self.assertEqual(self.stands(), "merged")

    def test_what_it_needs_from_the_main_chat_is_shown_in_whatever_order_it_wrote(self):
        text = "state: done\n\n## Questions\n\nnone\n\n## For the main chat\n\n- In core/store.py add the line\n  `BEDS = 1`\n"
        self.assertEqual(chats.asked(text, "x"), ["  for you:", "    - In core/store.py add the line", "      `BEDS = 1`"])
        text = "## Questions\n- Which blue?\n## For the main chat\n<lines it needs>\n"
        self.assertEqual(chats.asked(text, "x"), ["  it asks:", "    - Which blue?"])
        many = chats.asked("## For the main chat\n" + "\n".join(f"- line {i}" for i in range(40)), "menu.report.md")
        self.assertEqual((len(many), many[-1]), (22, "    … all of it: menu.report.md"))
        for empty in ("none", "- None.", "Nichts", "no", "—", ""):
            self.assertEqual(chats.asked(f"## Questions\n{empty}\n", "x"), [], empty)

    def test_the_feature_with_the_same_check_is_finished_by_the_merge(self):
        (self.p / ".brain/features.json").write_text(json.dumps([{"id": "F1", "check": "test -f menu/index.html", "passes": False}, {"id": "F2", "check": "true", "passes": False}]))
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "features")
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll.\n"})
        self.assertIn("; feature F1 passes", self.brain("merge")[1])
        self.assertEqual([f["passes"] for f in json.loads((self.p / ".brain/features.json").read_text())], [True, False])
        self.assertEqual(sh(self.p, "git", "status", "--porcelain"), "")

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

    def test_a_chat_merged_with_plain_git_is_not_forgotten(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll.\n"})
        sh(self.p, "git", "fetch", "-q")
        sh(self.p, "git", "merge", "-q", "--squash", "origin/claude/garden-menu")
        sh(self.p, "git", "commit", "-qm", "menu, squashed")
        self.assertEqual(self.stands(), "by hand")
        self.assertEqual(self.brain("audit")[0], 1)
        self.assertEqual(self.brain("merge", "menu")[0], 0)
        self.assertEqual(self.stands(), "merged")
        self.assertEqual(self.brain("audit")[0], 0)

    def test_the_report_of_a_second_delivery_is_taken_in_also_after_a_plain_git_merge(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": self.REPORT})
        self.assertEqual(self.brain("merge", "menu")[0], 0)
        self.push(d, {"menu/index.html": "<nav><b>", ".brain/chats/menu.report.md": "state: done\nAll of it.\n\n## He said\n- 3:41 pm: \"The red one stays\"\n\n"
                      "## Decisions\n- The sheet opens to a third | half on a small phone, so the map stays visible\n"})
        sh(self.p, "git", "fetch", "-q")
        sh(self.p, "git", "merge", "-q", "--no-edit", "origin/claude/garden-menu")
        code, out = self.brain("merge", "menu")
        self.assertEqual(code, 0, out)
        self.assertIn("already in this branch, its report is taken in now", out)
        self.assertIn("The red one stays", (self.p / said.REQUESTS).read_text())
        for _ in range(2):  # a second time adds nothing
            self.assertEqual((self.p / ".brain/DECISIONS.md").read_text().count("opens to a third / half"), 1)
            self.assertNotIn("taken in now", self.brain("merge", "menu")[1])

    def test_uncommitted_work_of_the_main_chat_is_never_swept_into_a_merge(self):
        d = self.child(self.opened())
        self.push(d, {"menu/index.html": "<nav>", ".brain/chats/menu.report.md": "state: done\nAll.\n"})
        (self.p / "shared.css").write_text("half done\n")
        code, out = self.brain("merge")
        self.assertEqual(code, 1)
        self.assertIn("uncommitted changes here: shared.css", out)


class NothingLeftBehind(Base):
    def other(self, name, branch, start="main"):
        d = self.base / name
        sh(self.base, "git", "clone", "-q", "-b", start, str(self.origin), str(d))
        sh(d, "git", "checkout", "-q", "-b", branch)
        return d

    def test_what_an_earlier_main_chat_did_afterwards_is_named(self):
        self.opened()
        sh(self.p, "git", "push", "-q", "origin", "HEAD")
        sh(self.p, "git", "checkout", "-q", "-b", "claude/lead-two")
        d = self.base / "old"
        sh(self.base, "git", "clone", "-q", "-b", "claude/lead", str(self.origin), str(d))
        self.push(d, {"found.txt": "written in the old chat\n"}, "He went on writing there")
        self.brain("close", "menu", "--why", "not needed")
        code, out = self.brain("audit")
        self.assertEqual(code, 1)
        self.assertIn("an earlier main chat: claude/lead, N min ago, 1 file(s), \"He went on writing there\"", still(out))

    def test_another_main_chats_auxiliary_chats_and_what_others_released_are_not_strays(self):
        d = self.other("two", "claude/lead-two")
        self.push(d, {".brain/chats/icons.md": "---\nbranch: claude/garden-icons\npaths: icons/\nstatus: open\n---\n\n# Icons\n", "two.txt": "2\n"})
        self.push(self.other("icons", "claude/garden-icons", "claude/lead-two"), {"icons/a.svg": "<svg>\n"})
        m = self.base / "released"
        sh(self.base, "git", "clone", "-q", "-b", "main", str(self.origin), str(m))
        self.push(m, {"new.txt": "1\n"}, "released by somebody")
        _, out = self.brain()
        self.assertIn("claude/garden-icons: an auxiliary chat of the main chat on claude/lead-two, which last pushed N min ago → leave it to that one", still(out))
        self.assertIn("main has 1 commit(s) this branch lacks → `git merge origin/main`", out)
        self.assertEqual(out.count("no brief:"), 1, out)  # the other main chat's own branch
        self.assertEqual(self.brain("close", "main", "--why", "x")[0], 1)
        with self.later(3 * 24 * 3600):  # that main chat is over: its people's work may not be hidden by it
            self.assertIn("last pushed 3 days ago → that chat seems over: bring its line in first (`BRAIN boot --restore --take claude/lead-two`)", self.brain()[1])

    def test_a_chat_that_pushed_nothing_is_never_called_merged(self):
        d = self.child(self.opened())
        sh(d, "git", "push", "-q", "origin", "HEAD")   # its branch exists, still where it began
        with self.later(5):
            code, out = self.brain("merge", "menu")
        self.assertEqual((code, "nothing pushed yet, its branch is still where it began" in out), (1, True), out)
        self.assertIn(self.stands(), ("opened", "working"))

    def test_the_commit_that_opens_a_chat_may_come_seconds_after_the_noted_time(self):
        # On a busy machine it does, and a branch that still stood on it was called merged.
        with mock.patch.dict(os.environ, {"BRAIN_NOW": (c.now() - dt.timedelta(seconds=9)).strftime("%Y-%m-%dT%H:%M:%SZ")}):
            d = self.child(self.opened())
        sh(self.p, "git", "push", "-q", "origin", "HEAD")
        sh(d, "git", "pull", "-q", "--ff-only", "origin", "claude/lead")
        sh(d, "git", "push", "-q", "origin", "HEAD")
        code, out = self.brain("merge", "menu")
        self.assertEqual((code, "nothing pushed yet, its branch is still where it began" in out), (1, True), out)

    def test_what_the_project_wrote_about_a_branch_is_pointed_to_and_none_is_left_out(self):
        (self.p / "docs").mkdir()
        (self.p / "docs" / "CHATS.md").write_text("# Chats\n\nclaude/s-10: its rules were carried over, the app it changes is gone\n")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "docs")
        d = self.base / "many"
        sh(self.base, "git", "clone", "-q", str(self.origin), str(d))
        for i in range(1, 15):
            sh(d, "git", "checkout", "-q", "-b", f"claude/s-{i}", "origin/main")
            (d / f"f{i}.txt").write_text("x\n")
            sh(d, "git", "add", "-A")
            sh(d, "git", "commit", "-qm", f"part {i}")
        sh(d, "git", "push", "-q", "origin", "--all")
        _, out = self.brain()
        self.assertIn('"part 10" → read docs/CHATS.md:3, which names it; then merge it, or', out)
        self.assertEqual(out.count("look why it is open"), 11)     # claude/s-1 is not the claude/s-10 of the document
        self.assertIn("and 2 more without a brief: claude/s-", out)

    def test_closing_a_branch_never_takes_the_brief_of_a_running_chat(self):
        self.opened("photos", "photos/")
        self.push(self.other("old", "claude/photos"), {"old.txt": "old try\n"})
        self.assertEqual(self.brain("close", "claude/photos", "--why", "old try")[0], 0)
        self.assertIn("session: session_01photos", (self.p / ".brain/chats/photos.md").read_text())
        self.assertIn("status: dropped", (self.p / ".brain/chats/claude-photos.md").read_text())

    def test_a_branch_nobody_explains_is_named_until_it_is_merged_or_closed(self):
        d = self.base / "stray"
        sh(self.base, "git", "clone", "-q", str(self.origin), str(d))
        sh(d, "git", "checkout", "-q", "-b", "claude/forgotten")
        self.push(d, {"found.txt": "good work\n"}, "A finished thing nobody merged")
        code, out = self.brain("audit")
        self.assertEqual(code, 1)
        self.assertIn('no brief: claude/forgotten, N min ago, 1 file(s), "A finished thing nobody merged"', still(out))
        code, out = self.brain("close", "claude/forgotten", "--why", "replaced by the new menu")
        self.assertEqual(code, 0, out)
        self.assertIn("nothing was deleted", out)
        self.assertEqual(self.brain("audit")[0], 0)
        self.assertIn("claude/forgotten", sh(self.origin, "git", "branch"))


    def test_unsaved_work_of_another_main_chat_is_named_by_the_audit_and_the_handover(self):
        from engine import state
        other = self.base / "containers" / "other"
        sh(self.base, "git", "clone", "-q", str(self.origin), str(other))
        sh(other, "git", "checkout", "-q", "-b", "claude/lead-three")
        (other / "important.js").write_text("not committed\n")
        br.snapshot(other, "chat-three")
        code, out = self.brain("audit")
        self.assertEqual(code, 0)
        self.assertIn("saved but not here", out)
        self.assertNotIn("nothing is left behind", out)
        self.assertIn("Saved but not here", "\n".join(state.open_elsewhere(self.p)))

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

    def age(self, inside=""):
        f = self.p / "CLAUDE.md"
        text = f.read_text()
        self.assertIn(contract.BEGIN, text)
        i, j = text.index(contract.BEGIN), text.index(contract.END)
        f.write_text("# His own notes\n\n" + text[:i] + contract.BEGIN + "\n" + OLD + "\n" + inside + text[j:] + "\nHis last line.\n")
        sh(self.p, "git", "commit", "-qam", "old block")
        return f

    def test_a_main_chat_brings_them_up_to_date_and_keeps_his_own_lines(self):
        f = self.age()
        (self.p / "shared.css").write_text("half done\n")
        self.assertIn("are now up to date: CLAUDE.md", self.boot())
        text = f.read_text()
        self.assertNotIn(OLD, text)
        self.assertTrue(text.startswith("# His own notes") and text.rstrip().endswith("His last line."))
        self.assertEqual(sh(self.p, "git", "show", "--name-only", "--format=%s", "HEAD").split("\n")[-1], "CLAUDE.md")
        self.assertIn("shared.css", sh(self.p, "git", "status", "--short"), "somebody's unfinished work is not committed with it")
        self.assertNotIn("are now up to date", self.boot())

    def test_a_rule_the_project_wrote_into_the_block_is_kept_below_it_and_named(self):
        f = self.age('- **Two accounts.** If he says "continue account 2", read TWO.md first.\n')
        said = self.boot()
        self.assertIn("1 line(s) of the project's own stood inside the block and are kept directly below it: \"- **Two accounts.**", said)
        text = f.read_text()
        self.assertEqual(text.count("Two accounts."), 1)
        self.assertGreater(text.index("Two accounts."), text.index(contract.END))
        self.assertNotIn(OLD, text)
        self.assertEqual(contract.refresh_kit(self.p), [])   # and it stays there

    def test_the_list_of_the_brains_own_lines_is_complete(self):
        for name in ("CLAUDE.stub.md", contract.CHATS_README):
            text = c.read_text(contract.TEMPLATE / name)
            self.assertEqual(contract.own_lines(text), [], "a line of the block is new: run `python3 -c 'from engine import contract; contract.add_stock()'`")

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
        from engine import gate
        for busy in (gate.only_one(self.p, "a release"), gate.checking(self.p)):  # it looks at this very folder
            with busy:
                self.assertEqual(contract.update_texts(self.p), "")
        self.assertTrue(contract.update_texts(self.p))

    def test_a_check_that_runs_is_known_and_does_not_stop_another(self):
        from engine import gate
        self.assertEqual(gate.running(self.p), "")
        seen = f"import sys; sys.path.insert(0, {str(ROOT)!r}); from engine import gate; sys.exit(gate.running({str(self.p)!r}) != 'a check')"
        (self.base / "seen.py").write_text(seen)
        said_ = sh(self.p, sys.executable, str(ROOT / "bin" / "brain"), "check", "smoke", "--project", str(self.p), "--no-commit", "--", f"{sys.executable} {self.base / 'seen.py'}")
        self.assertIn("recorded in .brain/checks.jsonl", said_)
        self.assertEqual(gate.running(self.p), "")
        with gate.checking(self.p), gate.checking(self.p):
            self.assertEqual(gate.running(self.p), "a check")
            with gate.only_one(self.p, "a release"):  # a release waits for no check, and says what it is
                self.assertEqual(gate.running(self.p), "a release")

    def test_no_commit_of_the_brains_ends_what_git_has_half_done(self):
        """A revert with a conflict, a context that is compacted, `resume`: the
        texts went into a commit, and git no longer knew of any revert."""
        self.age()
        f = self.p / "shared.css"
        for text in ("one\n", "two\n", "three\n"):
            f.write_text(text)
            sh(self.p, "git", "add", "-A")
            sh(self.p, "git", "commit", "-qm", text.strip())
        two = sh(self.p, "git", "rev-parse", "HEAD~1")
        patch = self.base / "one.patch"
        patch.write_text(sh(self.p, "git", "format-patch", "-1", "--stdout", two) + "\n")
        sh(self.p, "git", "branch", "side", "HEAD~2")
        sh(self.p, "git", "checkout", "-q", "side")
        f.write_text("side\n")
        sh(self.p, "git", "commit", "-qam", "side")
        sh(self.p, "git", "checkout", "-q", "claude/lead")
        self.assertEqual(br.under_way(self.p), "")
        for words, name, end in ((("revert", "--no-edit", two), "a revert", ("revert", "--abort")), (("cherry-pick", "side"), "a cherry-pick", ("cherry-pick", "--abort")),
                                 (("merge", "side"), "a merge", ("merge", "--abort")), (("am", "-q", str(patch)), "a patch series", ("am", "--abort"))):
            sh(self.p, "git", *words, ok=False)
            c.append_jsonl(self.p / ".brain" / "checks.jsonl", {"check": "smoke", "exit": 0})
            before = sh(self.p, "git", "rev-parse", "HEAD")
            self.assertEqual(br.under_way(self.p), name)
            self.assertEqual(contract.update_texts(self.p), "", name)
            self.assertIn(f"not pushed: could not commit the checkpoint ({name} is half done here", state.push_bookkeeping(self.p))
            self.assertIn(f"not committed: {name} is half done here", chats._commit(self.p, [".brain/checks.jsonl"], "x"))
            self.assertEqual((sh(self.p, "git", "rev-parse", "HEAD"), br.under_way(self.p)), (before, name))
            sh(self.p, "git", "checkout", "-q", "HEAD", "--", ".brain")
            sh(self.p, "git", *end)
            self.assertEqual(br.under_way(self.p), "", name)
        self.assertTrue(contract.update_texts(self.p))

    def test_a_rebase_goes_on_after_a_check_and_a_checkpoint_in_the_middle(self):
        """git goes on with a rebase only while no file is changed. With our records written and
        not committed it refused for ever, and its own hint, `--skip`, drops the chat's commit."""
        c.append_jsonl(self.p / ".brain" / "checks.jsonl", {"check": "smoke", "exit": 0})
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "a check was recorded before")
        sh(self.p, "git", "branch", "side")
        f, brain = self.p / "shared.css", str(ROOT / "bin" / "brain")
        f.write_text("mine\n")
        sh(self.p, "git", "commit", "-qam", "mine")
        mine = sh(self.p, "git", "rev-parse", "HEAD")
        sh(self.p, "git", "checkout", "-q", "side")
        f.write_text("theirs\n")
        sh(self.p, "git", "commit", "-qam", "theirs")
        sh(self.p, "git", "checkout", "-q", "claude/lead")
        for how in ("--merge", "--apply"):
            sh(self.p, "git", "reset", "-q", "--hard", mine)
            sh(self.p, "git", "rebase", how, "side", ok=False)
            self.assertTrue(br.rebasing(self.p), how)
            f.write_text("both\n")
            sh(self.p, "git", "add", "shared.css")
            sh(self.p, sys.executable, brain, "check", "smoke", "--project", str(self.p), "--", "true")
            said_ = state.push_bookkeeping(self.p)
            self.assertIn("a rebase is half done here: finish it or end it", said_, "never `git switch -c` in the middle of it")
            self.assertIn("a rebase is half done here", chats._commit(self.p, [".brain/checks.jsonl"], "x"))
            sh(self.p, "git", "-c", "core.editor=true", "rebase", "--continue")
            self.assertFalse(br.rebasing(self.p), how)
            self.assertEqual((f.read_text(), br.current_branch(self.p), sh(self.p, "git", "status", "--porcelain")), ("both\n", "claude/lead", ""), how)
            self.assertIn("mine", sh(self.p, "git", "log", "-3", "--format=%s"), how)

    def test_what_git_keeps_of_an_ended_series_or_a_squash_stops_nothing(self):
        """Two reverts at once, the conflict ended with `git commit`: git keeps its list. A release
        ran every gate and was then refused, and `git status` named a way out that fails."""
        f = self.p / "shared.css"
        for text in ("one\n", "two\n", "three\n"):
            f.write_text(text)
            sh(self.p, "git", "commit", "-qam", text.strip())
        sh(self.p, "git", "revert", "--no-edit", "HEAD~1", "HEAD~2", ok=False)
        self.assertEqual(br.under_way(self.p), "a revert")
        f.write_text("a{}\n")
        sh(self.p, "git", "commit", "-qam", "back to the first one")
        self.assertTrue((self.p / ".git" / "sequencer").exists(), "or this shows nothing")
        c.append_jsonl(self.p / ".brain" / "checks.jsonl", {"check": "smoke", "exit": 0})
        self.assertTrue(state.push_bookkeeping(self.p).startswith("checkpoint pushed to claude/lead"))
        sh(self.p, "git", "revert", "--quit")
        sh(self.p, "git", "branch", "side", "HEAD~3")
        sh(self.p, "git", "checkout", "-q", "side")
        (self.p / "new.css").write_text("b{}\n")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "side")
        sh(self.p, "git", "checkout", "-q", "claude/lead")
        sh(self.p, "git", "merge", "-q", "--squash", "side")
        c.append_jsonl(self.p / ".brain" / "checks.jsonl", {"check": "smoke", "exit": 0})
        self.assertIn("1 other uncommitted change(s) left for their author", state.push_bookkeeping(self.p))
        self.assertEqual(sh(self.p, "git", "diff", "--cached", "--name-only"), "new.css", "what was squashed is still staged, and not in the commit of the records")

    def test_an_answer_is_not_written_before_it_can_be_committed(self):
        """It said "give this command again", and each time put the answer into the brief once more."""
        self.opened()
        sh(self.p, "git", "branch", "side", "HEAD~1")
        (self.p / "shared.css").write_text("mine\n")
        sh(self.p, "git", "commit", "-qam", "mine")
        sh(self.p, "git", "checkout", "-q", "side")
        (self.p / "shared.css").write_text("side\n")
        sh(self.p, "git", "commit", "-qam", "side")
        sh(self.p, "git", "checkout", "-q", "claude/lead")
        sh(self.p, "git", "merge", "side", ok=False)
        for _ in range(2):
            code, out = self.brain("answer", "menu", "--text", "Right hand first.")
            self.assertEqual((code, out.startswith("nothing written: a merge is half done here")), (1, True), out)
        sh(self.p, "git", "merge", "--abort")
        self.assertEqual(self.brain("answer", "menu", "--text", "Right hand first.")[0], 0)
        self.assertEqual(sh(self.origin, "git", "show", "claude/lead:.brain/chats/menu.md").count("Right hand first."), 1)

    def test_side_branches_do_not_build_a_site(self):
        """A free Vercel account may create 100 deployments a day, one for every
        pushed branch; the brain pushes one at the end of every turn."""
        def rules(text):
            return json.loads(text)["git"]["deploymentEnabled"]
        wip, both = (contract.SIDE_BRANCHES,), (contract.SIDE_BRANCHES, contract.CHAT_BRANCHES)
        mine = '{\n  "framework": "vite",\n  "git": {\n    "deploymentEnabled": {\n      "claude/**": false\n    }\n  },\n  "headers": [ { "source": "/(.*)" } ]\n}\n'
        new = contract._without_builds(mine, both)
        self.assertEqual(new, mine.replace('      "claude/**": false', '      "brain/**": false,\n      "claude/**": false'), "one line more, nothing else moved")
        self.assertEqual(contract._without_builds(new, both), new)
        for text in ('{}', '{"git": {}}', '{"git": {"deploymentEnabled": {}}}', '{"git":{"deploymentEnabled":{"main":true}},"cleanUrls":true}',
                     '{\n  "cleanUrls": true\n}\n', '{"a": {"git": {"b": 1}}, "c": "}"}', '{"git": {"deploymentEnabled": {"*": false}}}'):
            out = contract._without_builds(text, wip)
            self.assertIs(rules(out)["brain/**"], False, text)
            was = json.loads(text)
            self.assertEqual({k: v for k, v in json.loads(out).items() if k != "git"}, {k: v for k, v in was.items() if k != "git"})
            self.assertEqual({k: v for k, v in rules(out).items() if k != "brain/**"}, (was.get("git") or {}).get("deploymentEnabled", {}))
        for text in ('{"git": {"deploymentEnabled": false}}', '{"git": {"deploymentEnabled": {"**": false}}}', '{"git": {"deploymentEnabled": {"brain/wip/**": false}}}',
                     '{"git": {"deploymentEnabled": true}}', '{"git": 3}', '[]', '{ // a comment\n}', ''):
            self.assertEqual(contract._without_builds(text, wip), text)

    def test_the_rule_is_added_where_the_project_is_hosted(self):
        self.assertEqual(contract.quiet_hosting(self.p, contract.SIDE_BRANCHES), [], "nothing says that it is hosted")
        self.assertFalse((self.p / "vercel.json").exists())
        (self.p / "web").mkdir()
        (self.p / "web" / "vercel.json").write_text('{\n  "cleanUrls": true\n}\n')
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-qm", "hosted")
        self.assertIn("web/vercel.json (the brain's side branches no longer build a site)", self.boot())
        self.assertNotIn("vercel", sh(self.p, "git", "status", "--short"), "committed")
        self.assertNotIn("no longer build", self.boot())
        self.assertIn("web/vercel.json (branches of chats no longer build a preview)", contract.ensure_kit(self.p))
        self.assertEqual(json.loads((self.p / "web" / "vercel.json").read_text()),
                         {"cleanUrls": True, "git": {"deploymentEnabled": {"brain/**": False, "claude/**": False}}})
        (self.p / "web" / "vercel.json").unlink()
        (self.p / "NEEDS_YOU.md").write_text("Open https://garden-one.vercel.app and look.\n")
        self.assertEqual(contract.quiet_hosting(self.p, contract.SIDE_BRANCHES), ["vercel.json"])
        self.assertEqual(sorted(json.loads((self.p / "vercel.json").read_text())), ["$schema", "git"])
        (self.p / "vercel.json").unlink()
        (self.p / "NEEDS_YOU.md").unlink()
        m = json.loads((self.p / ".brain/project.json").read_text())
        (self.p / ".brain/project.json").write_text(json.dumps({**m, "release": {**m.get("release", {}), "live_url": "https://garden-one.vercel.app"}}))
        self.assertEqual(contract.quiet_hosting(self.p, contract.SIDE_BRANCHES), ["vercel.json"], "the address the brain itself was told")
        (self.p / "vercel.json").unlink()
        for file, where in (("web/package.json", "a vercel.json in the app's folder"), ("vercel.ts", "vercel.ts")):  # two files that Vercel would not take together
            (self.p / file).write_text("{}\n")
            sh(self.p, "git", "add", "-A")
            self.assertEqual(contract.quiet_hosting(self.p, contract.SIDE_BRANCHES), [], file)
            self.assertIn(f"set to false in {where}", contract.loud_hosting(self.p))
            sh(self.p, "git", "rm", "-q", "--cached", file)
            (self.p / file).unlink()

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

    def test_a_damaged_list_and_a_timer(self):
        d = self.child(self.opened())
        self.say(d, "Make the handle wider please")
        with open(d / said.REQUESTS, "ab") as f:
            f.write(b"\xe9\n")
        self.say(d, "And paint it green")
        self.say(d, "Check the other chats", source="schedule_wakeup")
        text = (d / said.REQUESTS).read_text()
        self.assertEqual([w.split("\n")[0] for _, w in said.entries(text)], ["Make the handle wider please", "And paint it green"])

    def say(self, d, prompt, **more):
        self.run_hook(d, hook_event_name="UserPromptSubmit", prompt=prompt, **more)

    def on_the_server(self, branch, want, seconds=20):
        """The push runs on its own: wait until the server has it."""
        import time
        for _ in range(seconds * 20):
            if sh(self.origin, "git", "rev-parse", "-q", "--verify", f"refs/heads/{branch}", ok=False) == want:
                return True
            time.sleep(0.05)
        return False

    def test_his_words_leave_a_clean_and_pushed_branch(self):
        d = self.child(self.opened())
        start = sh(d, "git", "rev-parse", "HEAD")
        self.say(d, "How is it going, is the part nearly done?")
        self.assertEqual(sh(d, "git", "status", "--porcelain"), "")
        self.assertEqual(sh(d, "git", "diff", "--name-only", start, "HEAD"), said.REQUESTS)
        self.assertEqual(sh(d, "git", "log", "-1", "--format=%s"), "chore(brain): his message [skip ci]")   # pushed alone
        self.assertTrue(self.on_the_server("claude/garden-menu", sh(d, "git", "rev-parse", "HEAD")))
        self.say(d, "Read this: " + "word " * 3000 + "END-OF-HIS-WORDS", attachments=[{"type": "image"}])
        self.say(d, "Read this: " + "word " * 3000 + "ANOTHER-END")
        self.assertEqual(sh(d, "git", "status", "--porcelain"), "")
        whole = [f.read_text() for f in (d / ".brain/requests").iterdir()]
        self.assertEqual((len(whole), sum("END-OF-HIS-WORDS" in w for w in whole)), (2, 1))
        self.assertLess(len((d / said.REQUESTS).read_text()), 5000)
        self.assertEqual(len(said.entries((d / said.REQUESTS).read_text())), 3)
        self.assertTrue(self.on_the_server("claude/garden-menu", sh(d, "git", "rev-parse", "HEAD")))
        self.say(d, "Like this one", attachments=[{"type": "image"}, {"type": "image"}])
        self.assertIn("Like this one\n[+2 pictures or file]\n", (d / said.REQUESTS).read_text())
        self.on_the_server("claude/garden-menu", sh(d, "git", "rev-parse", "HEAD"))

    def test_a_second_try_brings_his_words_and_nothing_the_chat_did_meanwhile(self):
        d = self.child(self.opened())
        first = self.base / "first-push-was-here"
        refuse = self.origin / "hooks" / "pre-receive"
        refuse.write_text(f"#!/bin/sh\n[ -e '{first}' ] && exit 0\ntouch '{first}'\nexit 1\n")
        refuse.chmod(0o755)
        self.say(d, "Make the handle wider please")
        his = sh(d, "git", "rev-parse", "HEAD")
        (d / "menu/half.html").write_text("half done\n")
        sh(d, "git", "add", "-A")
        sh(d, "git", "commit", "-qm", "not ready")
        self.assertTrue(self.on_the_server("claude/garden-menu", his))
        self.assertTrue(first.exists(), "the first push was refused")

    def test_the_chats_own_half_made_commit_is_left_as_it_is(self):
        d = self.child(self.opened())
        (d / "menu/new.html").write_text("staged\n")
        sh(d, "git", "add", "menu/new.html")
        (d / "menu/new.html").write_text("staged, then changed\n")
        (d / "shared.css").write_text("b{}\n")
        self.say(d, "Make the handle wider")
        self.assertEqual(sh(d, "git", "show", "--name-only", "--format=", "HEAD"), said.REQUESTS)
        self.assertEqual(sh(d, "git", "status", "--porcelain").splitlines(), ["AM menu/new.html", " M shared.css"])
        self.assertEqual(sh(d, "git", "show", ":menu/new.html"), "staged")
        self.assertTrue(self.on_the_server("claude/garden-menu", sh(d, "git", "rev-parse", "HEAD")))
        sh(d, "git", "commit", "-qam", "own work, not pushed yet")
        self.say(d, "And rounder")
        self.assertEqual(sh(d, "git", "log", "-1", "--format=%s"), "chore(brain): his message")   # it goes out with work that has to be tested
        self.assertEqual(sh(d, "git", "status", "--porcelain"), "")
        self.assertFalse(self.on_the_server("claude/garden-menu", sh(d, "git", "rev-parse", "HEAD"), 1), "its own commits are its own to push")

    def test_his_words_are_not_committed_where_that_would_disturb(self):
        d = self.child(self.opened())
        me = "claude/garden-menu"
        self.push(d, {"shared.css": "mine{}\n"}, "mine")
        sh(d, "git", "checkout", "-q", "-b", "claude/other", "HEAD~1")
        self.push(d, {"shared.css": "theirs{}\n"}, "theirs")
        sh(d, "git", "checkout", "-q", me)

        def held(why):
            before = sh(d, "git", "rev-parse", "HEAD"), sh(d, "git", "ls-files", "-s")
            self.say(d, f"Words during {why}")
            self.assertIn(f"Words during {why}", (d / said.REQUESTS).read_text())
            self.assertEqual((sh(d, "git", "rev-parse", "HEAD"), sh(d, "git", "ls-files", "-s")), before, why)
            (d / said.REQUESTS).unlink()

        for why, start, stop in (("merge", ["merge", "claude/other"], ["merge", "--abort"]), ("cherry-pick", ["cherry-pick", "claude/other"], ["cherry-pick", "--abort"]),
                                 ("rebase", ["rebase", "claude/other"], ["rebase", "--abort"]), ("revert", ["revert", "--no-commit", "HEAD"], ["revert", "--abort"]),
                                 ("squash", ["merge", "--squash", "claude/behind"], ["reset", "-q", "--hard"])):
            if why == "squash":
                sh(d, "git", "checkout", "-q", "-B", "claude/behind", "origin/claude/lead")
                self.push(d, {"b.txt": "b\n"}, "b")
                sh(d, "git", "checkout", "-q", "-B", "claude/squash", "HEAD~1")
            sh(d, "git", *start, ok=False)
            held(why)
            sh(d, "git", *stop)
        sh(d, "git", "checkout", "-q", me)
        (d / ".git/index.lock").write_text("")  # git is at work
        self.say(d, "Words during another git command")
        self.assertTrue((d / ".git/index.lock").exists())
        (d / ".git/index.lock").unlink()
        self.assertIn("another git command", (d / said.REQUESTS).read_text())
        self.assertNotIn("his message", sh(d, "git", "log", "--format=%s"))
        self.say(d, "And after it")  # the words that waited go along
        self.assertEqual(sh(d, "git", "status", "--porcelain"), "")
        self.assertIn("another git command", sh(d, "git", "show", f"HEAD:{said.REQUESTS}"))
        self.on_the_server(me, sh(d, "git", "rev-parse", "HEAD"))
        for why, branch in (("main", ["-B", "main", "origin/claude/lead"]), ("no branch", ["--detach", "origin/claude/lead"])):
            sh(d, "git", "checkout", "-q", *branch)
            held(why)

    def test_a_project_without_a_server_or_without_git_keeps_his_words(self):
        d = self.child(self.opened())
        sh(d, "git", "remote", "remove", "origin")
        self.say(d, "Words without a server")
        self.assertIn("Words without a server", sh(d, "git", "show", f"HEAD:{said.REQUESTS}"))
        import shutil
        shutil.rmtree(d / ".git")
        self.say(d, "Words without git")
        self.assertIn("in the chat on no branch)\n\nWords without git", (d / said.REQUESTS).read_text())


if __name__ == "__main__":
    unittest.main()
