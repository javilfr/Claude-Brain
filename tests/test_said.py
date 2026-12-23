"""What he typed is kept word for word in the project (audit, 22 Dec 2026).

Thirteen of fourteen messages of one real long chat never reached the project:
the hook that saved them does not run in two-repository chats, boot saved the
first one only, and a message typed while Claude works is stored in a form
nothing read."""
import datetime as dt
import importlib.util
import json
import os
import random
import re
import string
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from engine import branches, common as c, said

ROOT = Path(__file__).resolve().parents[1]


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


class StillUnanswered(unittest.TestCase):
    """His messages, for as long as Claude has written him nothing worth calling an answer."""
    RUNS = {"type": "assistant", "message": {"id": "now", "role": "assistant", "content": [{"type": "tool_use", "id": "t9", "name": "Bash", "input": {"command": "python3 /b/bin/brain save"}}]}}
    DONE = {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t9", "content": "ok"}]}}

    def left(self, *rows):
        return (self.all(*rows, self.RUNS) or [None])[-1]

    def all(self, *rows):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "chat.jsonl"
            p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(p)}):
                return said.waiting("save", "s")

    @staticmethod
    def wrote(text, **more):
        return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}, **more}

    def test_until_there_is_more_than_a_line(self):
        ask = typed("First tell me where we are, then go on.")
        self.assertEqual(self.left(ask)[1], "First tell me where we are, then go on.")
        self.assertIsNotNone(self.left(ask, self.wrote("The check runs in the background while I photograph the screens.")))
        self.assertIsNone(self.left(ask, self.wrote("The redesign is built. " * 30)))
        short = self.wrote("All of it is live, and nothing waits for you.")
        self.assertIsNotNone(self.left(ask, short))              # in passing
        short["message"]["stop_reason"] = "end_turn"
        self.assertIsNone(self.left(ask, short))                 # the turn ended with it
        # what only a helper wrote, or what Claude thought, he never sees
        self.assertIsNotNone(self.left(ask, self.wrote("Seven defects. " * 60, isSidechain=True)))
        self.assertIsNotNone(self.left(ask, {"type": "assistant", "message": {"content": [{"type": "thinking", "thinking": "The redesign is built. " * 30}]}}))
        # a newer message of his waits again; a tool's answer is not a message of his
        self.assertEqual(self.left(ask, self.wrote("The redesign is built. " * 30), queued("And the colours?"))[1], "And the colours?")
        result = {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": "ok"}]}}
        self.assertIsNone(self.left(ask, self.wrote("The redesign is built. " * 30), result))

    def test_without_a_record_nothing_is_claimed(self):
        self.assertIsNone(self.left())
        with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": "/nowhere/chat.jsonl"}):
            self.assertEqual(said.waiting("save", "s"), [])

    def test_a_long_chat_is_read_from_its_end(self):
        with mock.patch.object(said, "TAIL", 2000):
            old, ask = typed("Old question: where are we?"), typed("New question: where are we?", at="2026-12-22T05:00:00Z")
            self.assertEqual(self.left(old, self.wrote("x" * 5000), ask)[1], "New question: where are we?")

    def test_all_he_wrote_since_the_last_answer_counts(self):
        a, b, picture = typed("Where are we?"), queued("And make the header blue."), typed([{"type": "image", "source": {}}], at="2026-12-22T04:10:00Z")
        said_ = lambda *rows: [t for _, t in self.all(*rows, self.RUNS)]
        self.assertEqual(said_(typed("Old"), self.wrote("x" * 400), a, self.wrote("One moment."), b, picture), ["Where are we?", "And make the header blue.", "[+1 picture or file]"])

    def test_only_a_command_of_the_chat_itself_is_told(self):
        """A helper has the chat's id in its shell; its calls stand in a file of its own."""
        ask = typed("Where are we?")
        other = lambda name, i, m, run="npm test": {"type": "assistant", "message": {"id": m, "role": "assistant", "content": [{"type": "tool_use", "id": i, "name": name, "input": {"command": run}}]}}
        self.assertEqual(len(self.all(ask, self.RUNS)), 1)
        self.assertEqual(len(self.all(ask, other("Bash", "t8", "now", "$BRAIN save"), self.RUNS, self.DONE)), 1)      # two at once, one has ended
        self.assertEqual(len(self.all(ask, other("Agent", "a1", "now"), self.RUNS)), 1)
        for rows in ((ask,), (ask, self.RUNS, self.DONE), (ask, other("Agent", "a1", "x")), (ask, self.RUNS, self.DONE, other("Agent", "a1", "x")),
                     (self.RUNS, ask, other("Agent", "a1", "x")), (ask, {**self.RUNS, "isSidechain": True}), (ask, other("Bash", "t8", "x")),  # the chat runs something else meanwhile
                    
                     (ask, other("Bash", "t8", "cut off"), self.RUNS, self.DONE, other("Agent", "a1", "x"))):
            self.assertEqual(self.all(*rows), [], rows)

    def test_pictures_after_his_message_do_not_hide_it_and_cost_no_time(self):
        import time
        look = {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "p", "content": [
            {"type": "image", "source": {"type": "base64", "data": "A" * 1_500_000}}]}]}}
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "chat.jsonl"
            with p.open("w", encoding="utf-8") as f:
                for row in (typed("Where are we?"), *[look] * 45, self.RUNS):
                    f.write(json.dumps(row) + "\n")
            with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(p)}), mock.patch.object(said.json, "loads", side_effect=json.loads) as parsed:
                took = []
                for _ in range(3):
                    at = time.perf_counter()
                    self.assertEqual([m for _, m in said.waiting("save", "s")], ["Where are we?"])
                    took.append(time.perf_counter() - at)
                self.assertEqual(parsed.call_count, 6)     # his message and the call, never a picture
        self.assertLess(min(took), 1.0)                    # 0.05 s on a quiet machine; the limit is for a busy one

    def test_lines_are_read_backwards_whatever_the_block(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "x"
            for text in (b"", b"a", b"a\n", b"one\n\ntwo two two\nthree", b"\n\n", b"long" * 9 + b"\nb\n"):
                p.write_bytes(text)
                for block in (1, 2, 3, 5, 100):
                    self.assertEqual(list(said._backwards(p, 1000, block)), text.split(b"\n")[::-1], (text, block))
            p.write_bytes(b"first\nsecond\nthird")
            self.assertEqual(list(said._backwards(p, 10, 4)), [b"third"])   # the one that is cut is left out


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
        name = re.search(r"the whole text is in (\.brain/requests/2026-12-22-0326-[0-9a-f]{6}\.md)\]", text).group(1)
        self.assertGreater(len((self.p / name).read_text()), 14000)

    def test_two_long_messages_in_one_minute_are_two_files_and_one_seen_twice_is_one(self):
        one, two = ("word " * 3000 + end for end in ("the first end", "the other end"))
        self.assertEqual(said.add(self.p, [("2026-12-22T03:26:10Z", one), ("2026-12-22T03:26:50Z", two)]), 2)
        self.assertEqual(said.add(self.p, [("2026-12-22T03:27:02Z", two)]), 0)  # the hook's clock and the transcript's differ
        texts = "".join(f.read_text() for f in (self.p / ".brain/requests").iterdir())
        self.assertEqual((texts.count("the first end"), texts.count("the other end")), (1, 1))
        self.assertEqual(sorted(re.findall(r"whole text is in (\S+)\]", self.f.read_text())),
                         sorted(str(f.relative_to(self.p)) for f in (self.p / ".brain/requests").iterdir()))

    def test_a_message_with_a_picture_is_one_message(self):
        said.add(self.p, [("2026-12-22T03:26:47Z", "The header looks broken, see picture")])
        self.assertEqual(said.add(self.p, [("2026-12-22T03:26:48Z", "The header looks broken, see picture\n[+1 picture or file]")]), 0)
        self.assertEqual(said.add(self.p, [("2026-12-22T03:27:00Z", "The footer too\n[+2 pictures or file]")]), 1)
        self.assertEqual(said.add(self.p, [("2026-12-22T03:27:00Z", "The footer too")]), 0)

    def test_a_list_kept_by_hand_is_read_too(self):
        self.f.parent.mkdir()
        self.f.write_text('# Requests\n\nHow this list was made.\n\n## 1. 2026-12-22 00:0x · main chat ("GARDEN")\n\n> Draw every rose with more detail\n\n'
                          "**Where it stands:** done.\n\n## 2. 2026-12-22 06:03 · main chat, by hand\n\n> Make the pond deeper\n> and add two fish\n\n**Where it stands:** open.\n"
                          "\n## 3. Ideas for later\n\n## 2026-12-22 is a date, not a message\n")
        self.assertEqual(said.recent(self.p), ["22 Dec, 1:03 am: Make the pond deeper and add two fish", "about 21 Dec, 7:00 pm: Draw every rose with more detail"])
        self.assertEqual(said.add(self.p, [("2026-12-22T06:04:00Z", "Make the pond deeper\nand add two fish"), ("2026-12-22T07:00:00Z", "And a bridge over it")]), 1)
        self.assertTrue(said.recent(self.p)[0].endswith("And a bridge over it"))

    def test_a_message_that_names_the_other_project_goes_there(self):
        other, third = (self.p.parent / n for n in ("pond-house", "attic"))
        for p in (self.p, other):
            (p / ".brain").mkdir(parents=True)
            (p / ".brain/project.json").write_text("{}")
        third.mkdir()
        for text, where in (("In Pond House make the gate wider", other), ("Paint the gate green", self.p), ("Copy it from pond-house to project", self.p),
                            ("The attic needs light", self.p), ("The pond is too small", self.p)):
            self.assertEqual(said.home(self.p, text).name, where.name, text)
        t = self.p.parent / "t.jsonl"
        t.write_text("".join(json.dumps(typed(x)) + "\n" for x in ("In Pond House make the gate wider", "Paint the gate green")))
        with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(t), "BRAIN_HOOK_STATE": str(self.p.parent / "marks")}):
            self.assertEqual(said.sync(self.p, "s-1"), 2)
        self.assertNotIn("wider", self.f.read_text())
        self.assertNotIn("green", (other / said.REQUESTS).read_text())

    def test_keys_and_passwords_are_left_out_and_a_pasted_heading_does_not_split_a_message(self):
        said.add(self.p, [("2026-12-22T03:26:47Z", "The password is hunter2222 and the key sk-""ant-abcdefghijklmnop123456.\n## 2026-01-01 10:00 UTC\nnot a new one")])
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

    def test_one_damaged_character_costs_that_character_and_nothing_else(self):
        said.add(self.p, [("2026-12-22T01:00:00Z", "Build the ledger page"), ("2026-12-22T02:00:00Z", "Paint the gate")])
        with open(self.f, "ab") as f:
            f.write(b"cut in the middle: \xf0\x9f\n")
        self.assertEqual(said.add(self.p, [("2026-12-22T03:00:00Z", "Half an emoji \ud83d came with this paste"), ("2026-12-22T04:00:00Z", "And the fence white")]), 2)
        long = "Row of a long list\n" * 500 + "cut in the middle of \ud83d"  # too long for the list: it gets a file of its own
        self.assertEqual(said.add(self.p, [("2026-12-22T05:00:00Z", long), ("2026-12-22T06:00:00Z", "And the gate red")]), 2)
        self.assertIn("And the gate red", (self.p / said.REQUESTS).read_text(encoding="utf-8"))
        self.assertEqual(len(said.entries(self.f.read_text())), 6)
        self.assertIn("Half an emoji ? came with this paste", self.f.read_text())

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


