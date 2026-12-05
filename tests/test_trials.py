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
        self.assertEqual({r["kind"] for r in outcomes.trial_records(rows, TASKS, "e9")}, {"trial"})  # router untouched by default
        recs = outcomes.trial_records(rows, TASKS, "e9", teach_router=True)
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
        first = outcomes.import_trials([f], self.root, teach_router=True)
        self.assertEqual(first["added"], 9)  # 6 trials + 3 outcomes of the full arm
        self.assertEqual({r["task_class"] for r in first["records"]}, {"software.continue"})
        again = outcomes.import_trials([f], self.root, teach_router=True)
        self.assertEqual(again["added"], 0)
        cfg = mlearn.config(self.root) if hasattr(mlearn, "config") else c.read_json(self.root / "memory" / "ml_config.json")
        st = mlearn.fold({}, first["records"], cfg)  # the real entry point consolidation uses
        table = mlearn.variant_table(st)
        self.assertEqual(table[0][0], "full")
        self.assertEqual(table[-1][0], "plain")
        fam = mlearn.variant_table(st, "f:software")
        self.assertEqual([a for a, *_ in fam], ["full", "plain"])

    def test_command_reports_counts_and_refuses_missing_files(self):
        code, out = self.run_cmd(outcomes.cmd_import_trials, files=[str(self.root / "nope.jsonl")], dry_run=True)
        self.assertEqual(code, 1)
        self.assertIn("no such run file", out)


class TrialVersionTest(OutcomeCase):
    def test_a_labelled_brain_version_stays_apart_and_skips_the_router(self):
        recs = outcomes.trial_records([row("t-cont", "full", 0)], TASKS, "e9", rev="pre-fix")
        self.assertEqual([(r["kind"], r["arm"]) for r in recs], [("trial", "full@pre-fix")])
        self.assertEqual(learn._record_problem(recs[0]), "")


class TrialModelTest(OutcomeCase):
    def test_another_model_never_pools_with_the_base_model(self):
        self.assertEqual(outcomes.trial_arm({"arm": "modes", "model": "claude-sonnet-5-5"}), "modes")
        recs = outcomes.trial_records([row("t-cont", "plain", 1), row("t-cont", "plain", 1, model="opus")], TASKS, "e9")
        self.assertEqual([r["arm"] for r in recs if r["kind"] == "trial"], ["plain", "plain·opus"])
        self.assertEqual(learn._record_problem(recs[1]), "")


class PairedTest(OutcomeCase):
    def test_only_matched_trials_count_and_easy_tasks_do_not_flatter_an_arm(self):
        def t(run, task, arm, passed, trial=1, cost=0.1):
            return {"kind": "trial", "run": run, "task": task, "arm": arm, "trial": trial, "passed": passed,
                    "cost": cost, "family": "software", "task_class": "software.x"}
        rows = [t("r1", "hard", "full", True), t("r1", "hard", "plain", False),
                t("r1", "easy", "full", True), t("r1", "easy", "plain", True),
                t("r2", "easy", "thin", True), t("r2", "easy2", "thin", True)]   # thin never met full
        v = mlearn.paired(rows, "plain", "full")
        self.assertEqual((v["pairs"], v["b_wins"], v["a_wins"], v["ties"]), (2, 1, 0, 1))
        self.assertEqual(mlearn.paired(rows, "full", "thin")["pairs"], 0)
        lines = mlearn.paired_lines(rows, "full")
        self.assertEqual(len(lines), 1)
        self.assertIn("no difference shown", lines[0])          # one differing pair proves nothing
        many = rows + [t("r3", f"h{i}", "full", True) for i in range(6)] + [t("r3", f"h{i}", "plain", False) for i in range(6)]
        self.assertIn("full better", mlearn.paired_lines(many, "full")[0])

    def test_trial_rows_read_from_the_inbox_and_the_command_prints(self):
        inbox = self.root / "learning" / "inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        recs = outcomes.trial_records([row("t-cont", "plain", 0), row("t-cont", "full", 1)], TASKS, "e9")
        (inbox / "2026-12-05-trial-e9.jsonl").write_text("\n".join(json.dumps(r) for r in recs) + "\n")
        got = mlearn.trial_rows(self.root)
        self.assertEqual(sorted(r["arm"] for r in got), ["full", "plain"])
        self.assertIn("plain vs full: 1 matched", mlearn.paired_lines(got)[0])


