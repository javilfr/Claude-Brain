"""The regression gate profile of evals/run_whole.py (plan item G1). No Claude calls."""
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from evals import run_whole as W  # noqa: E402


def row(task, arm, passed, infra=False, cost=0.1):
    return {"task": task, "arm": arm, "passed": int(passed), "infra_error": infra, "cost_usd": cost}


class SampleTest(unittest.TestCase):
    def test_plan_is_deterministic_and_paired(self):
        a, b = W.gate_plan("cand", "full"), W.gate_plan("cand", "full")
        self.assertEqual(a, b)
        tasks = [t for _, t, _ in a]
        self.assertEqual(len(set(tasks)), 18)
        for t in set(tasks):
            self.assertEqual(sorted(arm for _, x, arm in a if x == t), ["cand", "full"])
        # the arm that goes first alternates
        self.assertEqual(a[0][2], "cand")
        self.assertEqual(a[2][2], "full")

    def test_sample_tasks_exist_in_overnight_split(self):
        ids = [t for _, ts in W.GATE_SAMPLE for t in ts]
        self.assertEqual(len(W.whole_tasks(ROOT, ids, W.GATE_SPLIT)), len(ids))

    def test_estimate_within_target(self):
        cost, minutes = W.gate_estimate(W.gate_plan("c", "full"), 3)
        self.assertLess(cost, 20)  # the default --max-cost: a gate is not refused as it stands
        self.assertLess(minutes, 25)
        _, serial = W.gate_estimate(W.gate_plan("c", "full"), 1)
        self.assertGreater(serial, minutes)

    def test_dry_run_calls_nothing(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = W.main(["gate", "--candidate", "candidate2", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("claude was not called", buf.getvalue())
        self.assertIn("36 trials", buf.getvalue())

    def test_tasks_outside_sample_refused(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(W.main(["gate", "--candidate", "candidate2", "--tasks", "ovl-pwa", "--dry-run"]), 1)

    def test_verdict_only_needs_run(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(W.main(["gate", "--candidate", "candidate2", "--verdict-only"]), 1)

    def test_unknown_variant(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(W.main(["gate", "--candidate", "no-such-variant", "--dry-run"]), 1)


class VerdictTest(unittest.TestCase):
    kinds = {"a1": "quick", "a2": "quick", "b1": "research"}

    def full(self, cand):
        base = [row("a1", "full", 1), row("a2", "full", 0), row("b1", "full", 1)]
        return base + [row(t, "cand", p) for t, p in cand.items()]

    def test_tie_passes(self):
        v = W.gate_verdict(self.full({"a1": 0, "a2": 1, "b1": 1}), "cand", "full", self.kinds)
        self.assertTrue(v["ok"])
        self.assertEqual(v["kinds"]["quick"]["state"], "tie")

    def test_lost_kind_fails(self):
        v = W.gate_verdict(self.full({"a1": 1, "a2": 1, "b1": 0}), "cand", "full", self.kinds)
        self.assertFalse(v["ok"])
        self.assertEqual(v["kinds"]["research"]["state"], "LOST")
        self.assertEqual(v["kinds"]["quick"]["state"], "won")

    def test_infra_error_not_counted(self):
        rows = self.full({"a1": 1, "a2": 0, "b1": 1}) + [row("b1", "cand", 0, infra=True, cost=9)]
        v = W.gate_verdict(rows, "cand", "full", self.kinds)
        self.assertTrue(v["ok"])
        self.assertEqual(v["kinds"]["research"]["cand"]["n"], 1)
        self.assertEqual(v["cost_ratio"], 1.0)

    def test_excluded_row_not_counted(self):
        bad = dict(row("b1", "cand", 0), excluded="variant defect, re-run")
        v = W.gate_verdict(self.full({"a1": 1, "a2": 0, "b1": 1}) + [bad], "cand", "full", self.kinds)
        self.assertTrue(v["ok"])
        self.assertEqual(v["kinds"]["research"]["cand"]["n"], 1)

    def test_rates_not_counts_when_trials_differ(self):
        rows = self.full({"a1": 1, "a2": 0, "b1": 1}) + [row("b1", "full", 1)]  # full 2/2, cand 1/1
        v = W.gate_verdict(rows, "cand", "full", self.kinds)
        self.assertEqual(v["kinds"]["research"]["state"], "tie")
        rows = self.full({"a1": 1, "a2": 0, "b1": 1}) + [row("b1", "cand", 0)]  # cand 1/2, full 1/1
        self.assertEqual(W.gate_verdict(rows, "cand", "full", self.kinds)["kinds"]["research"]["state"], "LOST")

    def test_excluded_rows_not_counted(self):
        rows = self.full({"a1": 1, "a2": 0, "b1": 1})
        rows.insert(0, dict(row("b1", "cand", 0), excluded="old hook"))
        self.assertTrue(W.gate_verdict(rows, "cand", "full", self.kinds)["ok"])

    def test_only_infra_is_incomplete(self):
        rows = [r for r in self.full({"a1": 1, "a2": 0}) ] + [row("b1", "cand", 0, infra=True)]
        v = W.gate_verdict(rows, "cand", "full", self.kinds)
        self.assertFalse(v["ok"])
        self.assertEqual(v["kinds"]["research"]["state"], "INCOMPLETE")

    def test_infra_error_is_rerun(self):
        seq = iter([True, False])
        counted, made = W.gate_trial(lambda k: row("a1", "cand", 1, infra=next(seq)))
        self.assertEqual(len(made), 2)
        self.assertFalse(counted["infra_error"])

    def test_rerun_is_bounded(self):
        counted, made = W.gate_trial(lambda k: row("a1", "cand", 0, infra=True), reruns=1)
        self.assertEqual(len(made), 2)
        self.assertTrue(counted["infra_error"])

    def test_no_rerun_on_fail(self):
        _, made = W.gate_trial(lambda k: row("a1", "cand", 0))
        self.assertEqual(len(made), 1)

    def test_pool_keeps_order(self):
        self.assertEqual(W.run_pool(list(range(10)), lambda x: x * 2, 3), [x * 2 for x in range(10)])


if __name__ == "__main__":
    unittest.main()
