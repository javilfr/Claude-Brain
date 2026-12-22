"""Pins for the requirements ledger: ids, statuses, exit codes, evidence limits
and the strict reader, driven through `brain req` and the public functions."""
import argparse
import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from engine import common as c, req
from tests.test_core import Base, ROOT


def brain(*argv):
    import importlib.machinery
    import importlib.util
    loader = importlib.machinery.SourceFileLoader("brain_cli_pins", str(ROOT / "bin" / "brain"))
    spec = importlib.util.spec_from_loader("brain_cli_pins", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(list(argv))
    return code, buf.getvalue()


class ReqPins(Base):
    def setUp(self):
        super().setUp()
        self.p = self.project()
        os.environ["BRAIN_PROJECT"] = str(self.p)

    def rows(self):
        return {r["id"]: r for r in c.read_jsonl(self.p / ".brain" / "requirements.jsonl")}

    def test_ids_count_up_from_the_highest_and_duplicates_are_refused(self):
        self.assertEqual(brain("req", "add", "--quote", "first   words", "--passes-when", "a")[1], "R-001 added\n")
        self.assertEqual(brain("req", "add", "--quote", "second")[1], "R-002 added (no 'passes when' yet)\n")
        code, out = brain("req", "add", "--quote", "first words")
        self.assertEqual((code, out), (0, "already in the ledger (same words); nothing added\n"))
        self.assertEqual(sorted(self.rows()), ["R-001", "R-002"])
        self.assertEqual(self.rows()["R-001"]["quote"], "first words")
        self.assertEqual(self.rows()["R-001"]["status"], "open")
        self.assertEqual(req.next_id([{"id": "R-007"}, {"id": "X-9"}, {"id": "R-0a"}]), "R-008")
        self.assertEqual(req.next_id([]), "R-001")
        self.assertEqual(req.next_id([{"id": "R-099"}]), "R-100")

    def test_a_chats_new_ids_carry_its_tag_and_the_tag_may_be_left_out(self):
        os.environ["BRAIN_SESSION_ID"] = "chat-one"
        first = brain("req", "add", "--quote", "q", "--passes-when", "w")[1].split()[0]
        os.environ["BRAIN_SESSION_ID"] = "chat-two"
        self.assertRegex(first, r"^R-001-[0-9a-f]{3}$")
        self.assertNotEqual(req.next_id([]), first)
        self.assertRegex(req.next_id([{"id": first}]), r"^R-002-")
        self.assertEqual(brain("req", "evidence", "r-001", "e", "--done")[0], 0)
        self.assertEqual(req.load(self.p)[0]["status"], "done")
        self.assertIn("say which, R-1-a or R-1-b", req.absent([{"id": "R-1-a"}, {"id": "R-1-b"}], "R-1"))
        self.assertIsNone(req.find([{"id": "R-1-a"}, {"id": "R-1-b"}], "R-1"))

    def test_two_chats_ledgers_merged_into_one_file_load_the_same_in_any_order(self):
        """What a union merge leaves: one line open and done, and two
        requirements that took the same number."""
        lines = [{"id": "R-001", "quote": "shared", "status": "open", "evidence": ["seen"], "added": "2026-01-01"},
                 {"id": "R-001", "quote": "shared", "status": "done", "passes_when": "w", "evidence": ["log 1"], "added": "2026-01-01"},
                 {"id": "R-002", "quote": "from chat a", "passes_when": "a", "status": "open", "evidence": [], "added": "2026-01-02"},
                 {"id": "R-002", "quote": "from chat b", "passes_when": "b", "status": "done", "evidence": ["b"], "added": "2026-01-02"}]
        f = self.p / ".brain" / "requirements.jsonl"
        seen = []
        for order in (lines, lines[::-1]):
            f.write_text(c.dump_jsonl(order))
            self.assertEqual(brain("req", "check")[0], 1)
            rows = {r["quote"]: r for r in req.load(self.p)}
            self.assertEqual(len(rows), 3)
            self.assertEqual((rows["shared"]["status"], sorted(rows["shared"]["evidence"]), rows["shared"]["passes_when"]), ("done", ["log 1", "seen"], "w"))
            self.assertEqual((rows["from chat a"]["status"], rows["from chat b"]["status"]), ("open", "done"))
            seen.append({q: r["id"] for q, r in rows.items()})
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(len(set(seen[0].values())), 3)
        # saved once under the new id, then merged again with a chat that still has the old line
        req.save(self.p, req.load(self.p))
        f.write_text(f.read_text() + c.dump_jsonl(lines[2:]))
        self.assertEqual({r["quote"]: r["id"] for r in req.load(self.p)}, seen[0])

    def test_implied_lines_keep_their_assumption_apart(self):
        brain("req", "add", "--quote", "needs a login", "--implied", "--assumption", " owner said users ")
        row = self.rows()["R-001"]
        self.assertTrue(row["implied"])
        self.assertEqual(row["assumption"], "owner said users")
        md = (self.p / ".brain" / "REQUIREMENTS.md").read_text()
        self.assertIn("(implied) needs a login — assumed: owner said users", md)
        brain("req", "add", "--quote", "plain")
        self.assertNotIn("implied", self.rows()["R-002"])

    def test_commands_on_an_unmanaged_folder_exit_one_with_a_message(self):
        os.environ["BRAIN_PROJECT"] = str(self.ws)  # not a managed project
        for argv in (("add", "--quote", "x"), ("set", "R-001", "--check", "true"), ("evidence", "R-001", "e"),
                     ("verify",), ("drop", "R-001", "--reason", "r"), ("list",), ("check",)):
            code, out = brain("req", *argv)
            self.assertEqual(code, 1, argv)
            self.assertIn("no managed project", out, argv)

    def test_unknown_id_exits_one_for_set_evidence_and_drop(self):
        for argv in (("set", "R-009", "--check", "true"), ("evidence", "R-009", "e"), ("drop", "R-009", "--reason", "r")):
            self.assertEqual(brain("req", *argv), (1, "no requirement R-009\n"), argv)

    def test_set_updates_only_what_is_given(self):
        brain("req", "add", "--quote", "q", "--passes-when", "old", "--check", "true")
        self.assertEqual(brain("req", "set", "r-001", "--passes-when", " new "), (0, "R-001 updated\n"))
        row = self.rows()["R-001"]
        self.assertEqual((row["passes_when"], row["check"]), ("new", "true"))
        brain("req", "set", "R-001", "--check", " echo 1 ")
        self.assertEqual(self.rows()["R-001"]["check"], "echo 1")

    def test_evidence_dedupes_clips_and_done_needs_a_passes_when(self):
        brain("req", "add", "--quote", "q", "--passes-when", "w")
        code, out = brain("req", "evidence", "R-001", "a", "a", "b")
        self.assertEqual((code, out), (0, "R-001: 2 evidence item(s), status open\n"))
        exact = "x" * 240
        brain("req", "evidence", "R-001", exact, "y" * 241)
        ev = self.rows()["R-001"]["evidence"]
        self.assertEqual(ev[2], exact)
        self.assertEqual(ev[3], "y" * 239 + "…")
        code, out = brain("req", "evidence", "R-001", "ok", "--done")
        self.assertEqual((code, out), (0, "R-001: 5 evidence item(s), status done\n"))
        self.assertEqual(self.rows()["R-001"]["done"], c.today())
        brain("req", "add", "--quote", "no bar")
        code, out = brain("req", "evidence", "R-002", "e", "--done")
        self.assertEqual((code, out), (1, "R-002: cannot mark done without a 'passes when'\n"))
        self.assertEqual(self.rows()["R-002"]["status"], "open")

    def test_command_functions_return_an_integer_exit_code(self):
        brain("req", "add", "--quote", "q", "--passes-when", "w", "--check", "true")
        args = argparse.Namespace(project=str(self.p), id="R-001", evidence=["e"], done=False)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(req.cmd_evidence(args), 0)
            self.assertEqual(req.cmd_list(argparse.Namespace(project=str(self.p), open=False, limit=15)), 0)
            self.assertEqual(req.cmd_check(argparse.Namespace(project=str(self.p))), 1)

    def test_verify_with_everything_passing_exits_zero_and_then_has_nothing_to_do(self):
        brain("req", "add", "--quote", "q", "--passes-when", "w", "--check", "true")
        code, out = brain("req", "verify")
        self.assertEqual(code, 0)
        self.assertIn("R-001: passed · done", out)
        self.assertEqual(self.rows()["R-001"]["status"], "done")
        self.assertEqual(brain("req", "verify"), (0, "no open requirement to verify\n"))

    def test_verify_names_the_failing_line_and_a_missing_check(self):
        brain("req", "add", "--quote", "nocheck", "--passes-when", "w")
        brain("req", "add", "--quote", "bad", "--passes-when", "w", "--check", "sh -c 'echo boom; exit 3'")
        brain("req", "add", "--quote", "gone", "--passes-when", "w", "--check", "no-such-command-xyz")
        brain("req", "add", "--quote", "other", "--passes-when", "w", "--check", "true")
        code, out = brain("req", "verify", "R-001", "R-002", "R-003")
        self.assertEqual(code, 1)
        self.assertIn("R-001: no check command", out)
        self.assertIn("R-002: FAILED (exit 3)", out)
        self.assertIn("boom", out)
        self.assertIn("R-003: the check is not a runnable command (exit 127)", out)
        self.assertEqual({k: v["status"] for k, v in self.rows().items()}, {"R-001": "open", "R-002": "open", "R-003": "open", "R-004": "open"})

    def test_drop_records_the_reason_and_check_accepts_it(self):
        brain("req", "add", "--quote", "q", "--passes-when", "w")
        self.assertEqual(brain("req", "drop", "R-001", "--reason", " not needed "), (0, "R-001 dropped: not needed\n"))
        self.assertEqual(self.rows()["R-001"]["status"], "dropped")
        code, out = brain("req", "check")
        self.assertEqual(code, 0)
        self.assertIn("all 1 line(s) done with evidence or dropped with a reason", out)
        self.assertIn("not needed", (self.p / ".brain" / "REQUIREMENTS.md").read_text())

    def test_problems_names_each_gap(self):
        rows = [{"id": "R-001", "status": "dropped"},
                {"id": "R-002", "status": "dropped", "reason": "r"},
                {"id": "R-003", "quote": "q"},
                {"id": "R-004", "status": "done", "passes_when": "w"},
                {"id": "R-005", "status": "done", "passes_when": "w", "evidence": ["e"]}]
        self.assertEqual(req.problems(rows), [
            "R-001: dropped without a reason",
            "R-003: no 'passes when' (how will this be checked?)",
            "R-003: open — q",
            "R-004: marked done with no evidence"])

    def test_check_counts_and_caps_the_list_at_twenty(self):
        for i in range(22):
            brain("req", "add", "--quote", f"line {i}", "--passes-when", "w")
        code, out = brain("req", "check")
        self.assertEqual(code, 1)
        self.assertIn("requirements: 0/22 done with evidence; not finished:", out)
        self.assertEqual(out.count("\n - "), 20)
        self.assertIn(" … 2 more", out)
        self.assertIn(" - R-020: open", out)
        self.assertNotIn("R-021", out)

    def test_list_shows_open_only_and_caps_at_the_limit(self):
        for i in range(17):
            brain("req", "add", "--quote", f"line {i}", "--passes-when", "w")
        brain("req", "evidence", "R-001", "e", "--done")
        code, out = brain("req")  # bare `brain req` lists, 15 at a time
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 16)
        self.assertIn("R-001 [done] line 0 → w", out)
        self.assertIn("… 2 more (see .brain/REQUIREMENTS.md)", out)
        code, out = brain("req", "list", "--open", "--limit", "3")
        self.assertEqual(out.strip().splitlines()[0], "R-002 [open] line 1 → w")
        self.assertEqual(len(out.strip().splitlines()), 4)
        self.assertIn("… 13 more", out)
        code, out = brain("req", "list")
        self.assertIn("… 2 more", out)

    def test_list_of_empty_and_all_done_ledgers(self):
        self.assertEqual(brain("req", "list"), (0, "ledger is empty\n"))
        brain("req", "add", "--quote", "q", "--passes-when", "w")
        brain("req", "evidence", "R-001", "e", "--done")
        self.assertEqual(brain("req", "list", "--open"), (0, "no open requirements\n"))

    def test_empty_ledger_is_fine_early_and_refused_at_project_size(self):
        self.assertIn("ledger is empty (fine", brain("req", "check")[1])
        m = c.load_manifest(self.p)
        m["tier"] = 3
        c.write_json(self.p / ".brain" / "project.json", m)
        st = self.p / ".brain" / "STATE.md"
        st.write_text(st.read_text().replace("stage: intake", "stage: build").replace("tier: 2", "tier: 3"))
        code, out = brain("req", "check")
        self.assertEqual(code, 1)
        self.assertIn("empty at project size", out)

    def test_a_broken_ledger_stops_every_command_with_exit_two(self):
        f = self.p / ".brain" / "requirements.jsonl"
        f.write_text('{"id": "R-001", "quote": "q"}\n\n{broken\n')
        code, out = brain("req", "check")
        self.assertEqual(code, 2)
        self.assertIn("requirements.jsonl line 3 is not valid JSON", out)
        f.write_text('{"id": "R-001"}\n[1]\n')
        self.assertIn("line 2 is not a requirement (no id)", brain("req", "list")[1])
        f.write_text('{"quote": "no id"}\n')
        self.assertIn("line 1 is not a requirement", brain("req", "list")[1])
        self.assertEqual(brain("req", "add", "--quote", "x")[0], 2)
        self.assertEqual(f.read_text(), '{"quote": "no id"}\n')  # nothing was overwritten

    def test_an_unreadable_file_is_reported_with_a_clipped_reason(self):
        f = self.p / ".brain" / "requirements.jsonl"
        f.write_bytes(b"\xff\xfe\xfa not text")
        with self.assertRaises(req.LedgerError) as cm:
            req.load(self.p)
        msg = str(cm.exception)
        self.assertTrue(msg.startswith("requirements.jsonl is not readable text ("))
        inner = msg.split("(", 1)[1].rstrip(")")
        self.assertEqual(len(inner), 60)
        self.assertTrue(inner.endswith("…"))

    def test_load_without_a_file_is_empty_and_find_ignores_case(self):
        os.remove(self.p / ".brain" / "requirements.jsonl")
        self.assertEqual(req.load(self.p), [])
        self.assertEqual(req.find([{"id": "R-001"}], "r-001"), {"id": "R-001"})
        self.assertIsNone(req.find([{"id": "R-001"}], "R-002"))

    def test_markdown_view_escapes_pipes_and_shows_status_and_evidence(self):
        brain("req", "add", "--quote", "a | b", "--passes-when", "c | d")
        brain("req", "evidence", "R-001", "ev1", "ev2", "--done")
        md = (self.p / ".brain" / "REQUIREMENTS.md").read_text()
        self.assertIn("| R-001 | a \\| b | c \\| d | done | ev1; ev2 |", md)


if __name__ == "__main__":
    unittest.main()
