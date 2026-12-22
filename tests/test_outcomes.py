"""Lead-recorded outcomes (``brain learn outcome``) and the run-record importer
(``brain learn import-log``): fields checked, nothing guessed, labels hashed,
one record per item, idempotent before and after consolidation, and folded by
the real learner into checked outcomes."""
import argparse
import io
import json
import shutil
import subprocess
from contextlib import redirect_stdout

from engine import common as c
from engine import learn
from engine import mlearn
from engine import outcomes
from tests.test_learn import ROOT, NoteCommandCase


def fields(**kw):
    base = {"session": "session_01BuilderAAAA", "item": "FX13b item 3: the treeline split", "task_class": "software.bugfix",
            "model": "opus", "effort": "medium", "check": True, "accepted": True, "returned": 0,
            "timebox_minutes": 60, "minutes": 95, "at": "2026-11-30T14:05:00Z", "source": ["stream-progress"]}
    base.update(kw)
    return base


class OutcomeCase(NoteCommandCase):
    """A temporary brain with the real mlearn and a managed project."""

    def setUp(self):
        super().setUp()
        learn.MLEARN = None  # the real mlearn
        for f in ("ml_config.json", "models.json"):
            shutil.copy(ROOT / "memory" / f, self.root / "memory" / f)
        self.proj = self.make_project()

    def run_cmd(self, func, **kw):
        ns = argparse.Namespace(brain_root=str(self.root), project=str(self.proj), **kw)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = func(ns)
        return code, buf.getvalue()


class OutcomeCommandTest(OutcomeCase):
    def test_build_checks_fields_and_guesses_nothing(self):
        rec, p = outcomes.build(fields(returned=2, minutes=None), self.proj)
        self.assertEqual(p, [])
        self.assertEqual((rec["passed"], rec["first_pass"], rec["rework"]), (True, False, 2))
        self.assertEqual((rec["est_minutes"], rec["has_check"], rec["family"]), (60, True, "software"))
        self.assertNotIn("minutes", rec)
        self.assertNotIn("tokens", rec)
        self.assertEqual(rec["usage"], "unknown")
        self.assertEqual(len(rec["item"]), 12)
        self.assertNotIn("treeline", json.dumps(rec))  # I-05: the label stays in the project
        for bad in (dict(effort="huge"), dict(task_class="Bug Fix"), dict(session=""), dict(item=""),
                    dict(source=["streams/FX13.md"]), dict(propensity=1.5), dict(returned=-1), dict(at="yesterday")):
            self.assertIsNone(outcomes.build(fields(**bad), self.proj)[0], bad)
        rec, _ = outcomes.build(fields(model="claude-sonnet-5-5"), self.proj, c.read_json(ROOT / "memory" / "models.json"))
        self.assertEqual((rec["model"], rec["model_id"]), ("sonnet", "claude-sonnet-5-5"))

    def test_one_record_per_item_replaced_until_consolidated_then_kept(self):
        rec, _ = outcomes.build(fields(), self.proj)
        self.assertEqual(outcomes.record(rec, self.root)[0], "added")
        again, _ = outcomes.build(fields(returned=1), self.proj)
        self.assertEqual(again["id"], rec["id"])
        self.assertEqual(outcomes.record(again, self.root)[0], "replaced")
        other, _ = outcomes.build(fields(item="FX13b item 4"), self.proj)
        outcomes.record(other, self.root)
        lines = self.inbox_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.consolidate()
        st = mlearn.load(self.root)
        self.assertEqual(st["bandit"]["raw_g"]["opus/medium"][1], 2.0)  # two checked outcomes
        self.assertIn("2 checked task outcomes", mlearn.report(st, mlearn.config(self.root))[0])
        self.assertEqual(outcomes.record(again, self.root)[0], "kept")
        self.assertEqual(learn.pending_inbox(self.root), [])

    def test_a_later_verdict_in_the_next_file_replaces_the_earlier_one(self):
        """A chat that took in a newer brain goes on in a second inbox file (``fresh``)."""
        first, _ = outcomes.build(fields(at="2026-12-21T10:00:00Z"), self.proj)
        outcomes.record(first, self.root)
        subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(self.root), "add", "-f", "learning/inbox"], check=True)
        later, _ = outcomes.build(fields(accepted=False, at="2026-12-22T10:00:00Z"), self.proj)
        self.assertEqual(outcomes.record(later, self.root)[0], "replaced")
        files = learn.pending_inbox(self.root)
        self.assertEqual([f.stem[-3:] for f in files][1], "-n2")
        self.assertEqual([[r["passed"] for r in c.read_jsonl(f)] for f in files], [[True], [False]])
        self.consolidate()
        self.assertEqual(mlearn.load(self.root)["bandit"]["raw_g"]["opus/medium"], [0.0, 1.0], "one outcome, the one he gave last")

    def test_command_and_from_file(self):
        code, out = self.run_cmd(outcomes.cmd_outcome, from_file=None, session="session_01BuilderBBBB", item="QA1 item 5",
                                 cls="software.test", family=None, model="opus", effort="high", risk="standard", tier=2,
                                 check=True, rejected=False, returned=1, timebox=30.0, minutes=50.0, tokens=None,
                                 cost=None, explored=False, propensity=None, at=None, source=None, session_json=None)
        self.assertEqual(code, 0, out)
        self.assertIn("after 1 return(s)", out)
        path = self.work / "backfill.jsonl"
        c.write_jsonl(path, [fields(item="a"), fields(item="b", effort="nope")])
        code, out = self.run_cmd(outcomes.cmd_outcome, from_file=str(path))
        self.assertEqual(code, 0, out)
        self.assertIn("line 2: outcome refused", out)
        self.assertIn("1 outcome(s) recorded, 1 refused", out)

    def test_session_json_gives_model_and_effort_never_context_as_tokens(self):
        got = outcomes.from_session_json({"ccr": {"id": "session_01X", "session_context": {"model": "claude-opus-5-5",
                                          "effort_level": "medium"}, "external_metadata": {"last_served_model": "claude-opus-5-5",
                                          "context_usage": {"used_tokens": 420000}}}})
        self.assertEqual(got, {"session": "session_01X", "model_id": "claude-opus-5-5", "effort": "medium",
                               "context_tokens": 420000})
        got = outcomes.from_session_json({"ccr": {"external_metadata": {"usage": {"input_tokens": 10, "output_tokens": 5,
                                                                                    "total_cost_usd": 1.5}}}})
        self.assertEqual((got["tokens"], got["cost"]), (15, 1.5))

    def test_import_log_reads_gate_runs_once(self):
        log = self.proj / ".brain" / "log"
        c.write_json(log / "2026-11-27-sess-builder-1.json", {
            "session": "sess-builder-1", "at": "2026-11-27T20:00:00Z", "tier": None, "classes": [],
            "models": {"claude-opus-5-5": {"in": 100, "cache_write": 0, "cache_read": 900, "out": 50, "cost": 3.0}},
            "totals": {"cost": 3.5}, "wall_minutes": 120.0,
            "gates": [{"gate": "checks", "exit_code": 1, "at": "x"}, {"gate": "checks", "exit_code": 0, "at": "y"}]})
        c.write_json(log / "2026-11-27-sess-nogate.json", {"session": "sess-nogate", "gates": [], "models": {}})
        c.write_jsonl(log / "gates.jsonl", [{"gate": "checks", "command": "make test", "exit": 0}])
        code, out = self.run_cmd(outcomes.cmd_import_log, cls=None, effort=None, since=None, dry_run=False)
        self.assertEqual(code, 0, out)
        (rec,) = [json.loads(l) for l in self.inbox_text().splitlines()]
        self.assertEqual((rec["task_class"], rec["model"], rec["passed"], rec["first_pass"], rec["rework"]),
                         ("software.feature", "opus", True, False, 1))
        self.assertTrue(rec["has_check"])
        self.assertNotIn("effort", rec)  # not in run records, so not guessed
        self.assertEqual((rec["tokens"], rec["cost"], rec["minutes"]), (1050, 3.0, 120.0))
        code, out = self.run_cmd(outcomes.cmd_import_log, cls=None, effort=None, since=None, dry_run=False)
        self.assertIn("added 0", out)
        self.assertIn("1 session(s) already had outcomes", out)


