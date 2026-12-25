"""How large a chat grows: held to 40% of his bar, and made small between two parts (engine/size.py)."""
import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from engine import size, state

ROOT = Path(__file__).resolve().parents[1]
HELD = {size.WINDOW: "400000", size.PERCENT: "42"}


def said(tokens, **more) -> str:
    """One answer of the chat, as its own record has it."""
    use = {"input_tokens": 3, "cache_read_input_tokens": tokens - 1003, "cache_creation_input_tokens": 1000, "output_tokens": 500}
    return json.dumps({"type": "assistant", "isSidechain": False, "message": {"role": "assistant", "usage": use}, **more}, separators=(",", ":")) + "\n"


BOUNDARY = json.dumps({"type": "system", "subtype": "compact_boundary", "compactMetadata": {"preTokens": 170000}}, separators=(",", ":")) + "\n"
QUOTED = json.dumps({"type": "user", "message": {"content": 'grep "compact_boundary" found "usage" of an "assistant"'}}, separators=(",", ":")) + "\n"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.record = self.home / "projects" / "-nowhere" / "chat.jsonl"
        self.record.parent.mkdir(parents=True)
        self.settings = self.home / ".claude" / "settings.json"
        env = mock.patch.dict(os.environ, {"HOME": str(self.home), "CLAUDE_CODE_REMOTE": "true", "BRAIN_TRANSCRIPT": str(self.record)})
        env.start()
        self.addCleanup(env.stop)

    def env(self) -> dict:
        return json.loads(self.settings.read_text())["env"]


class TheLimit(Base):
    def test_the_percent_never_lets_a_chat_grow_over_his_forty(self):
        for window in (190_000, 200_000, 400_000, 1_000_000):
            at = (window - size.RESERVED) * size.percent(size.MOST, window) // 100
            self.assertTrue(150_000 < at <= size.MOST, (window, at))
        self.assertEqual(size.percent(size.MOST), 42)

    def test_it_is_written_once_and_everything_else_stays(self):
        self.assertTrue(size.keep(), "also where no file is yet")
        self.assertEqual(self.env(), HELD)
        self.settings.write_text(json.dumps({"modelSettings": {"m": {"autoCompactWindow": 190000}}, "hooks": {"Stop": []}, "env": {"A": "1", size.PERCENT: "92"}}))
        self.assertTrue(size.keep())
        self.assertEqual(json.loads(self.settings.read_text()), {"modelSettings": {"m": {"autoCompactWindow": 190000}}, "hooks": {"Stop": []}, "env": {"A": "1", **HELD}})
        self.assertFalse(size.keep())

    def test_his_computer_and_a_file_nobody_can_read_stay_as_they_are(self):
        self.settings.parent.mkdir()
        for broken in ("{broken", "[1]", '{"env": ["odd"]}'):
            self.settings.write_text(broken)
            self.assertFalse(size.keep())
            self.assertEqual(self.settings.read_text(), broken)
        self.settings.unlink()
        with mock.patch.dict(os.environ):
            del os.environ["CLAUDE_CODE_REMOTE"]
            self.assertFalse(size.keep())
        self.assertFalse(self.settings.exists())

    def test_every_command_sets_it_and_so_does_the_start_of_a_chat(self):
        env = {**os.environ, "BRAIN_SESSION_ID": "limit"}
        for command, given in (([ROOT / "bin" / "brain", "route", "make the lighthouse red"], ""),
                               ([ROOT / ".claude" / "hooks" / "session_start.py"], json.dumps({"session_id": "limit", "source": "startup", "cwd": str(ROOT)}))):
            r = subprocess.run([sys.executable, *map(str, command)], input=given, capture_output=True, text=True, env=env, timeout=60)
            self.assertEqual((r.returncode, self.env()), (0, HELD), r.stderr)
            self.settings.unlink()


class HowLarge(Base):
    def test_the_last_answer_of_the_chat_itself_counts(self):
        self.record.write_text(said(90_000) + said(131_000) + said(30_000, isSidechain=True) + QUOTED + '{"half a li')
        self.assertEqual(size.chat_size(self.record), 131_000)

    def test_unknown_after_a_compaction_and_without_a_record(self):
        self.record.write_text(said(170_000) + BOUNDARY + QUOTED)
        self.assertEqual(size.chat_size(self.record), 0)
        self.assertEqual((size.chat_size(None), size.chat_size(self.home / "none.jsonl"), size.note(self.home / "none.jsonl")), (0, 0, ""))

    def test_the_chat_hears_of_it_from_thirty_percent_on(self):
        self.record.write_text(said(119_000))
        self.assertEqual(size.note(), "")
        self.record.write_text(said(121_000))
        self.assertIn("121,000", size.note())
        self.assertIn("`BRAIN compact`", size.note())


