"""What he typed is kept word for word in the project (audit, 22 Dec 2026).

Thirteen of fourteen messages of one real long chat never reached the project:
the hook that saved them does not run in two-repository chats, boot saved the
first one only, and a message typed while Claude works is stored in a form
nothing read."""
import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from engine import said


def typed(text, at="2026-12-22T03:26:47.123Z", **more):
    """A message sent at the prompt, as Claude Code 2.1.354 stores it."""
    return {"type": "user", "timestamp": at, "origin": {"kind": "human"}, "message": {"role": "user", "content": text}, **more}


def queued(text, at="2026-12-22T03:40:02Z", mode="prompt", kind="human"):
    """A message sent while Claude was working."""
    return {"type": "attachment", "timestamp": "2026-12-22T04:00:00Z",
            "attachment": {"type": "queued_command", "prompt": text, "commandMode": mode, "origin": {"kind": kind}, "timestamp": at}}


class ReadingTheTranscript(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.f = Path(self._tmp.name) / "t.jsonl"

    def write(self, *rows, tail=""):
        self.f.write_text("".join(json.dumps(r) + "\n" for r in rows) + tail, encoding="utf-8")

    def texts(self, start=0):
        return [t for _, t in said.turns(self.f, start)[0]]

    def test_messages_at_the_prompt_and_while_working_are_both_read_with_their_own_time(self):
        self.write(typed("Make the header smaller"), queued("Also keep the clock"),
                   typed([{"type": "text", "text": "Like this"}, {"type": "image", "source": {}}, {"type": "image", "source": {}}]))
        got, _ = said.turns(self.f)
        self.assertEqual(got, [("2026-12-22T03:26:47.123Z", "Make the header smaller"), ("2026-12-22T03:40:02Z", "Also keep the clock"),
                               ("2026-12-22T03:26:47.123Z", "Like this\n[+2 pictures or file]")])

    def test_what_a_machine_wrote_is_never_taken_for_him(self):
        self.write(
            typed("x", isMeta=True), typed("x", isSidechain=True), typed("the summary of the chat", isCompactSummary=True),
            typed([{"type": "tool_result", "content": "file text"}]),
            typed("report from a child", origin={"kind": "peer"}),
            queued("<task-notification>done</task-notification>", mode="task-notification", kind="task-notification"),
            queued("task finished", mode="task-notification"),
            typed("<command-name>/model</command-name>"), typed("[Request interrupted by user]"), typed("Tool loaded."),
            typed("<system-reminder>be brief</system-reminder>"), typed("Another Claude session sent a message: hi"),
            {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": 'type "user" here'}]}},
            {"type": "attachment", "attachment": {"type": "file", "prompt": "x"}}, "not a row")
        self.assertEqual(self.texts(), [])

    def test_reading_goes_on_where_it_stopped_and_waits_for_a_half_written_line(self):
        self.write(typed("one message"), tail=json.dumps(typed("two messages"))[:40])
        got, end = said.turns(self.f)
        self.assertEqual([t for _, t in got], ["one message"])
        self.write(typed("one message"), typed("two messages"))
        self.assertEqual(self.texts(end), ["two messages"])
        self.assertEqual(said.turns(self.f.with_name("missing.jsonl"), 7), ([], 7))


class TheProjectsList(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.p = Path(self._tmp.name) / "project"
        self.p.mkdir()
        self.f = self.p / said.REQUESTS

    def test_each_message_once_with_both_clocks_and_nothing_rewritten(self):
        self.assertEqual(said.add(self.p, [("2026-12-22T03:26:47Z", "Make the header smaller"), ("2026-12-22T03:28:00Z", "Make  the header smaller ")]), 1)
        first = self.f.read_text()
        self.assertIn("## 2026-12-22 03:26 UTC (10:26 pm Miami)\n\nMake the header smaller\n", first)
        self.assertEqual(said.add(self.p, [("2026-12-22T03:27:10Z", "Make the header smaller")]), 0)  # the hook saved it, then boot saw it
        self.assertEqual(said.add(self.p, [("2026-12-22T09:00:00Z", "Make the header smaller")]), 1)  # said again hours later: a new wish
        self.assertTrue(self.f.read_text().startswith(first))
        self.assertEqual(len(said.entries(self.f.read_text())), 2)

    def test_a_list_in_the_old_form_is_continued_not_repeated(self):
        self.f.parent.mkdir()
        self.f.write_text("# Requests\n\n## 2026-12-05 06:00 UTC · via boot\n\nBuild the report\n")
        self.assertEqual(said.add(self.p, [("2026-12-05T06:01:00Z", "Build the report"), ("2026-12-05T07:00:00Z", "Add a chart")]), 1)
        self.assertEqual([b for _, b in said.entries(self.f.read_text())], ["Build the report", "Add a chart"])

    def test_a_very_long_paste_goes_to_its_own_file(self):
        said.add(self.p, [("2026-12-22T03:26:47Z", "Read this: " + "word " * 3000)])
        text = self.f.read_text()
        self.assertLess(len(text), 2200)
        self.assertIn("the whole text is in .brain/requests/2026-12-22-0326.md", text)
        self.assertGreater(len((self.p / ".brain/requests/2026-12-22-0326.md").read_text()), 14000)

    def test_keys_and_passwords_are_left_out_and_a_pasted_heading_does_not_split_a_message(self):
        said.add(self.p, [("2026-12-22T03:26:47Z", "The password is hunter2222 and the key sk-ant-abcdefghijklmnop123456.\n## 2026-01-01 10:00 UTC\nnot a new one")])
        text = self.f.read_text()
        for leak in ("hunter2222", "abcdefghijklmnop"):
            self.assertNotIn(leak, text)
        self.assertEqual(len(said.entries(text)), 1)

    def test_recent_shows_newest_first_skips_a_bare_continue_and_folds_pastes(self):
        said.add(self.p, [("2026-12-22T01:00:00Z", "Build the ledger page with one row per watch"),
                          ("2026-12-22T02:00:00Z", 'Use these notes <pasted_content id="ab12">' + "note " * 50 + '</pasted_content id="ab12"> for the plan'),
                          ("2026-12-22T03:26:47Z", "Continue")])
        got = said.recent(self.p, 3)
        self.assertEqual(len(got), 2)
        self.assertTrue(got[0].startswith("21 Dec, 9:00 pm: Use these notes [pasted text, 250 characters] for the plan"), got[0])
        self.assertTrue(got[1].startswith("21 Dec, 8:00 pm: Build the ledger page"))
        self.assertEqual(said.recent(self.p.parent), [])

    def test_sync_reads_only_what_is_new_and_starts_over_when_the_list_is_gone(self):
        t = Path(self._tmp.name) / "t.jsonl"
        t.write_text(json.dumps(typed("First wish of this chat")) + "\n")
        with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(t), "BRAIN_HOOK_STATE": str(Path(self._tmp.name) / "marks")}):
            self.assertEqual(said.sync(self.p, "s-1"), 1)
            self.assertEqual(said.sync(self.p, "s-1"), 0)
            with open(t, "a") as f:
                f.write(json.dumps(queued("And a second, sent mid-work")) + "\n")
            with mock.patch.object(said, "turns", wraps=said.turns) as reader:
                self.assertEqual(said.sync(self.p, "s-1"), 1)
            self.assertGreater(reader.call_args.args[1], 0)  # not from the beginning again
            self.f.unlink()  # a fresh clone in the same chat
            self.assertEqual(said.sync(self.p, "s-1"), 2)
        with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(t) + ".gone"}):
            self.assertEqual(said.sync(self.p, "s-1"), 0)


