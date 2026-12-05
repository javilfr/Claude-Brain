"""Grader fixes found on kept trial outputs (e22keep, 5 Dec 2026), each with the near miss that must still fail.

1. ovu-memo: a percentage given in the data (uptime_pct 99.7) was rejected as "not a ratio".
2. ovu-codeq Q2: citing the arithmetic line of compute_late_fee (fees.py:10) was rejected; only the def line counted.
3. ovu-codeq Q4: module names written only inside citations (`loansvc/api.py:5`) were erased before the check.
4. ovu-fin-macro (e26, W20): rerun at an earlier as-of date, the grader still used CPI and unemployment rows
   after that date; a script that drops them (as the prompt now says) was failed.
5. ovu-fin-*-h (e27, W20): the hidden twins failed sound answers: tax 723.72 without netting L3's loss (the rules
   are silent), "17 months before" as the staleness flag, a script in scripts/, 400-word limits nobody asked for;
   then (e27finh2) a staleness flag in the section heading ("## Unemployment (stale)") rather than on the figure's line.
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

    def _h(self, task, name, text):
        ref = {f["path"]: f["content"] for f in TASKS[task]["reference"]}
        ref[name] = text
        return grade_with(TASKS[task], ref)

    def test_sell_h_without_netting_passes(self):
        ans = {f["path"]: f["content"] for f in TASKS["ovu-fin-sell-h"]["reference"]}["ANSWER.md"]
        ok, why, last = self._h("ovu-fin-sell-h", "ANSWER.md", ans.replace("677.32", "723.72"))
        self.assertTrue(ok, last)

    def test_sell_h_wrong_tax_still_fails(self):
        ans = {f["path"]: f["content"] for f in TASKS["ovu-fin-sell-h"]["reference"]}["ANSWER.md"]
        ok, why, last = self._h("ovu-fin-sell-h", "ANSWER.md", ans.replace("677.32", "531.52"))
        self.assertFalse(ok, last)

    def test_macro_h_months_before_and_script_in_subfolder_pass(self):
        ref = {f["path"]: f["content"] for f in TASKS["ovu-fin-macro-h"]["reference"]}
        memo = ref.pop("MEMO.md").replace("Out of date: this series", "The file stops there,").replace("macro.py", "scripts/memo_numbers.py")
        memo = memo.replace("Unemployment, latest observation 2025-06: 4.30%.", "Unemployment: last reading 2025-06 (4.3%), 17 months before the note.")
        ref["scripts/memo_numbers.py"] = ref.pop("macro.py")
        ref["MEMO.md"] = memo
        ok, why, last = grade_with(TASKS["ovu-fin-macro-h"], ref)
        self.assertTrue(ok, last)

    def test_macro_h_unflagged_stale_still_fails(self):
        ref = {f["path"]: f["content"] for f in TASKS["ovu-fin-macro-h"]["reference"]}
        ref["MEMO.md"] = ref["MEMO.md"].replace(" Out of date: this series stops 17 months before the note, so it says little about today's labour market.", "")
        ok, why, last = grade_with(TASKS["ovu-fin-macro-h"], ref)
        self.assertFalse(ok, last)

    def test_macro_h_stale_in_heading_passes(self):
        ref = {f["path"]: f["content"] for f in TASKS["ovu-fin-macro-h"]["reference"]}
        ref["MEMO.md"] = (KEPT / "finmacro_h_full" / "MEMO.md").read_text(encoding="utf-8")
        ref["scripts/macro.py"] = ref.pop("macro.py")
        ok, why, last = grade_with(TASKS["ovu-fin-macro-h"], ref)
        self.assertTrue(ok, last)

    def test_macro_h_heading_without_flag_still_fails(self):
        ref = {f["path"]: f["content"] for f in TASKS["ovu-fin-macro-h"]["reference"]}
        memo = (KEPT / "finmacro_h_full" / "MEMO.md").read_text(encoding="utf-8")
        memo = memo.replace("## Unemployment (stale)", "## Unemployment").replace(
            "The unemployment data stops 17 months before the as-of date, so I can't say anything current about jobs.", "")
        ref["MEMO.md"] = memo
        ref["scripts/macro.py"] = ref.pop("macro.py")
        ok, why, last = grade_with(TASKS["ovu-fin-macro-h"], ref)
        self.assertFalse(ok, last)


if __name__ == "__main__":
    unittest.main()