class VariantVerdictTest(OutcomeCase):
    def _state(self, cells):
        st = json.loads(json.dumps(mlearn.SKELETON))
        st["variants"]["g:all"] = cells
        return st

    def test_three_trials_never_switch_but_a_clear_lead_over_many_does(self):
        few = self._state({"full": [1, 3, 300000, 0.3, 0, 30], "thin": [3, 3, 200000, 0.2, 0, 30]})
        self.assertEqual(mlearn.variant_verdict(few)["keep"], "full")
        many = self._state({"full": [6, 20, 3000000, 3.0, 2, 200], "thin": [19, 20, 2000000, 2.0, 0, 200]})
        v = mlearn.variant_verdict(many)
        self.assertEqual(v["keep"], "thin")
        self.assertGreater(v["p_best"]["thin"], 0.95)

    def test_a_tie_goes_to_the_current_brain(self):
        tie = self._state({"full": [10, 10, 300000, 0.3, 0, 30], "plain": [10, 10, 200000, 0.2, 0, 30]})
        self.assertEqual(mlearn.variant_verdict(tie)["keep"], "full")


class LearningLoopTest(OutcomeCase):
    """L1: a run imports and consolidates itself, harness calls are not
    captured as sessions, and the weekly replay plans within budget."""

    def _whole(self):
        import importlib
        import sys
        sys.path.insert(0, str(c.BRAIN_ROOT / "evals"))
        return importlib.import_module("run_whole"), importlib.import_module("replay_weekly")

    def test_run_import_uses_import_trials_then_consolidates(self):
        from unittest import mock
        W, _ = self._whole()
        (self.root / "evals" / "tasks").mkdir(parents=True, exist_ok=True)
        for k, v in TASKS.items():
            (self.root / "evals" / "tasks" / f"{k}.json").write_text(json.dumps(dict(v, id=k)))
        f = self.root / "e9.jsonl"
        f.write_text(json.dumps(row("t-cont", "plain", 0)) + "\n" + json.dumps(row("t-cont", "full", 1)) + "\n")
        with mock.patch.object(learn, "cmd_consolidate", return_value=0) as cons:
            self.assertEqual(W.import_and_consolidate(f, self.root), 0)
            cons.assert_called_once()
        self.assertEqual(outcomes.import_trials([f], self.root)["added"], 0)  # already imported
        with mock.patch.object(W, "cmd_run", side_effect=lambda a: int(not a.do_import)):
            self.assertEqual(W.main(["run", "x", "--import"]), 0)

    def test_harness_calls_skip_the_stop_hook_capture(self):
        import os
        import subprocess
        import sys
        W, _ = self._whole()
        self.assertEqual(W.clean_env({"PATH": "/bin"})["BRAIN_NO_CAPTURE"], "1")
        hook = c.BRAIN_ROOT / ".claude" / "hooks" / "session_end.py"
        self.assertIn('BRAIN_NO_CAPTURE', hook.read_text())
        t = self.root / "t.jsonl"
        t.write_text("")
        env = dict(os.environ, BRAIN_NO_CAPTURE="1")
        r = subprocess.run([sys.executable, str(hook)], input=json.dumps({"session_id": "zz-test", "transcript_path": str(t)}),
                           text=True, capture_output=True, env=env, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_weekly_replay_plan_is_fixed_varied_and_under_budget(self):
        _, R = self._whole()
        p1, p2 = R.plan(), R.plan()
        self.assertEqual(p1, p2)  # fixed sample
        self.assertEqual(p1["arms"][0], "full")
        self.assertNotEqual(p1["arms"][1], "full")
        self.assertGreaterEqual(p1["trials"], 16)
        self.assertLessEqual(p1["trials"], 24)
        self.assertLess(p1["estimate_usd"], 6)
        self.assertEqual(len({t["task_class"] for t in p1["tasks"]}), len(p1["tasks"]))
        self.assertGreaterEqual(len({t["family"] for t in p1["tasks"]}), 4)
        self.assertEqual(R.main(["--dry-run"]), 0)