class MiamiTime(unittest.TestCase):
    def test_summer_and_winter_and_the_hours_of_the_change(self):
        for stamp, want in (("2026-12-22T03:26:47Z", "21 Dec, 10:26 pm"), ("2026-07-04T16:05:00Z", "4 Jul, 12:05 pm"),
                            ("2026-03-08T06:59:00Z", "8 Mar, 1:59 am"), ("2026-03-08T07:00:00Z", "8 Mar, 3:00 am"),
                            ("2026-11-01T05:59:00Z", "1 Nov, 1:59 am"), ("2026-11-01T06:00:00Z", "1 Nov, 1:00 am")):
            self.assertEqual(said.miami(stamp), want)
        self.assertEqual(said.miami(dt.datetime(2026, 12, 22, 5, 0, tzinfo=dt.timezone.utc)), "22 Dec, 12:00 am")
        self.assertEqual(said.miami("not a time"), "not a time")

    def test_it_agrees_with_the_time_zone_files_where_there_are_any(self):
        try:
            from zoneinfo import ZoneInfo
            zone = ZoneInfo("America/New_York")
        except Exception:
            self.skipTest("no time-zone files here")
        t = dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc)
        for _ in range(3 * 365 * 4):
            self.assertEqual(said.eastern(t).replace(tzinfo=None), t.astimezone(zone).replace(tzinfo=None), t)
            t += dt.timedelta(hours=6, minutes=1)


if __name__ == "__main__":
    unittest.main()