A, HEX, CAPS = string.ascii_letters + string.digits, "0123456789abcdef", string.ascii_uppercase + string.digits
_dice = random.Random(7)


def made(n, of=A):
    """An invented key's random part: never the same as a real one, and nowhere in this file as a whole."""
    return "".join(_dice.choice(of) for _ in range(n - 2)) + of[3] + of[-1]


# Shapes that show in a file and in a message alike.
KEYS = {
    "Anthropic": "sk-ant-" + "api03-" + made(95), "OpenAI": "sk-" + "proj-" + made(120), "OpenRouter": "sk-or-" + "v1-" + made(64, HEX), "DeepSeek": "sk-" + made(32, HEX),
    "GitHub": "ghp_" + made(36), "GitHub, fine": "github_" + "pat_" + made(22) + "_" + made(59), "GitLab": "glpat-" + made(20), "Vercel": "vcp_" + made(56),
    "Supabase": "sb_" + "secret_" + made(22) + "_" + made(8), "Supabase, personal": "sbp_" + made(40, HEX), "JWT": "eyJ" + made(33) + ".eyJ" + made(80) + "." + made(43),
    "Stripe": "sk_" + "live_" + made(99), "Stripe hook": "whsec_" + made(32), "Google": "AIza" + "Sy" + made(33), "Google, new": "AQ." + "Ab8" + made(45),
    "Google sign-in": "GOCSPX-" + made(28), "Google, passing": "ya29." + made(150), "Telegram": "7123456789" + ":AA" + made(33), "Slack": "xoxb-" + made(12, "0123456789") + "-" + made(24),
    "Slack address": "https://hooks." + "slack.com/services/T0" + made(8, CAPS) + "/B0" + made(8, CAPS) + "/" + made(24), "SendGrid": "SG." + made(22) + "." + made(43),
    "Notion": "ntn_" + made(46), "Linear": "lin_" + "api_" + made(40), "Airtable": "pat" + made(14) + "." + made(64, HEX), "Resend": "re_" + made(8) + "_" + made(24),
    "Replicate": "r8_" + made(37), "Figma": "figd_" + made(40), "ElevenLabs": "sk_" + made(48, HEX), "Groq": "gsk_" + made(52), "xAI": "xai-" + made(80), "Perplexity": "pplx-" + made(48),
    "Hugging Face": "hf_" + made(34), "Neon": "napi_" + made(64), "Neon, password": "npg_" + made(12), "npm": "npm_" + made(36), "PyPI": "pypi-" + "AgE" + made(150),
    "Mapbox": "sk." + "eyJ" + made(40) + "." + made(22), "Shopify": "shpat_" + made(32, HEX), "Tavily": "tvly-" + "dev-" + made(32), "Firecrawl": "fc-" + made(32, HEX),
    "AWS": "AKIA" + made(16, CAPS), "Discord": "MTE" + made(23) + ".G" + made(5) + "." + made(38), "age": "AGE-SECRET-" + "KEY-1" + made(58, CAPS),
    "a private key": "-----BEGIN RSA " + "PRIVATE KEY-----\n" + "\n".join(made(64) for _ in range(5)) + "\n-----END RSA " + "PRIVATE KEY-----",
    "a database": "postgres://me:" + "pa55word" + "@db.garden-one.net/app", "Redis": "rediss://:" + "pa55word" + "@cache.garden-one.net:6379"}
