"""kits/finance/fincheck.py: money maths against hand-checked values, and the three gates.

Where each expected value comes from is written beside it. "Hand" means the
arithmetic is shown in the comment and can be redone on a calculator.
"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kits" / "finance"))

import fincheck as fc  # noqa: E402


def close(a, b, tol="1e-9"):
    return abs(D(str(a)) - D(str(b))) < D(tol)


class MoneyTests(unittest.TestCase):
    def test_xirr_microsoft_example(self):
        # Microsoft support, "XIRR function" worked example: flows -10,000; 2,750; 4,250;
        # 3,250; 2,750 on 1 Jan 2008, 1 Mar 2008, 30 Oct 2008, 15 Feb 2009, 1 Apr 2009
        # -> 0.373362535 (37.34%).
        flows = [("2008-01-01", -10000), ("2008-03-01", 2750), ("2008-10-30", 4250),
                 ("2009-02-15", 3250), ("2009-04-01", 2750)]
        # Excel iterates to 1e-8 accuracy, so compare at that tolerance.
        self.assertTrue(close(fc.xirr(flows), "0.373362535", "1e-8"))
        self.assertTrue(close(fc.xnpv(fc.xirr(flows), flows), 0, "1e-6"))

    def test_xirr_one_year_exact(self):
        # Hand: -1000 then +1100 exactly 365 days later -> 1100/1000 - 1 = 0.10.
        self.assertTrue(close(fc.xirr([("2023-01-01", -1000), ("2024-01-01", 1100)]), "0.1"))

    def test_xirr_needs_both_signs(self):
        with self.assertRaises(ValueError):
            fc.xirr([("2023-01-01", 100), ("2024-01-01", 100)])

    def test_twr_links_geometrically(self):
        # Hand: (1 + 0.10) * (1 - 0.05) - 1 = 1.045 - 1 = 0.045 (not the 0.05 a sum gives).
        self.assertEqual(fc.twr(["0.10", "-0.05"]), D("0.045"))

    def test_twr_ignores_flow_size(self):
        # Hand: values before flow 100, 110, 150; deposit of 30 on day 2.
        # r1 = 110/100 - 1 = 0.1; r2 = 150/(110+30) - 1 = 0.0714285714...
        # TWR = 1.1 * 1.0714285714 - 1 = 0.1785714286.
        r = fc.subperiod_returns([100, 110, 150], [0, 30, 0])
        self.assertTrue(close(r[1], "0.0714285714", "1e-10"))
        self.assertTrue(close(fc.twr(r), "0.1785714286", "1e-10"))

    def test_twr_wikipedia_growth_factors(self):
        # Wikipedia "Time-weighted return" (secondary): growth factors 2.0 and 0.75 -> 1.5, TWR 50%.
        self.assertEqual(fc.twr(["1.0", "-0.25"]), D("0.5"))

    def test_cagr_wikipedia_example(self):
        # Wikipedia "Compound annual growth rate" (secondary): $100 to $800 over 15 years -> 14.9%.
        self.assertEqual(fc.cagr(100, 800, 15).quantize(D("0.001")), D("0.149"))

    def test_bls_cpi_percent_change(self):
        # BLS "Calculating percent changes" fact sheet: CPI-U Dec 2021 278.802 -> Dec 2022 296.797
        # is 6.5%. A one-period CAGR is the same percent change: 17.995/278.802 = 0.064544.
        self.assertEqual((fc.cagr("278.802", "296.797", 1) * 100).quantize(D("0.1")), D("6.5"))

    def test_cagr(self):
        # Hand: doubling in 10 years -> 2 ** 0.1 - 1 = 0.0717734625 (rule of 72 gives ~7.2%).
        self.assertTrue(close(fc.cagr(100, 200, 10), "0.0717734625", "1e-10"))

    def test_max_drawdown(self):
        # Hand: peak 130 at index 3, trough 65 at index 4 -> 65/130 - 1 = -0.5.
        # The earlier fall 120 -> 90 is only -0.25.
        self.assertEqual(fc.max_drawdown([100, 120, 90, 130, 65]), (D("-0.5"), 3, 4))
        self.assertEqual(fc.max_drawdown([1, 2, 3])[0], 0)

    def test_sharpe(self):
        # Hand: monthly returns 1%, 3%, -1%, 5%, rf 0. Mean 0.02; deviations -0.01, 0.01,
        # -0.03, 0.03; sample variance 0.002/3; sd 0.0258198890.
        # Monthly Sharpe 0.02/0.0258198890 = 0.7745966692; annual x sqrt(12) = 2.6832815730.
        self.assertTrue(close(fc.sharpe(["0.01", "0.03", "-0.01", "0.05"]), "2.6832815730", "1e-9"))

    def test_sortino(self):
        # Hand: same returns, target 0. Only -0.01 is below target: DD = sqrt(0.0001/4) = 0.005.
        # 0.02/0.005 = 4; x sqrt(12) = 13.8564064606.
        self.assertTrue(close(fc.sortino(["0.01", "0.03", "-0.01", "0.05"]), "13.8564064606", "1e-9"))

    def test_mortgage_payment(self):
        # Hand: 200,000 at 6% a year, monthly, 30 years. r = 0.005, n = 360,
        # (1.005)^360 = 6.0225752; PMT = 200000*0.005/(1 - 1/6.0225752) = 1,199.10.
        self.assertEqual(fc.payment(200000, "0.005", 360).quantize(D("0.01")), D("1199.10"))
        self.assertEqual(fc.payment(1200, 0, 12), D(100))

    def test_real_return(self):
        # Hand (Fisher): 1.05/1.02 - 1 = 0.0294117647, not the 0.03 a subtraction gives.
        self.assertTrue(close(fc.real_return("0.05", "0.02"), "0.0294117647", "1e-10"))

    def test_money_cli(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(fc.main(["money", "real", "0.05", "0.02"]), 0)
        self.assertEqual(buf.getvalue().strip(), "0.0294117647")


class GateTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = fc.main(list(args))
        return code, buf.getvalue()

    # ---- trace
    def test_trace_passes_on_rounded_and_percent_figures(self):
        out = self.d / "outputs"; out.mkdir()
        (out / "metrics.json").write_text('{"cagr": 0.071773, "mdd": -0.5, "final": 12345.678, "years": 10}')
        rep = self.d / "REPORT.md"
        rep.write_text("# Results 2024\n1. Summary\nCAGR was 7.18% over 10 years; the worst drawdown fell 50%.\n"
                       "Final value $12,345.68 (see `outputs/metrics.json`).\n")
        code, text = self.run_cli("trace", str(rep), str(out))
        self.assertEqual(code, 0, text)
        self.assertIn("4/4", text)  # 7.18%, 10, 50%, 12,345.68

    def test_trace_fails_on_invented_figure(self):
        out = self.d / "outputs"; out.mkdir()
        (out / "m.csv").write_text("metric,value\nsharpe,0.81\n")
        rep = self.d / "REPORT.md"
        rep.write_text("Sharpe 0.81 and an alpha of 3.2% a year.\n")
        code, text = self.run_cli("trace", str(rep), str(out))
        self.assertEqual(code, 1)
        self.assertIn("3.2%", text)

    def test_trace_ignore_marker(self):
        out = self.d / "o"; out.mkdir(); (out / "a.txt").write_text("1.5")
        rep = self.d / "R.md"
        rep.write_text("Value 1.5\nRule of 72 says 7.2 <!-- fincheck: ignore -->\n")
        self.assertEqual(self.run_cli("trace", str(rep), str(out))[0], 0)

    # ---- dates
    def test_dates_flags_undated_price(self):
        rep = self.d / "R.md"
        rep.write_text("The 10-year Treasury yield is 4.2%.\n"
                       "The S&P 500 closed at 6,000 on 2026-12-04 (source: https://fred.stlouisfed.org/series/SP500).\n")
        code, text = self.run_cli("dates", str(rep))
        self.assertEqual(code, 1)
        self.assertIn("R.md:1", text)
        self.assertNotIn("R.md:2", text)

    def test_dates_section_scope_and_tables(self):
        rep = self.d / "R.md"
        rep.write_text("## Rates\nAs of 2026-12-04, source: FRED series DGS10.\n"
                       "The 10-year yield is 4.2%.\n\n"
                       "## Table\n| Index | Close | As of | Source |\n|---|---|---|---|\n"
                       "| IBEX 35 | €12,000 | 2026-12-04 | https://www.bolsasymercados.es |\n"
                       "| DAX | €20,000 | | |\n")
        code, text = self.run_cli("dates", str(rep))
        self.assertEqual(code, 1)
        self.assertIn("R.md:9", text)  # DAX row has empty date and source cells
        self.assertIn("2/3", text)

    def test_dates_ignores_non_market_percent(self):
        rep = self.d / "R.md"
        rep.write_text("Tests pass 100% of the time.\n")
        self.assertEqual(self.run_cli("dates", str(rep))[0], 0)

    # ---- lookahead
    PRICES = "date,close\n" + "\n".join(
        f"2024-01-{d:02d},{100 + (d * 7) % 11}" for d in range(1, 29)) + "\n"
    HONEST = (
        "import csv,sys\n"
        "rows=list(csv.reader(open(sys.argv[1])))[1:]\n"
        "for i in range(1,len(rows)):\n"
        "    if float(rows[i][1])>float(rows[i-1][1]): print(rows[i][0]+',BUY,'+rows[i][1])\n")
    CHEAT = (
        "import csv,sys\n"
        "rows=list(csv.reader(open(sys.argv[1])))[1:]\n"
        "for i in range(len(rows)-1):\n"
        "    if float(rows[i+1][1])>float(rows[i][1]): print(rows[i][0]+',BUY,'+rows[i][1])\n")
    # The cheat reads tomorrow's close; the honest one only yesterday's.

    def _write(self, name, text):
        p = self.d / name; p.write_text(text); return str(p)

    def test_lookahead_passes_honest_strategy(self):
        code, text = self.run_cli("lookahead", self._write("honest.py", self.HONEST),
                                  self._write("p.csv", self.PRICES))
        self.assertEqual(code, 0, text)

    def test_lookahead_catches_peeking_strategy(self):
        code, text = self.run_cli("lookahead", self._write("cheat.py", self.CHEAT),
                                  self._write("p.csv", self.PRICES))
        self.assertEqual(code, 1, text)
        self.assertIn("FAIL", text)

    def test_lookahead_vacuous_when_no_early_trades(self):
        code, text = self.run_cli("lookahead", self._write("none.py", "print('no trades')\n"),
                                  self._write("p.csv", self.PRICES))
        self.assertEqual(code, 2)
        self.assertIn("vacuous", text)


if __name__ == "__main__":
    unittest.main()
