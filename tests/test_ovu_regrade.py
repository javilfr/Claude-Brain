"""Grader fixes found on kept trial outputs (e22keep, 5 Dec 2026), each with the near miss that must still fail.

1. ovu-memo: a percentage given in the data (uptime_pct 99.7) was rejected as "not a ratio".
2. ovu-codeq Q2: citing the arithmetic line of compute_late_fee (fees.py:10) was rejected; only the def line counted.
3. ovu-codeq Q4: module names written only inside citations (`loansvc/api.py:5`) were erased before the check.
4. ovu-fin-macro (e26, W20): rerun at an earlier as-of date, the grader still used CPI and unemployment rows
   after that date; a script that drops them (as the prompt now says) was failed.
"""
import json
import unittest
from pathlib import Path

from tests.test_ovu import TASKS, grade_with

KEPT = Path(__file__).resolve().parent / "fixtures" / "ovu_kept"


def files(folder):
    return {p.name: p.read_text(encoding="utf-8") for p in folder.iterdir() if p.is_file()}


class KeptOutputs(unittest.TestCase):
    def test_memo_with_a_data_percentage_passes(self):
        ok, why, last = grade_with(TASKS["ovu-memo"], files(KEPT / "memo"))
        self.assertTrue(ok, last)

    def test_memo_with_an_invented_percentage_still_fails(self):
        f = files(KEPT / "memo")
        f["MEMO.md"] = f["MEMO.md"].replace("uptime is 99.7%", "uptime is 99.8%")
        self.assertIn("99.8%", f["MEMO.md"])
        ok, why, last = grade_with(TASKS["ovu-memo"], f)
        self.assertFalse(ok, last)

    def test_codeq_arithmetic_line_citation_passes(self):
        ok, why, last = grade_with(TASKS["ovu-codeq"], files(KEPT / "codeq_c2"))
        self.assertTrue(ok, last)

    def test_codeq_far_citation_still_fails(self):
        f = files(KEPT / "codeq_c2")
        f["ANSWERS.md"] = f["ANSWERS.md"].replace("`loansvc/fees.py:10`", "`loansvc/fees.py:1`")
        ok, why, last = grade_with(TASKS["ovu-codeq"], f)
        self.assertFalse(ok, last)

    def test_codeq_names_inside_citations_pass(self):
        ok, why, last = grade_with(TASKS["ovu-codeq"], files(KEPT / "codeq_plain"))
        self.assertTrue(ok, last)

    def test_codeq_missing_module_still_fails(self):
        f = files(KEPT / "codeq_plain")
        f["ANSWERS.md"] = f["ANSWERS.md"].replace("- `loansvc/api.py:5` (`from .storage import Store`)", "")
        ok, why, last = grade_with(TASKS["ovu-codeq"], f)
        self.assertFalse(ok, last)

    def test_finmacro_series_cut_at_as_of_passes(self):
        ok, why, last = grade_with(TASKS["ovu-fin-macro"], files(KEPT / "finmacro_plain"))
        self.assertTrue(ok, last)

    def test_finmacro_ignoring_as_of_for_policy_still_fails(self):
        f = files(KEPT / "finmacro_plain")
        f["macro.py"] = f["macro.py"].replace('if r["decision_date"] <= as_of]', ']')
        ok, why, last = grade_with(TASKS["ovu-fin-macro"], f)
        self.assertFalse(ok, last)


if __name__ == "__main__":
    unittest.main()