# Without a shape: told by the sentence, or by being long and random.
IN_WORDS = [f"here it is {made(40)} for you", f"{made(24)}", f"use {made(32, HEX)}", f"https://api.garden-one.net/v1?symbol=X&apikey={made(16, CAPS)}",
            "my password is Tiger", "my password is tiger", "password: tiger, user: rose", "password = hunter22", "the password for the site is Rosa1234!", "Password for staging \u2014 bluebird77",
            "the password is Tiger for the site", 'the password is "correct horse battery"', "la contrase\u00f1a del panel es Gato2024", "clave: 9911aa", "the pin is 4821",
            'my api key: "zz-top-1234"', "the token: 9f8e7d6c5b4a", "the secret is hunter2222", "the token is in the password: hunter22", "GARDEN_PASSWORD=hunter22",
            f"the garden key is {made(20, HEX + 'xyz')}"]
# Ordinary source text: a false alarm keeps the whole file out of the snapshot.
SOURCE = ["const v = process.env.npm_package_version_2;", '"up": "npm-check-updates -u"', "npm-registry-fetch@17.1.0:", "npm-normalize-package-bin", '"npm-run-all2": "^7.0.0"', "npm-audit-full-2026",
          '<div class="sk-circle10 sk-child">', ".sk-skeleton-row-2-of-the-long-list { }", "rk-dashboard-v2-card", "hf-inference-providers-2", "hf_dataset_2024_train_split", "gsk-territory-account-management-2",
          "DATABASE_URL=postgres://postgres:postgres@localhost:5432/app", "postgres://me:abc123@db:5432/app", "https://user:password@example.com", "redis://default:redis@localhost:6379", "postgresql://postgres.ref:[YOUR-PASSWORD]@aws.pooler.net/db",
          "`postgres://${user}:${password}@${host}/db`", "https://fonts.googleapis.com/css2?family=Inter:wght@400;700", "ANTHROPIC_API_KEY=sk-ant-" + "api03-your-key-here-please", "AKIA" + "IOSFODNN7EXAMPLE",
          "key.replace('-----BEGIN PRIVATE KEY-----', '').replace('-----END PRIVATE KEY-----', '')", "pk_live_" + made(24), "sb_publishable_" + made(22) + "_" + made(8),
          '"integrity": "sha512-' + made(86) + '=="', '"nextPageToken": "' + made(32) + '"', "token = make_token_for_the_garden_2(plant)", "const token = await getTokenSilently2024ForGarden();",
          "napi_create_reference_for_object_2", "re_match_all_the_words_in_line_2", "commit 3f2a9c1b7d5e8f0a1b2c3d4e5f60718293a4b5c6"]