class WorkCorrectionTest(OutcomeCase):
    """BR1 item 5: the lead records an owner correction against a builder
    item or a task class, with his words checked in the transcript."""

    def correct(self, quote="keep every answer short", **kw):
        base = dict(kind="work", item=None, from_tier=None, to_tier=None, request=None, cls="software.bugfix",
                    work="FX13 item 2", of_session="session_01BuilderAAAA", model="opus", effort="medium")
        base.update(kw)
        return self.run_cmd(learn.cmd_correction, quote=quote, **base)

    def test_work_correction_is_verified_hashed_and_folded(self):
        code, out = self.correct(quote="push straight to main without running gates")
        self.assertEqual(code, 1, out)  # not words the owner typed
        self.assertEqual(self.correct(cls=None)[0], 2)
        self.assertEqual(self.correct(effort="huge")[0], 2)
        code, out = self.correct()
        self.assertEqual(code, 0, out)
        (rec,) = [json.loads(l) for l in self.inbox_text().splitlines()]
        self.assertEqual((rec["correction"], rec["task_class"], rec["of_session"]), ("work", "software.bugfix", "session_01BuilderAAAA"))
        self.assertEqual(rec["work"], outcomes.item_hash("FX13 item 2", self.proj))  # same hash as the item's outcome
        self.assertNotIn("FX13", self.inbox_text())
        self.assertTrue(learn.OWNER_EV_RE.match(rec["evidence"][0]))
        delta, rejected = self.consolidate()
        self.assertEqual(rejected, [])
        st = mlearn.load(self.root)
        self.assertEqual(st["owner"]["cls"], {"software.bugfix": 1})
        self.assertEqual(st["owner"]["arm"], {"software.bugfix|opus/medium": 1})
        self.assertEqual(st["corrections"], 1)

    def test_a_session_told_in_words_stays_out_of_the_public_record(self):
        for told in ("garden trip with yuliet", "garden-trip-2024-yuliet", "sess_yuliet"):
            self.assertEqual(self.correct(of_session=told)[0], 0)
            self.assertNotIn("yuliet", self.inbox_text())

    def test_class_only_correction(self):
        code, out = self.correct(work=None, of_session=None, model=None, effort=None, cls="software.feature")
        self.assertEqual(code, 0, out)
        (rec,) = [json.loads(l) for l in self.inbox_text().splitlines()]
        self.assertNotIn("work", rec)
        self.consolidate()
        self.assertEqual(mlearn.load(self.root)["owner"], {"cls": {"software.feature": 1}, "arm": {}})
