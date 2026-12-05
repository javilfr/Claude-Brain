"""Pins for the token ledger and `brain close`: price lookup, transcript
reading, the run record of a session without a transcript, and the options
`close` accepts."""
import argparse
import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from engine import common as c, ledger

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "ledger"
MAIN = FIX / "sess-1.jsonl"
CFG = {"models": {"claude-opus-5-5": {"alias": "opus", "in": 1.0}, "claude-sonnet-5-5": {"alias": "sonnet", "in": 2.0}},
       "fallback_price": {"in": 9.0}}


def write_rows(path: Path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


class PricePins(unittest.TestCase):
    def test_a_model_is_found_by_id_alias_or_dated_id_else_the_fallback(self):
        self.assertEqual(ledger.rates_for("claude-opus-5-5", CFG)["in"], 1.0)
        self.assertEqual(ledger.rates_for("sonnet", CFG)["in"], 2.0)  # alias only
        self.assertEqual(ledger.rates_for("claude-sonnet-5-5-20261101", CFG)["in"], 2.0)  # id plus a date
        self.assertEqual(ledger.rates_for("mystery", CFG)["in"], 9.0)
        self.assertEqual(ledger.rates_for("mystery", {}), {})
        self.assertEqual(ledger._alias("claude-opus-5-5", CFG), "opus")
        self.assertEqual(ledger._alias("mystery", CFG), "mystery")
        self.assertEqual(ledger._alias("", CFG), "")


class TranscriptPins(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def user(self, content):
        return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "content": content}]}}

    def test_big_tool_results_are_counted_from_text_or_block_lists(self):
        t = self.tmp / "t.jsonl"
        limit = ledger.BIG_TOOL_RESULT_TOKENS * 4  # characters at 4 per token
        write_rows(t, [self.user("x" * limit),  # exactly at the limit: not big
                       self.user("x" * (limit + 1)),
                       self.user([{"type": "text", "text": "y" * (limit // 2)}, {"type": "text", "text": "y" * (limit // 2 + 1)}]),
                       self.user([{"type": "text", "text": "y" * limit}, "junk", {"type": "image"}]),
                       self.user(None)])
        self.assertEqual(ledger.read_transcript(t)["big_tool_results"], 2)

    def test_wall_time_is_minutes_to_one_decimal_and_zero_without_timestamps(self):
        t = self.tmp / "t.jsonl"
        write_rows(t, [{"type": "user", "timestamp": "2026-11-10T10:00:00Z", "message": {"content": "a"}},
                       {"type": "user", "timestamp": "2026-11-10T10:01:40Z", "message": {"content": "b"}},
                       {"type": "user", "timestamp": "garbage", "message": {"content": "c"}}])
        s = ledger.summarise(t, [], CFG)
        self.assertEqual(s["wall_minutes"], 1.7)
        self.assertEqual((s["first"], s["last"]), ("2026-11-10T10:00:00Z", "2026-11-10T10:01:40Z"))
        empty = self.tmp / "e.jsonl"
        write_rows(empty, [{"type": "user", "message": {"content": "a"}}])
        s = ledger.summarise(empty, [], CFG)
        self.assertEqual((s["wall_minutes"], s["first"], s["last"]), (0.0, "", ""))

    def test_summary_of_no_transcript_is_all_zero(self):
        s = ledger.summarise(None, [], CFG)
        self.assertEqual((s["totals"]["messages"], s["totals"]["cost"], s["main_model"], s["helpers"]), (0, 0.0, "", 0))
        self.assertEqual((s["cache_read_share"], s["helper_cost_share"]), (0.0, 0.0))


class CliPins(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.brain = self.tmp / "brain"
        (self.brain / "memory").mkdir(parents=True)
        shutil.copy(ROOT / "memory" / "models.json", self.brain / "memory" / "models.json")
        self.proj = self.tmp / "proj"
        (self.proj / ".brain" / "log").mkdir(parents=True)
        c.write_json(self.proj / ".brain" / "project.json",
                     {"contract": 1, "project": {"id": "p", "title": "T"}, "family": "software",
                      "gates": [{"id": "checks", "kind": "command", "command": "make test"}]})
        write_rows(self.proj / ".brain" / "log" / "gates.jsonl",
                   [{"session": "sess-1", "gate": "checks", "exit": 0, "at": "2026-11-10T10:05:00Z", "commit": "abc"}])
        env = mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-11-10T11:00:00Z", "HOME": str(self.tmp / "home"),
                                           "BRAIN_SESSION_ID": "sess-1"})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("BRAIN_TRANSCRIPT", None)
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)

    def parser(self):
        p = argparse.ArgumentParser(prog="brain")
        ledger.register(p.add_subparsers())
        return p

    def run_cmd(self, *argv, transcript=MAIN):
        args = self.parser().parse_args(list(argv))
        args.brain_root = self.brain
        buf = io.StringIO()
        env = {"BRAIN_TRANSCRIPT": str(transcript)} if transcript else {}
        with mock.patch.dict(os.environ, env), redirect_stdout(buf):
            code = args.func(args)
        return code, buf.getvalue()

    def close(self, *argv, transcript=MAIN):
        return self.run_cmd("close", "--project", str(self.proj), *argv, transcript=transcript)

    def inbox(self):
        (f,) = (self.brain / "learning" / "inbox").glob("*.jsonl")
        return c.read_jsonl(f)

    def test_ledger_command_prints_the_summary_or_says_there_is_no_transcript(self):
        code, out = self.run_cmd("ledger")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("session sess-1: 30.0 min, 1 helper(s), main model claude-opus-5-5"), out)
        code, out = self.run_cmd("ledger", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["totals"]["out"], 1300)
        code, out = self.run_cmd("ledger", "--session", "nope", transcript=self.tmp / "gone.jsonl")
        self.assertEqual((code, out), (1, "no transcript found for session nope\n"))
        # a path that exists but is a folder is not a transcript either
        code, out = self.run_cmd("ledger", transcript=self.tmp)
        self.assertEqual(code, 1)

    def test_close_accepts_every_tier_and_has_check_value(self):
        for tier in ("0", "1", "2", "3"):
            self.assertEqual(self.close("--tier", tier, "--class", "build")[0], 0, tier)
        for val in ("0", "1"):
            code, out = self.close("--has-check", val, "--tier", "1", "--class", "build")
            self.assertEqual(code, 0, out)
            (o,) = [r for r in self.inbox() if r["kind"] == "outcome"]
            self.assertEqual(o["has_check"], val == "1")
        for val in ("0", "1"):
            self.assertEqual(self.close("--explored", val, "--class", "build", "--tier", "1")[0], 0)
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                self.parser().parse_args(["close", "--tier", "4"])
            with self.assertRaises(SystemExit):
                self.parser().parse_args(["close", "--has-check", "2"])

    def test_negative_estimates_are_refused_and_zero_is_kept(self):
        for flag in ("--est-tokens", "--est-minutes"):
            code, out = self.close(flag, "-1")
            self.assertEqual(code, 2, flag)
            self.assertEqual(out, f"{flag} must not be negative\n")
        self.assertEqual(self.close("--propensity", "0")[0], 2)
        self.assertEqual(self.close("--propensity", "1.5")[0], 2)
        code, out = self.close("--est-tokens", "0", "--est-minutes", "0", "--propensity", "1", "--class", "build", "--tier", "1")
        self.assertEqual(code, 0, out)
        (o,) = [r for r in self.inbox() if r["kind"] == "outcome"]
        self.assertEqual((o["est_tokens"], o["propensity"]), (0, 1.0))

    def test_run_record_of_a_session_without_a_transcript_says_usage_unknown(self):
        ledger.capture(self.brain, "sess-1", None, [], self.proj, outcome="ok", classes=["build"], tier=1)
        (rec,) = (self.proj / ".brain" / "log").glob("*-sess-1.json")
        self.assertEqual(c.read_json(rec)["usage"], "unknown")
        ledger.capture(self.brain, "sess-1", MAIN, [], self.proj, outcome="ok", classes=["build"], tier=1)
        (rec,) = (self.proj / ".brain" / "log").glob("*-sess-1.json")
        run = c.read_json(rec)
        self.assertNotIn("usage", run)
        self.assertEqual(run["wall_minutes"], 30.0)
        self.assertEqual([g["gate"] for g in run["gates"]], ["checks"])

    def test_capture_numbers_land_in_the_inbox(self):
        ledger.capture(self.brain, "sess-1", MAIN, [], self.proj, outcome="ok", classes=["build"], tier=2)
        recs = self.inbox()
        led = next(r for r in recs if r["kind"] == "ledger")
        self.assertEqual((led["family"], led["task_class"], led["tier"], led["outcome"], led["wall_minutes"]),
                         ("software", "build", 2, "ok", 30.0))
        (o,) = [r for r in recs if r["kind"] == "outcome"]
        self.assertEqual((o["passed"], o["first_pass"], o["rework"], o["has_check"]), (True, True, 0, True))


if __name__ == "__main__":
    unittest.main()