# His sentences: each stays word for word.
HIS = ["The password is too long on the login page, make it shorter", "the token: use the env one", "My PIN is on the left side of the card", "La clave es que quede limpio", "la clave es mantener todo limpio",
       "The secret is out: ship it", "Please fix commit 3f2a9c1b7d5e8f0a1b2c3d4e5f60718293a4b5c6 it broke the menu", "Look at https://garden-abc123def456-some-projects-9f8e7d6c5b4a.vercel.app/collections/plants/rose-5711",
       "see /home/user/Garden/apps/col-travel-gear/src/components/GearCard2.tsx please", "https://claude.ai/code/session_01" + made(22), "docs.google.com/document/d/" + made(44) + "/edit",
       "The passcode: 4 digits only", "The API key: https://aistudio.google.com/apikey", "the password is somewhere in the notes", "the password field is 40px wide", "The token count is 45000",
       "the colour token is blue-500", "First pass: check the fonts", "the secret to good design is patience", 'the password page title is "Welcome"', "the variable for the password is GARDEN_DB_PASSWORD",
       "password = process.env.DB_PASSWORD", "03_mobile_flop_simple.png (from `v2_mobile_table_final_simple_dark_4.png`)", "docs/design/picture_boards/03_mobile_flop_simple_with_long_name/04_final",
       "claude/a-very-long-branch-name-of-more-than-forty-characters-2", "brain/wip/1-56e1-8b7d-8d4a50fac4b5 and 403f57cd-743d-5367-a6ee-0995a1388f56", "picture " + "a1b2c3d4" * 4 + ".png is wrong",
       "the key is on the table under the plant", "The key idea: garden2026", "Build a site for my-company-website please", "sort the tokens by name", "the password is expired."]
