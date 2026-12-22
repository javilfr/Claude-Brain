"""``brain week``: the share of the week's allowance, read from one tiny chat."""
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from engine import week

EVENT = {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "resetsAt": 1798074000, "rateLimitType": "seven_day",
                                                         "unifiedWindows": {"seven_day": {"utilization": 0.45, "resetsAt": 1798074000, "status": "allowed"}}}}
STREAM = "\n".join(json.dumps(e) if isinstance(e, dict) else e for e in ({"type": "system"}, "not json", {"type": "assistant", "rate_limit_info": None}, EVENT, {"type": "result"}))


class Week(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict(os.environ, {"BRAIN_HOOK_STATE": self.tmp.name, "BRAIN_WEEK": ""})
        env.start()
        self.addCleanup(env.stop)

    def test_it_is_read_once_and_kept_for_five_minutes(self):
        with mock.patch.object(week, "ask", return_value=STREAM) as ask:
            self.assertEqual(week.read(), {"used": 0.45, "resets": 1798074000})
            self.assertEqual(week.read(), {"used": 0.45, "resets": 1798074000})
            self.assertEqual(ask.call_count, 1)
            old = time.time() - week.FRESH - 1
            os.utime(Path(self.tmp.name) / "week.json", (old, old))
            week.read()
            self.assertEqual(ask.call_count, 2)

    def test_what_cannot_be_read_is_not_guessed(self):
        kept = Path(self.tmp.name) / "week.json"
        for stream in ("", "garbage", json.dumps({"type": "rate_limit_event", "rate_limit_info": {"status": "allowed"}}), json.dumps([1])):
            kept.unlink(missing_ok=True)
            with mock.patch.object(week, "ask", return_value=stream) as ask:
                self.assertIsNone(week.read(), stream)
                self.assertIsNone(week.read())
                self.assertEqual(ask.call_count, 1, "a service that hangs is asked once in five minutes")
        kept.unlink()
        self.assertEqual(week.lines(None), [])
        with mock.patch.object(week.shutil, "which", return_value=None):
            self.assertEqual(week.ask(), "")
        with mock.patch.dict(os.environ, {"BRAIN_WEEK": "off"}), mock.patch.object(week, "ask") as ask:
            self.assertIsNone(week.read())
            ask.assert_not_called()

    def test_the_small_chat_loads_nothing_and_leaves_nothing(self):
        with mock.patch.object(week.shutil, "which", return_value="/bin/claude"), mock.patch.object(week.subprocess, "run") as run:
            week.ask()
        argv = run.call_args.args[0]
        self.assertTrue(argv[argv.index("--model") + 1].startswith("claude-haiku"))
        for flag, value in (("--tools", ""), ("--setting-sources", "")):
            self.assertEqual(argv[argv.index(flag) + 1], value)
        self.assertIn("--no-session-persistence", argv)
        self.assertLessEqual(run.call_args.kwargs["timeout"], 30)

    def test_he_reads_a_share_and_a_time_and_the_chat_what_to_do_when_it_is_nearly_all(self):
        (one,) = week.lines({"used": 0.45, "resets": 1798074000})
        self.assertEqual(one, "the week: 45% of the allowance used, all chats together; it starts again 23 Dec, 8:00 pm (Miami)")
        self.assertEqual(week.lines({"used": 0.45, "resets": 1798074000}, only_when_full=True), [])
        two = week.lines({"used": 0.88, "resets": 1798074000}, only_when_full=True)
        self.assertEqual(len(two), 2)
        self.assertIn("`send_later` at 2026-12-24T01:05:00Z", two[1])


if __name__ == "__main__":
    unittest.main()
