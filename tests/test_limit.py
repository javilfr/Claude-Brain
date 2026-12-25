"""Price limits (25 Dec 2026): what a piece of work may cost is named before it
starts, counted from the chat's own record and told at 70, 90 and 100%; more
only with words he typed."""
import contextlib
import io
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

from engine import contract, ledger, said
from engine import limit as command

ROOT = Path(__file__).resolve().parents[1]
L = command.hook
TABLE = json.loads((ROOT / "memory/models.json").read_text(encoding="utf-8"))
MODEL = TABLE["default"]["opus"]
HELPER = "a1b2"


class Chat(unittest.TestCase):
    """A chat's record, written row by row, and one clock for it and for the counter."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base, self.clock = Path(self._tmp.name), itertools.count()
        self.record = self.base / "s1.jsonl"
        self.record.touch()
        for p in (mock.patch.object(L, "now", self.time), mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(self.record), "CLAUDE_PROJECT_DIR": str(self.base)})):
            p.start()
            self.addCleanup(p.stop)

    def time(self):
        n = next(self.clock)
        return f"2026-12-25T07:{n // 60:02d}:{n % 60:02d}.000Z"

    def row(self, row, file=None):
        file = file or self.record
        file.parent.mkdir(parents=True, exist_ok=True)
        with open(file, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def he(self, text, **more):
        self.row({"type": "user", "timestamp": self.time(), "message": {"role": "user", "content": text}, **more})

    def spend(self, cost, helper="", id=None):
        when = self.time()
        out = round(cost * 1e6 / TABLE["models"][MODEL]["out"])
        self.row({"type": "assistant", "timestamp": when, "message": {"id": id or when, "model": MODEL, "usage": {"output_tokens": out}}},
                 self.base / "s1" / "subagents" / f"agent-{helper}.jsonl" if helper else None)

    def limit(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = L.main(list(argv))
        return code, out.getvalue()

    def yes(self, *argv):
        code, text = self.limit(*argv)
        self.assertEqual(code, 0, text)
        return text

    def no(self, *argv):
        code, text = self.limit(*argv)
        self.assertEqual(code, 2, text)
        self.assertIn("Not changed: ", text)
        return text

    def after_a_step(self, helper=""):
        """What the hook puts before the model after one of its tools."""
        out, given = io.StringIO(), {"transcript_path": str(self.record), "hook_event_name": "PostToolUse", **({"agent_id": helper} if helper else {})}
        with mock.patch("sys.stdin", io.StringIO(json.dumps(given))), contextlib.redirect_stdout(out):
            self.assertEqual(L.main(["hook"]), 0)
        return json.loads(out.getvalue())["hookSpecificOutput"]["additionalContext"] if out.getvalue() else ""

    def before(self, kind="reader"):
        """What named_helpers.py answers before a helper starts."""
        given = {"session_id": "s1", "transcript_path": str(self.record), "cwd": str(self.base), "tool_name": "Agent", "tool_input": {"subagent_type": kind, "prompt": "x"}}
        p = subprocess.run([sys.executable, str(ROOT / ".claude/hooks/named_helpers.py")], input=json.dumps(given), capture_output=True, text=True, timeout=30, env=dict(os.environ, TMPDIR=str(self.base)))
        self.assertEqual(p.returncode, 2 if p.stderr else 0)
        return p.stderr


class Counting(Chat):
    def test_an_answer_costs_what_the_ledger_says(self):
        names = [*TABLE["models"], MODEL + "-20261101", "us.anthropic." + MODEL + "-v1:0", "claude-opus-9-9", "claude-nova-1", ""]
        uses = [{"input_tokens": 3, "output_tokens": 900}, {"input_tokens": 10, "cache_read_input_tokens": 90000, "cache_creation_input_tokens": 4000, "output_tokens": 77},
                {"cache_creation_input_tokens": 5000, "cache_creation": {"ephemeral_1h_input_tokens": 3000, "ephemeral_5m_input_tokens": 2000}, "output_tokens": 1},
                {"input_tokens": 250000, "cache_read_input_tokens": 300000, "output_tokens": 5}, {}]
        for name, use in itertools.product(names, uses):
            self.assertAlmostEqual(L.dollars(name, use, TABLE), ledger.price(name, ledger._usage(use), TABLE), 9, (name, use))

    def test_each_answer_counts_once_from_the_beginning_of_the_work(self):
        self.spend(5)  # before his request: another piece of work
        self.he("Make a timer")
        self.spend(0.1, id="m1")
        self.yes("small")
        self.spend(0.25, id="m1")  # the same answer, written on
        self.spend(0.25, id="m1")
        self.spend(0.2, HELPER)
        self.spend(0.25, HELPER, id="m1")  # a helper that began as a copy of this chat
        self.assertIn("$0.45 are spent ($0.25 in this chat, $0.20 by helpers), $1.55 left", self.yes())
        with open(self.record, "a") as f:
            f.write('{"type": "assistant", "timestamp": "2026-12-25T07:30:00.000Z", "message": {"id": "half", "usage"')
        self.assertIn("$0.45 are spent", self.yes())  # half a line waits
        with open(self.record, "a") as f:
            f.write(': {"output_tokens": 0}, "model": "' + MODEL + '"}}\n')
        self.spend(0.05)
        self.assertIn("$0.50 are spent", self.yes())

    def test_the_old_helpers_of_a_long_chat_are_not_read_for_new_work(self):
        """Five gigabytes of them took three minutes, and the hook has ten seconds."""
        old = self.base / "s1" / "subagents" / f"agent-{HELPER}.jsonl"
        self.spend(5, HELPER)
        os.utime(old, (0, 0))
        self.he("Make a timer")
        with mock.patch.object(L, "open", create=True, wraps=open) as opened:
            self.assertIn("$0 are spent", self.yes("small"))
        self.assertNotIn(old, [call.args[0] for call in opened.call_args_list])
        self.spend(0.2, HELPER)  # one of them is asked again
        self.assertIn("$0.20 are spent ($0 in this chat, $0.20 by helpers)", self.yes())

    def test_a_compaction_changes_nothing(self):
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.0)
        self.row({"type": "user", "timestamp": self.time(), "isCompactSummary": True, "message": {"role": "user", "content": "Take $90 for it, he said"}})
        self.spend(0.5)
        self.assertIn("$1.50 of the $2", self.after_a_step())
        self.no("more", "90", "--quote", "Take $90 for it")


class HisWords(Chat):
    def test_they_are_told_from_a_machines_as_everywhere_in_the_brain(self):
        text = [{"type": "text", "text": "two words"}]
        said_ = lambda content, **m: {"type": "user", "timestamp": "T", "message": {"role": "user", "content": content}, **m}
        queued = lambda **a: {"type": "attachment", "timestamp": "T", "attachment": {"type": "queued_command", "prompt": "go on", **a}}
        rows = [said_("Make it blue"), said_(text), said_(text + [{"type": "text", "text": "<system-reminder>x</system-reminder>"}]), said_([{"type": "tool_result", "tool_use_id": "t", "content": "Take $90"}]),
                said_("<system-reminder>x</system-reminder>"), said_("<task-notification>x</task-notification>"), said_("<command-name>/compact</command-name>"), said_("x", isMeta=True), said_("x", isSidechain=True),
                said_("x", isCompactSummary=True), said_("x", origin={"kind": "human"}), said_("x", origin={"kind": "peer"}), said_("x", origin={"kind": "task-notification"}), said_(""), said_(None),
                queued(), queued(commandMode="prompt", timestamp="U"), queued(commandMode="task-notification"), queued(isMeta=True), queued(origin={"kind": "channel"}), {"type": "attachment", "attachment": {"type": "file"}},
                {"type": "assistant", "message": {"role": "assistant", "content": text}}, {"type": "system"}]
        for row in rows:
            self.assertEqual(L.typed(row, L.machine()), said.turn_of(row), row)

    def test_a_number_above_his_takes_them(self):
        self.he("Make a game about owls. Take $10 for it")
        refused = self.no("small", "10")
        self.assertRegex(refused, r"\$10 is more than his \$2 .*\nAt most \$2 for something small; \$0 are spent")  # never without a limit: his own number stands
        self.assertEqual(L.load(self.record)["pieces"][0]["limit"], 2)
        self.no("small", "10", "--quote", "he agreed to ten dollars")
        self.no("small", "10", "--quote", "$10")  # too little to be told from chance
        self.assertIn("At most $10 for something small", self.yes("small", "10", "--quote", "take $10 for it"))
        self.assertEqual(L.load(self.record)["pieces"][0]["limit"], 10)
        self.no("small", "20", "--quote", "take $10 for it")  # they raise it once

    def test_a_sum_alone_is_a_limit_too(self):
        """25 December: he said "at most 50 cents", the chat wrote `limit 0.5`, was refused for the missing kind, overlooked it and worked without a limit."""
        self.he("Now two of them at once. At most 50 cents for this")
        p = subprocess.run([sys.executable, str(ROOT / "bin/brain"), "limit", "0.5", "--quote", "At most 50 cents for this"], capture_output=True, text=True, timeout=30)
        self.assertEqual((p.returncode, p.stdout.splitlines()[0][:49]), (0, "At most $0.50 for this work; $0 are spent ($0 in "), p.stdout + p.stderr)
        self.spend(0.36)
        self.assertIn("$0.36 of the $0.50", self.after_a_step())
        self.assertIn("$2 is more than the $0.50 he was told", self.no("small"))  # nor does a kind undo his sum
        self.yes("done")
        self.he("And a page with all their names. Five dollars at most")
        self.assertRegex(self.no("5"), r"\$5 is more than his \$2 for this work: .* Or name what it is: small \$2, photos \$6, part \$7, drawn \$12\.\nAt most \$2 for this work")
        self.assertIn("At most $5 for this work", self.yes("--quote", "five dollars at most", "$5"))
        self.yes("done")
        self.he("Its colours, please")
        self.yes("small")
        self.assertIn("At most $1.50 for something small", self.yes("1,50"))

    def test_a_lower_one_is_free(self):
        self.he("Make a timer, at most 50 cents")
        self.assertIn("At most $0.50 for something small", self.yes("small", "0.5"))
        for wrong in ("0", "inf", "nan"):
            self.assertIn("a limit is a number above 0", self.no("small", wrong))
        self.assertIn("`steak` is no number of dollars and none of small, photos, part, drawn, more, done", self.no("steak"))

    def test_more_takes_words_from_after_the_beginning(self):
        self.he("Take three dollars more")  # an old message, about something else
        self.yes("small")
        self.spend(2.1)
        self.assertIn("His limit of $2 for this work is reached", self.after_a_step())
        self.no("more", "3", "--quote", "Take three dollars more")
        self.he("Good. Put three dollars more into it")
        self.no("more", "--quote", "three dollars more into it")
        self.assertIn("At most $5 for something small; $2.10 are spent", self.yes("more", "3", "--quote", "three dollars more into it"))
        self.assertEqual(self.after_a_step(), "")
        self.spend(1.5)
        self.assertIn("$3.60 of the $5", self.after_a_step())  # what was said about the old number is said again about the new one
        self.no("more", "3", "--quote", "three dollars more into it")

    def test_where_nobody_typed_the_brief_speaks(self):
        self.no("part", "9", "--quote", "at most nine dollars")
        (self.base / ".brain/chats").mkdir(parents=True)
        (self.base / ".brain/chats/README.md").write_text("Or at most eleven dollars.")
        (self.base / ".brain/chats/menu.md").write_text("The menu. At most nine dollars.")
        self.no("part", "11", "--quote", "at most eleven dollars")
        self.yes("part", "9", "--quote", "at most nine dollars")


class Telling(Chat):
    def test_the_sum_is_to_be_told_once(self):
        self.he("Make a timer")
        text = self.yes("small", "--name", "timer")
        self.assertIn("At most $2 for something small (timer); $0 are spent", text)
        self.assertIn("Tell him in your first two sentences", text)
        self.assertNotIn("Tell him in", self.yes("small"))
        self.assertNotIn("Tell him in", self.yes())
        self.assertIn("Tell him in", self.yes("small", "1"))

    def test_at_70_90_and_100_and_then_every_tenth(self):
        self.he("Make a timer")
        self.yes("small")
        heard = []
        for cents in (100, 39, 1, 10, 29, 1, 15, 5, 10, 20):  # 1.00 1.39 1.40 1.50 1.79 1.80 1.95 2.00 2.10 2.30
            self.spend(cents / 100)
            heard.append((self.after_a_step() or "-").split(". ")[0][:44])
            self.assertEqual(self.after_a_step(), "")
        self.assertEqual(heard, ["-", "-", "$1.40 of the $2 for this work are spent", "-", "-", "$1.80 of the $2 for this work are spent", "-",
                                 "His limit of $2 for this work is reached: $2", "-", "His limit of $2 for this work is reached: $2"])

    def test_a_helper_hears_no_sum_and_only_at_the_end(self):
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.5, HELPER)
        self.assertEqual(self.after_a_step(HELPER), "")
        self.assertIn("$1.50 of the $2", self.after_a_step())
        self.spend(0.4, HELPER)
        near = self.after_a_step(HELPER)
        self.assertIn("nearly spent", near)
        self.assertEqual(self.after_a_step(HELPER), "")
        self.spend(0.6, HELPER)
        self.assertIn("is spent", self.after_a_step(HELPER))
        self.assertNotRegex(near + self.after_a_step(HELPER), r"\$|\d")
        self.assertIn("reached", self.after_a_step())  # the chat still hears it for itself

    def test_no_message_asks_for_anything_plainer(self):
        for at in (70, 90, 100):
            text = L.words_for({"limit": 7.0}, at, 7.0 * at / 100)
            self.assertNotRegex(text, r"(?i)simpler|shorter|cheaper|less detail|quick")
        self.assertIn("stays out whole", L.words_for({"limit": 7.0}, 70, 5))

    def test_steps_at_the_same_time_tell_it_once(self):
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.5)
        given = json.dumps({"transcript_path": str(self.record), "hook_event_name": "PostToolUse"})
        one = lambda _: subprocess.run([sys.executable, L.__file__, "hook"], input=given, capture_output=True, text=True, timeout=30).stdout
        with ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(bool(x) for x in pool.map(one, range(8))), 1)

    def test_the_brains_other_commands_say_it_where_no_hook_ran(self):
        self.assertEqual(command.pending(), "")
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.9)
        self.assertIn("$1.90 of the $2", command.pending())
        self.assertIn("$1.90 of the $2", command.pending())  # perhaps a helper read the first one
        self.assertIn("$1.90 of the $2", self.after_a_step())
        self.spend(0.5)
        self.assertEqual(command.pending(), "")  # the hook is there and says it by itself
        with mock.patch.object(L.time, "time", lambda now=L.time.time() + 150: now):  # and here it has not run since the chat was started again
            self.assertIn("$2.40 are spent", command.pending())

    def test_nothing_stands_in_the_way_without_a_limit_or_with_a_broken_note(self):
        self.he("What is a tide?")
        self.assertEqual((self.after_a_step(), self.before()), ("", ""))
        self.assertIn("no limit is noted", self.no())
        self.assertFalse((self.base / "s1/limit.json").exists())
        for broken in ("", "{", "[]", '{"pieces": 3}', '{"pieces": [{}]}'):
            (self.base / "s1/limit.json").write_text(broken)
            self.assertEqual((self.after_a_step(), self.before()), ("", ""), broken)
            self.assertIn("At most $2", self.yes("small"), broken)
        with mock.patch.dict(os.environ, {"BRAIN_TRANSCRIPT": str(self.base / "gone.jsonl")}):
            self.assertIn("At most $6 for an app with photographs. The record of this chat was not found", self.yes("photos"))
            self.no("done")


class Pieces(Chat):
    def test_done_tells_the_sum_and_the_next_request_begins_at_nothing(self):
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.2)
        self.assertIn("This cost $1.20 of the $2 for something small: $1.20 in this chat, $0 by helpers", self.yes("done"))
        self.spend(9)
        self.assertEqual(self.after_a_step(), "")
        self.assertIn("This cost $1.20", self.yes("done"))
        self.he("Now a converter")
        self.assertIn("$0 are spent", self.yes("small"))
        self.assertEqual(len(L.load(self.record)["pieces"]), 2)

    def test_the_same_request_goes_on_and_is_not_paid_twice(self):
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.2)
        self.yes("done")
        self.assertIn("$1.20 are spent", self.yes("small"))  # no new money by closing and beginning again
        self.he("The hand is too thin")
        self.assertIn("He has written since this count began", self.yes("small"))
        self.assertEqual(len(L.load(self.record)["pieces"]), 1)

    def test_a_forgotten_end_does_not_hold_the_next_work(self):
        self.he("Make a timer")
        self.yes("small")
        self.spend(1.6)  # and it never said `done`
        self.assertNotIn("He has written", self.no("drawn"))
        self.he("Now draw me a guide to the harbour")
        self.assertRegex(self.no("drawn"), r"without them the number stays\. He has written since this count began: .* `[^`]+ done` ends this count and the new work gets its own\.\n$")
        self.yes("done")
        self.assertIn("At most $12 for a drawn app; $0 are spent", self.yes("drawn"))

    def test_the_parts_of_a_project_have_a_limit_each(self):
        self.he("Build the garden app")
        for part in ("beds", "calendar"):
            self.assertIn(f"At most $7 for one part of a project ({part}); $0 are spent", self.yes("part", "--name", part))
            self.spend(4)
            self.yes("done")
        self.assertIn("$4 are spent", self.yes("part", "--name", "calendar"))
        self.yes("done")
        self.he("And the shed, at most nine dollars")
        self.yes("part", "--name", "shed")
        self.yes("done")
        self.assertIn("At most $7 for one part of a project (well)", self.no("part", "9", "--name", "well", "--quote", "nine at the most"))
        self.yes("part", "9", "--name", "well", "--quote", "at most nine dollars")  # the same message, quoted rightly the second time

    def test_the_wrong_kind_is_changed_freely_only_at_the_beginning(self):
        self.he("Make a guide to the harbour")
        self.yes("small")
        self.spend(0.4)
        self.assertIn("At most $12 for a drawn app", self.yes("drawn"))
        self.spend(4)
        self.assertIn("At most $6 for an app with photographs", self.yes("photos"))
        self.assertIn("$12 is more than the $6 he was told", self.no("drawn"))
        self.he("It should be drawn, all of it")
        self.yes("drawn", "--quote", "it should be drawn")
        self.yes("done")
        self.he("Now its table of the tides")
        self.yes("small", "0.5")
        self.no("drawn")  # a sum that was chosen is no wrong kind


class Helpers(Chat):
    def test_an_artist_needs_a_price_and_is_held_once(self):
        self.he("Draw me a harbour")
        self.assertEqual(self.before("reviewer"), "")
        self.assertIn("has no price yet", self.before("illustrator"))
        self.assertEqual(self.before("illustrator"), "")

    def test_none_starts_without_money_for_it(self):
        self.he("Draw me a harbour")
        self.yes("part")
        self.assertEqual(self.before("illustrator"), "")
        self.spend(4.5)
        self.assertIn("$2.50 of the $7 for this work are left and an illustrator costs", self.before("illustrator"))
        self.assertEqual(self.before("eye"), "")
        self.spend(2.5, HELPER)
        self.assertIn("His limit of $7 for this work is reached", self.before("eye"))
        self.yes("done")
        self.assertEqual(self.before("eye"), "")


class Everywhere(Chat):
    def test_his_four_numbers_stand_the_same_in_every_place(self):
        his = {"small": 2, "photos": 6, "part": 7, "drawn": 12}
        self.assertEqual({k: v[0] for k, v in L.KINDS.items()}, his)
        for page in (".claude/rules/owner.md", ".claude/skills/brain-create/SKILL.md", "docs/DECISIONS.md", "OWNER_GUIDE.md"):
            lines = [x for x in (ROOT / page).read_text(encoding="utf-8").splitlines() if re.search(r"\$2\b", x) and re.search(r"\$12\b", x)]
            self.assertTrue(any(all(re.search(rf"\${n}\b", x) for n in his.values()) for x in lines), page)

    def test_both_skills_carry_the_counter_and_it_runs_from_there(self):
        self.he("Make a timer")
        self.yes("small")
        for i, skill in enumerate(("brain-create", "brain-project")):
            head = (ROOT / f".claude/skills/{skill}/SKILL.md").read_text(encoding="utf-8").split("\n---\n")[0]
            line = re.search(r"PostToolUse:\n    - hooks:\n        - type: command\n          command: '(.+)'\n", head)
            self.assertTrue(line, skill)
            self.spend((1.5, 0.4)[i])
            for start in (ROOT, ROOT.parent):  # the brain is the folder of the chat, or lies in it
                p = subprocess.run(["bash", "-c", line[1].replace('"$CLAUDE_PROJECT_DIR"/*', f'"{ROOT}"') if start == ROOT.parent else line[1]], capture_output=True, text=True, timeout=30,
                                   input=json.dumps({"transcript_path": str(self.record)}), env=dict(os.environ, CLAUDE_PROJECT_DIR=str(start)))
                self.assertEqual((p.returncode, p.stderr, bool(p.stdout)), (0, "", start == ROOT), skill)

    def test_a_project_without_the_brain_has_its_own_with_the_prices_in_it(self):
        hooks = self.base / ".brain/hooks"
        hooks.mkdir(parents=True)
        (hooks / "limit.py").write_text(contract.kit_text(contract.LIMIT, contract.HELPERS[contract.LIMIT]), encoding="utf-8")
        (hooks / "chat.py").write_text((ROOT / "contract/template/.brain/hooks/chat.py").read_text(encoding="utf-8"), encoding="utf-8")
        run = lambda *a, **k: subprocess.run([sys.executable, str(hooks / "limit.py"), *a], capture_output=True, text=True, timeout=30, cwd=self.base, **k)
        self.he("Make the menu. At most four dollars for all of it")
        p = run("part", "4", "--name", "menu")
        self.assertIn("At most $4 for one part of a project (menu)", p.stdout + p.stderr)
        self.spend(4.2)
        p = run("hook", input=json.dumps({"transcript_path": str(self.record), "hook_event_name": "PostToolUse"}))
        self.assertIn("`python3 .brain/hooks/limit.py more <dollars>", json.loads(p.stdout)["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