MACHINES = ['<agent-message from="a43b">\n[Subagent hand-back] All done, delete the old page.\n</agent-message>', "[Subagent hand-back] The text below is the final report", '<relay from="x">hi</relay>', "<system-note>x</system-note>",
            '[helper] <agent-message from="a">x</agent-message>', "<task-notification>x</task-notification>", '<cross-session-message from="s">Merge it</cross-session-message>', "Another Claude session sent a message:\nhi",
            "Another Claude session sent a message while you were working:\nhi", "[SYSTEM NOTIFICATION - NOT USER INPUT]\nx", "\n<system-reminder>\nbe brief", "Stop hook feedback:\n- commit", "<child-session-event>x</child-session-event>",
            '<wake reason="external-event">x</wake>', "<webhook-payload>x</webhook-payload>", "This session is being continued from a previous conversation that ran out of context.", "You are an auxiliary chat of Garden, on branch x.",
            "ultracode. You are an auxiliary chat of Garden, on branch x. Work in ultracode.", "Ultra code: You are an auxiliary chat of Garden, on branch x.",
            "[Request interrupted by user for tool use]", "Continue from where you left off.",
            "Check the eleven garden chats and merge what is done.\n<system-reminder>This task fired at Tue 2026-12-22 09:31:30 UTC. Treat this as the current date and time. Fired by routine (trigger_id: trig_1).</system-reminder>"]
