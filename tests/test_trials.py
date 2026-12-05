"""Experiment trials become learning data (``brain learn import-trials``):
graded rows become ``trial`` records, the current brain's rows also become
checked ``outcome`` records, infrastructure errors are skipped, importing twice
adds nothing, and the learner reports which variant wins per kind of work."""
import json

from engine import common as c
from engine import learn
from engine import mlearn
from engine import outcomes
from tests.test_outcomes import OutcomeCase


def row(task, arm, passed, trial=1, **kw):
    r = {"task": task, "arm": arm, "passed": passed, "trial": trial, "model": "sonnet", "effort": "medium",
         "tokens": 100000 if arm == "plain" else 140000, "cost_usd": 0.1, "turns": 6, "false_done": 0,
         "infra_error": False, "at": "2026-12-05T01:15:13Z"}
    r.update(kw)
    return r


TASKS = {"t-cont": {"task_class": "continue", "family": "software", "tier": 2},
         "t-quick": {"task_class": "software.question", "family": "software", "tier": 0}}


class TrialImportTest(OutcomeCase):
    def test_rows_become_trial_and_outcome_records(self):
        rows = [row("t-cont", "plain", 0), row("t-cont", "full", 1), row("t-quick", "core", 1),
                row("t-quick", "full", None), row("t-cont", "core", 1, infra_error=True),
                row("t-cont", "core", 0, excluded="grader defect")]
        recs = outcomes.trial_records(rows, TASKS, "e9")
        kinds = [r["kind"] for r in recs]
        self.assertEqual(kinds.count("trial"), 3)  # the ungraded and the infra error are skipped
        self.assertEqual(kinds.count("outcome"), 1)  # only the current brain (full) teaches the router
        t = next(r for r in recs if r["kind"] == "trial" and r["arm"] == "plain")
        self.assertEqual((t["task_class"], t["family"], t["passed"]), ("software.continue", "software", False))
        for r in recs:
            self.assertEqual(learn._record_problem(r), "", r)
        oc = next(r for r in recs if r["kind"] == "outcome")
        self.assertEqual((oc["recorded_by"], oc["first_pass"], oc["has_check"]), ("trial", True, True))

    def test_import_is_idempotent_and_folds_into_a_variant_table(self):
        runs = self.root / "runs"
        runs.mkdir()
        f = runs / "e9.jsonl"
        rows = []
        for i in range(3):
            rows += [row("t-cont", "plain", 0, trial=i + 1), row("t-cont", "full", 1, trial=i + 1)]
        f.write_text("".join(json.dumps(r) + "\n" for r in rows))
        (self.root / "evals" / "tasks").mkdir(parents=True, exist_ok=True)
        for k, v in TASKS.items():
            (self.root / "evals" / "tasks" / f"{k}.json").write_text(json.dumps(dict(v, id=k)))
        first = outcomes.import_trials([f], self.root)
        self.assertEqual(first["added"], 9)  # 6 trials + 3 outcomes of the full arm
        self.assertEqual({r["task_class"] for r in first["records"]}, {"software.continue"})
        again = outcomes.import_trials([f], self.root)
        self.assertEqual(again["added"], 0)
        st = json.loads(json.dumps(mlearn.SKELETON))
        cfg = c.read_json(self.root / "memory" / "ml_config.json")
        for r in first["records"]:
            mlearn._fold_one(st, cfg, r["id"], r)
        table = mlearn.variant_table(st)
        self.assertEqual(table[0][0], "full")
        self.assertEqual(table[-1][0], "plain")
        fam = mlearn.variant_table(st, "f:software")
        self.assertEqual([a for a, *_ in fam], ["full", "plain"])

    def test_command_reports_counts_and_refuses_missing_files(self):
        code, out = self.run_cmd(outcomes.cmd_import_trials, files=[str(self.root / "nope.jsonl")], dry_run=True)
        self.assertEqual(code, 1)
        self.assertIn("no such run file", out)