class MadeSmall(Base):
    def compact(self, tokens, folder=None):
        self.record.write_text(said(tokens))
        out = io.StringIO()
        with mock.patch.object(size, "NOTICED", 0), mock.patch.object(size.subprocess, "Popen") as self.left, mock.patch.object(state, "autosave", return_value=["shells"]) as self.saved, \
                mock.patch.object(state, "save_words"), mock.patch.object(size.c, "BRAIN_ROOT", folder or self.home / "Claude-Brain"), contextlib.redirect_stdout(out):
            return size.cmd_compact(None), out.getvalue()

    def test_a_chat_with_room_goes_on(self):
        size.keep()
        code, out = self.compact(95_000)
        self.assertEqual((code, self.env(), self.saved.called, self.left.called), (0, HELD, False, False))
        self.assertIn("23% of his bar", out)

    def test_it_saves_first_and_then_goes_below_the_present_size(self):
        size.keep()
        for tokens in (120_000, 131_000, 159_000):
            code, out = self.compact(tokens)
            at = (size.BAR - size.RESERVED) * int(self.env()[size.PERCENT]) // 100
            self.assertTrue(110_000 < at < tokens, "low enough to come at once, high enough not to come twice")
            self.assertEqual((code, self.saved.call_count, self.left.call_count), (0, 1, 1))
            self.assertIn("saved: shells", out)
            self.assertIn("`BRAIN resume`", out)

    def test_a_repository_with_a_limit_of_its_own_wins_and_the_chat_is_told(self):
        brain = self.home / "Claude-Brain"
        there = self.home / "shells" / ".claude" / "settings.json"
        there.parent.mkdir(parents=True)
        brain.mkdir()
        there.write_text(json.dumps({"env": HELD}))
        folder = re.sub(r"[^A-Za-z0-9]", "-", str(self.home / "shells"))
        self.record.parent.rename(self.home / "projects" / folder)
        self.record = self.home / "projects" / folder / "chat.jsonl"
        with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(self.record)}):
            code, out = self.compact(131_000)
        self.assertEqual((code, self.left.called, self.settings.exists()), (1, False, False))
        self.assertIn(str(there), out)

    def test_on_his_computer_he_does_it_himself(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_REMOTE": ""}):
            self.assertEqual(self.compact(131_000), (1, "saved: shells\nonly a cloud chat can do this: he types /compact\n"))

    def test_the_limit_comes_back_after_the_compaction_and_also_without_one(self):
        self.record.write_text(BOUNDARY + said(131_000))
        start = self.record.stat().st_size
        size._set({size.PERCENT: "32"})
        size.watch(self.record, start, seconds=0.05, pause=0.01)
        self.assertEqual(self.env(), HELD, "it never came")
        size._set({size.PERCENT: "32"})
        left = subprocess.Popen([sys.executable, "-B", "-m", "engine.size", str(self.record), str(start)], cwd=ROOT)
        self.addCleanup(left.kill)
        time.sleep(0.5)
        self.assertEqual((left.poll(), self.env()[size.PERCENT]), (None, "32"), "an older compaction does not count")
        with self.record.open("a") as f:
            f.write(QUOTED + BOUNDARY)
        self.assertEqual(left.wait(timeout=20), 0)
        self.assertEqual(self.env(), HELD)


class TheSummary(Base):
    HOOK = ROOT / ".claude" / "hooks" / "short_summary.py"

    def hook(self, path=HOOK):
        spec = importlib.util.spec_from_file_location("one_of_two", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def test_a_chat_with_the_brain_and_one_without_hear_the_same(self):
        self.assertEqual(self.hook().SHORT, self.hook(ROOT / "contract/template/.brain/hooks/chat.py").SHORT)
        self.assertIn("1,200 words", self.hook().SHORT)
        self.assertIn("1,200 words", (ROOT / "CLAUDE.md").read_text().split("# Compact instructions")[1])

    def test_it_speaks_once_for_each_compaction_and_never_stands_in_its_way(self):
        hook = self.hook()

        def run(given, fails=None):
            out = io.StringIO()
            with mock.patch.object(sys, "stdin", io.StringIO(given)), mock.patch.object(state, "save_words"), \
                    mock.patch.object(state, "autosave", side_effect=fails) as saved, contextlib.redirect_stdout(out):
                self.assertEqual(hook.main(), 0)
            return out.getvalue().strip(), saved.call_count
        self.record.write_text(said(131_000))
        of = lambda folder: json.dumps({"session_id": "short", "transcript_path": str(self.record), "cwd": str(folder)})
        for nothing in ("", "{broken", "[1]", "{}", '{"session_id": 7}', of(self.home)):
            self.assertEqual(run(nothing), ("", 0), nothing)
        self.assertEqual(run(of(ROOT)), (hook.SHORT, 1))
        self.assertEqual(run(of(ROOT)), ("", 0), "registered twice, heard once")
        with self.record.open("a") as f:
            f.write(BOUNDARY + said(150_000))
        self.assertEqual(run(of(ROOT), fails=OSError("no network")), (hook.SHORT, 1), "the next compaction, and saving fails")


if __name__ == "__main__":
    unittest.main()