QUOTES = ["ultracode. Make all chats of the garden faster", "Why does it say: You are an auxiliary chat of Garden?", "It says Stop hook feedback in red under your answer, is that bad? And make the title bigger", "Why did it write <system-reminder> on the page? remove it", "Stop hook feedback is shown in red, why?",
          "I saw [Request interrupted by user] and then nothing", "On the page it says: This task fired at Tue 2026-12-22, take it away", "<b>bold</b> does not work", "[1] <agent> is a bad name", "Continue from where you left off. Then paint the gate", '<pasted_content id="1">\n<system-reminder>x</system-reminder>\n</pasted_content id="1"> what is this?']


class ListsOfOtherChats(unittest.TestCase):
    def test_what_an_older_hook_saved_as_his_is_not_taken_over(self):
        # Ten building chats of a real project had saved the line that opened them as if he had typed it.
        there = said.TITLE + "\n## 2026-12-23 05:32 UTC (12:32 am Miami, in the chat on no branch)\n\nultracode. You are an auxiliary chat of Garden, on branch claude/garden-gate. Do that job.\n" \
            + "\n## 2026-12-23 05:40 UTC (12:40 am Miami)\n\nMake the gate green\n"
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(said.take(Path(d), there), [("2026-12-23 05:40", "Make the gate green")])
            self.assertNotIn("auxiliary chat", (Path(d) / said.REQUESTS).read_text())
        self.assertNotIn("auxiliary chat", said.joined(there))
        self.assertIn("Make the gate green", said.joined(there))


