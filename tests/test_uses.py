"""Tests for evals/uses: the 500 kinds file and its coverage checker."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = ROOT / "evals" / "uses" / "kinds.jsonl"

_spec = importlib.util.spec_from_file_location("uses_check", ROOT / "evals" / "uses" / "check.py")
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


def _row(i, family="software", ready="yes", tier=1, rfam="software", share=50.0, **kw):
    r = {"id": f"t-{i:03d}", "family": family, "kind": f"kind {i}", "example": f"example {i}",
         "share": share, "mode": "fix", "size": tier, "deliverable": "a commit", "dod": "method/dod/code-change.md",
         "checks": ["tests pass"], "adds": "nothing: owner rules only", "risk": "low",
         "cost_target": "<= plain + $0.005", "tools": ["git"], "ready": ready,
         "gap": "" if ready == "yes" else "some gap", "expected_route": {"tier": tier, "family": rfam}}
    r.update(kw)
    return r


class RealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modes, cls.weights = check.load_modes()
        cls.rows, cls.load_errors = check.load_rows(KINDS)

    def test_modes_and_weights_parsed(self):
        self.assertIn("finance", self.modes)
        self.assertEqual(sum(self.weights.values()), 100)
        self.assertEqual(len(self.weights), 9)

    def test_schema_valid_and_500_rows(self):
        self.assertEqual(self.load_errors, [])
        self.assertEqual(len(self.rows), 500)
        self.assertEqual(check.validate(self.rows, self.modes, self.weights), [])

    def test_shares_sum_to_100(self):
        self.assertAlmostEqual(sum(r["share"] for r in self.rows), 100, delta=0.5)

    def test_every_family_present_with_its_weight(self):
        by_fam = {}
        for r in self.rows:
            by_fam.setdefault(r["family"], []).append(r)
        self.assertEqual(set(by_fam), set(self.weights))
        for fam, w in self.weights.items():
            self.assertAlmostEqual(sum(r["share"] for r in by_fam[fam]), w, delta=0.5, msg=fam)
            self.assertGreaterEqual(len(by_fam[fam]), w * 5 * 0.7, msg=f"{fam}: too few kinds")

    def test_ids_unique_and_examples_distinct(self):
        self.assertEqual(len({r["id"] for r in self.rows}), 500)
        self.assertEqual(len({r["example"].lower() for r in self.rows}), 500)

    def test_finance_is_honest(self):
        fin = [r for r in self.rows if r["family"] == "finance"]
        self.assertGreaterEqual(len(fin), 45)
        # a finance kind may be "yes" only once its definition of done and checker exist and the row names them
        for r in fin:
            if r["ready"] == "yes":
                self.assertEqual(r["dod"], "method/dod/finance.md", r["id"])
                self.assertTrue((ROOT / "method/dod/finance.md").is_file(), r["id"])
                self.assertTrue((ROOT / "kits/finance/fincheck.py").is_file(), r["id"])
                self.assertIn("kits/finance/fincheck.py", r["tools"], r["id"])

    def test_readiness_changes_are_logged(self):
        log = [json.loads(l) for l in (ROOT / "evals/uses/readiness_changes.jsonl").read_text().splitlines() if l.strip()]
        by = {r["id"]: r for r in self.rows}
        for x in log:
            self.assertTrue(x["reason"], x["id"])
            self.assertEqual(by[x["id"]]["ready"], x["new"]["ready"], x["id"])
        self.assertTrue(all(r["expected_route"]["family"] == "finance" for r in fin))

    def test_cli_runs_and_reports(self):
        code, out = check.run(KINDS)
        self.assertEqual(code, 0)
        self.assertIn("Readiness (share-weighted)", out)
        code, out = check.run(KINDS, as_json=True)
        rep = json.loads(out)
        self.assertTrue(rep["valid"])
        self.assertLessEqual(len(rep["top_gaps"]), 20)
        # Every reported gap names a definition of done that really is absent
        # (method/dod/finance.md was a gap until W3 added it).
        for path in rep["missing_dod"]:
            self.assertFalse((ROOT / path).exists(), path)
        self.assertEqual("method/dod/finance.md" in rep["missing_dod"],
                         not (ROOT / "method/dod/finance.md").exists())


class Fixture(unittest.TestCase):
    """The checker on a tiny hand-made file, against a fake classifier."""

    def fake(self, text):
        return {"example 1": {"tier": 1, "family": "software"},   # agrees
                "example 2": {"tier": 2, "family": "software"},   # tier wrong
                "example 3": {"tier": 0, "family": "data"},       # family wrong
                "example 4": {"tier": 1, "family": "finance"}}[text]  # agrees

    def rows(self):
        return [_row(1, share=40.0), _row(2, share=30.0, ready="partial"),
                _row(3, family="data", share=20.0, ready="no", tier=0, rfam="software"),
                _row(4, family="data", share=10.0, tier=1, rfam="finance")]

    def test_agreement_and_readiness(self):
        rep = check.report(self.rows(), classify=self.fake)
        o = rep["router"]["overall"]
        self.assertEqual((o["tier_exact"], o["family"], o["both"]), (75.0, 75.0, 50.0))
        self.assertEqual(rep["router"]["by_family"]["software"]["both"], 50.0)
        self.assertEqual(rep["router"]["by_family"]["data"]["both"], 50.0)
        self.assertEqual({d["id"] for d in rep["router"]["disagreements"]}, {"t-002", "t-003"})
        # readiness: 40*1 + 30*0.5 + 20*0 + 10*1 = 65 of 100
        self.assertEqual(rep["readiness"]["overall"], 65.0)
        self.assertEqual(rep["readiness"]["by_family"]["software"]["readiness"], round(100 * 55 / 70, 1))
        self.assertEqual(rep["readiness"]["by_family"]["data"]["readiness"], round(100 * 10 / 30, 1))
        self.assertEqual(rep["readiness"]["by_mode"]["fix"]["readiness"], 65.0)
        self.assertEqual(rep["top_gaps"][0]["gap"], "some gap")
        self.assertFalse(check.strict_ok(rep))

    def test_valid_fixture_passes(self):
        weights = {"software": 70.0, "data": 30.0}
        self.assertEqual(check.validate(self.rows(), {"fix"}, weights, expect_count=4), [])

    def test_invalid_rows_detected(self):
        weights = {"software": 70.0, "data": 30.0}
        rows = self.rows()
        rows[1]["ready"] = "maybe"
        rows[2]["id"] = rows[0]["id"]
        del rows[3]["checks"]
        errs = check.validate(rows, {"fix"}, weights, expect_count=4)
        self.assertTrue(any("ready must be" in e for e in errs))
        self.assertTrue(any("duplicate id" in e for e in errs))
        self.assertTrue(any("missing field checks" in e for e in errs))
        self.assertTrue(any("expected 500" in e for e in check.validate(self.rows(), {"fix"}, weights)))

    def test_share_and_gap_rules(self):
        weights = {"software": 70.0, "data": 30.0}
        rows = self.rows()
        rows[0]["share"] = 10.0
        rows[1]["gap"] = ""
        errs = check.validate(rows, {"fix"}, weights, expect_count=4)
        self.assertTrue(any("needs a gap" in e for e in errs))
        rows[1]["gap"] = "x"
        errs = check.validate(rows, {"fix"}, weights, expect_count=4)
        self.assertTrue(any("shares sum to" in e for e in errs))

    def test_missing_dod_is_a_gap_not_a_crash(self):
        rows = self.rows()
        rows[0]["dod"] = "method/dod/nope.md + skill brain-create"
        rep = check.report(rows, classify=self.fake)
        self.assertIn("method/dod/nope.md", rep["missing_dod"])
        self.assertNotIn("skill brain-create", rep["missing_dod"])

    def test_cli_on_invalid_file_exits_1(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "k.jsonl"
            p.write_text(json.dumps(_row(1, share=100.0)) + "\nnot json\n", encoding="utf-8")
            code, out = check.run(p, expect_count=None)
            self.assertEqual(code, 1)
            self.assertIn("not JSON", out)


if __name__ == "__main__":
    unittest.main()