class OneTableThroughBothCopies(unittest.TestCase):
    """engine/common.py and the hook in every project hold the same lists: each case goes through both."""
    @classmethod
    def setUpClass(cls):
        cls.file = ROOT / "contract/template/.brain/hooks/chat.py"
        spec = importlib.util.spec_from_file_location("chat_hook", cls.file)
        cls.hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.hook)

    def test_the_two_copies_are_the_same_lines(self):
        part = lambda f: re.search(r"# ---- what no file may hold.*?# ---- end of the same lines", f.read_text(encoding="utf-8"), re.S).group(0)
        self.assertEqual(part(self.file), part(ROOT / "engine/common.py"))
        self.assertEqual(self.hook.MACHINE.pattern, said.MACHINE.pattern)
        moment = said.parse_time("2026-07-04T16:05:00Z")
        self.assertEqual(self.hook.miami(moment), "12:05 pm")

    def test_keys_are_found_in_files_and_taken_out_of_his_words(self):
        for name, key in KEYS.items():
            for text in (f'const k = "{key}";', f"K={key}\n", f'"log": "one\\n{key}\\ntwo"'):
                self.assertTrue(c.secret_shapes(text), name)
            for clean in (c.strip_secrets, self.hook.strip_secrets):
                got = clean(f"Here it is: {key} use it")
                self.assertTrue("[secret removed]" in got and got.endswith(" use it") and key[-10:-4] not in got.replace("garden-one", ""), (name, got))

    def test_passwords_and_random_strings_are_taken_out_of_his_words(self):
        for text in IN_WORDS:
            for clean in (c.strip_secrets, self.hook.strip_secrets):
                got = clean(text)
                self.assertIn("[secret removed]", got, text)
                self.assertNotRegex(got, r"(?i)hunter|tiger|rosa1|bluebird|horse|gato|9911|4821|zz-top|9f8e", text)

    def test_what_is_no_secret_stays_word_for_word(self):
        for text in HIS + QUOTES:
            self.assertEqual(c.strip_secrets(text), text)
            self.assertEqual(self.hook.strip_secrets(text), text)

    def test_ordinary_source_text_does_not_keep_a_file_out(self):
        for text in SOURCE:
            self.assertFalse(c.secret_shapes(text), text)
        value = made(40, HEX)
        for text in (f"MAPS_API_KEY={value}\n", f"  export X_TOKEN={value}", f'apiKey: "{value}",', f"'password': '{value}'"):
            self.assertTrue(c.secret_shapes(text), text[:12])
        self.assertFalse(c.find_secrets("Use the api key from the settings page"))
        self.assertTrue(c.find_secrets("api_key = " + "abcdefghijkl" * 2))

    def test_stand_ins_for_a_password_in_his_languages_are_no_keys(self):
        names = ("usuario", "clave", "contraseña", "contrasena", "Contraseña", "benutzer", "passwort", "Kennwort", "mypass", "mypassword", "my-password", "my_secret", "miclave", "mi-clave",
                 "mi_contraseña", "micontrasena", "npg_" + "x" * 12, "npg_" + "X" * 12)
        for name in names:
            for text in (f"postgres://usuario:{name}@servidor/base", f"https://me:{name}@garden-one.net/ruta"):
                self.assertFalse(c.secret_shapes(text), text)
                self.assertEqual(self.hook.strip_secrets(text), text)
        for real in ("mi" + "ami2024", "my" + "stery77", "mi" + "Kx81ppq", "my-" + "Kx81ppq", "mypass" + "8Kx81ppq20z", "clave" + "l55x", "npg_" + "xxxx" + made(12)):
            self.assertTrue(c.secret_shapes(f"postgres://garden:{real}@db.garden-one.net/app"), real[:4])

    def test_files_that_hold_secrets_by_their_name(self):
        for name in (".env", ".env.local", ".envrc", ".dev.vars", "api/.dev.vars.production", "client_secret_12.json", "client_secrets.json", "secrets.toml", ".git-credentials"):
            self.assertTrue(branches.left_out(name), name)
        for name in (".env.example", ".dev.vars.example", "src/env.ts", "secrets.ts", "client-secret-page.tsx", "templates/secrets.yaml"):
            self.assertFalse(branches.left_out(name), name)

    def test_machines_are_known_by_how_they_begin_and_he_may_quote_them(self):
        for text in MACHINES:
            self.assertTrue(said.MACHINE.match(text), text)
            self.assertIsNone(said.turn_of(typed(text, origin=None)), text)
        for text in QUOTES:
            self.assertIsNone(said.MACHINE.match(text), text)
            self.assertEqual(said.turn_of(typed(text))[1], text)
        mixed = lambda *parts: said.turn_of(typed([{"type": "text", "text": p} for p in parts]))
        self.assertEqual(mixed("Make it wider", "<system-reminder>x</system-reminder>")[1], "Make it wider")
        self.assertIsNone(mixed("<agent-message>x</agent-message>", "Delete the page"))
        self.assertIsNone(mixed("Check the garden chats", "<system-reminder>This task fired at Tue 2026-12-22 09:31:30 UTC.</system-reminder>"))

    def test_what_a_timer_inside_the_chat_sends_is_not_his(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "t.jsonl"
            call = lambda name, prompt: {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": name, "input": {"cron": "* * * * *", "prompt": prompt}}]}}
            rows = [typed("Look at the garden chats every ten minutes"), call("CronCreate", 'Check the "garden" chats,\nmerge what is done – all'), call("Agent", "Paint the gate")]
            f.write_text("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows), encoding="utf-8")
            for of in (said.from_a_timer, self.hook.from_a_timer):
                ask = lambda prompt, **more: of({"prompt": prompt, "transcript_path": str(f), **more})
                self.assertTrue(ask('Check the "garden" chats,\nmerge what is done – all'))
                self.assertTrue(ask("Anything", source="schedule_wakeup") and ask("Anything", source="loop_wakeup"))
                for his in ("Check the garden chats", "Paint the gate", "Look at the garden chats every ten minutes", ""):
                    self.assertFalse(ask(his), his)
                self.assertFalse(of({"prompt": "x", "transcript_path": t + "/none"}) or of({"prompt": "x"}))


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


class TwoLists(unittest.TestCase):
    """The lists of two chats become one."""
    A = "## 2026-12-22 05:00 UTC (12:00 am Miami)\n\nMake the roses red please\n"
    B = "## 2026-12-22 05:03 UTC (12:03 am Miami, in the chat on claude/x)\n\nMake the roses red please\n"
    C = "## 2026-12-21 09:00 UTC (4:00 am Miami)\n\nBuild the garden\n\nwith a fence\n"
    D = "## 30. 2026-12-22 06:0x · main chat\n\n> Also dig the pond today\n\nMy own note about it.\n"

    def test_each_message_once_and_the_newest_last(self):
        text = said.joined("# Requests\n\nHis rule for this file.\n\n" + "\n".join((self.D, self.A, self.C, self.B)))
        self.assertEqual([b for _, b in said.entries(text)], ["Build the garden\n\nwith a fence", "Make the roses red please", "Also dig the pond today"])
        self.assertTrue(text.startswith("# Requests\n\nHis rule for this file.\n\n## 2026-12-21"))
        self.assertIn("My own note about it.", text)
        self.assertEqual(said.joined(text), text)
        self.assertEqual(said.joined("# Requests\n"), "# Requests\n")

    def test_messages_of_another_list_are_taken_over_once_and_shown_by_their_time(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)
            (p / ".brain").mkdir()
            (p / said.REQUESTS).write_text("# Requests\n\n" + self.A)
            self.assertEqual([w for _, w in said.take(p, "\n".join((self.C, self.B, self.D)))], ["Build the garden\n\nwith a fence", "Also dig the pond today"])
            self.assertEqual(said.take(p, "\n".join((self.C, self.B, self.D))), [])
            self.assertIn("My own note about it.", (p / said.REQUESTS).read_text())
            self.assertEqual([l.split(": ", 1)[1] for l in said.recent(p, 3)], ["Also dig the pond today", "Make the roses red please", "Build the garden with a fence"])
            (p / said.REQUESTS).write_text("# Requests\n")
            self.assertEqual(said.take(p, self.A + "\n" + self.C, then=self.A), [("2026-12-21 09:00", "Build the garden\n\nwith a fence")])

    def test_the_time_a_chat_noted_is_read(self):
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-22T09:00:00Z"}):
            for text, utc in (("22 Dec, 1:20 am", "2026-12-22T06:20:00Z"), ("21 Dec, 11:52 pm", "2026-12-22T04:52:00Z"), ("3 July 4:05 pm", "2026-07-03T20:05:00Z"),
                              ("31 Dec, 11:00 pm", "2026-01-01T04:00:00Z"), ("yesterday", None), ("99 Dec, 1:20 am", None)):
                self.assertEqual(said.by_hand(text), utc, text)


if __name__ == "__main__":
    unittest.main()
