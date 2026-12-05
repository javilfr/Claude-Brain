import json, os, subprocess, sys, tempfile, unittest
import analyze as A

HDR = "respondent_id,submitted_at,plan,age,country,satisfaction,recommend\n"


def run(body, bom=False):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "in.csv")
    with open(p, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(HDR + body)
    return A.analyze(p)


class TestCleaning(unittest.TestCase):
    def test_last_submission_wins_regardless_of_file_order(self):
        r, _ = run("1,2026-10-05 10:00,basic,30,ES,5,10\n"
                   "1,2026-10-01 10:00,basic,30,ES,1,0\n")
        self.assertEqual(r["duplicates_removed"], 1)
        self.assertEqual(r["mean_satisfaction"]["all"], 5)

    def test_identical_timestamp_keeps_lower_row(self):
        r, _ = run("1,2026-10-05 10:00,basic,30,ES,2,10\n"
                   "1,2026-10-05 10:00,basic,30,ES,4,10\n")
        self.assertEqual(r["mean_satisfaction"]["all"], 4)

    def test_invalid_ids(self):
        r, _ = run("TOTAL,,,,,,\n,2026-10-01 10:00,basic,30,ES,3,5\n"
                   "0,2026-10-01 10:00,basic,30,ES,3,5\n-2,2026-10-01 10:00,basic,30,ES,3,5\n"
                   "1.5,2026-10-01 10:00,basic,30,ES,3,5\n 7 ,2026-10-01 10:00,basic,30,ES,3,5\n")
        self.assertEqual((r["n_rows"], r["invalid_rows"], r["n_valid"]), (6, 5, 1))

    def test_age_groups_and_bounds(self):
        ages = ["17", "18", "29", "30", "44", "45", "64", "65", "99", "100", "", "abc", "-1", " 50"]
        body = "".join(f"{i+1},2026-10-01 10:00,basic,{a},ES,3,5\n" for i, a in enumerate(ages))
        _, d = run(body)
        self.assertEqual(d["n_by_age"], {"18-29": 2, "30-44": 2, "45-64": 3, "65+": 2, "unknown": 5})

    def test_satisfaction_and_recommend_validity(self):
        sats = [" 2", "N/A", "n/a", "", "0", "6", "-", "3 ", "4.0"]
        body = "".join(f"{i+1},2026-10-01 10:00,basic,30,ES,{s},{rc}\n"
                       for i, (s, rc) in enumerate(zip(sats, ["9", "11", "-3", "", "N/A", "6", "10", "0", "7"])))
        r, d = run(body)
        self.assertEqual(r["n_valid"], 9)
        self.assertEqual(r["n_satisfaction"], 2)
        self.assertEqual(r["mean_satisfaction"]["all"], 2.5)
        # recommend válidos: 9,6,10,0,7 -> 2 promotores, 2 detractores de 5
        self.assertEqual((d["nps_n"], d["promoters"], d["detractors"]), (5, 2, 2))
        self.assertEqual(r["nps"], 0)

    def test_plan_normalisation_and_other_plans(self):
        r, d = run("1,2026-10-01 10:00, Basic ,30,ES,2,5\n2,2026-10-01 10:00,PREMIUM,30,ES,4,5\n"
                   "3,2026-10-01 10:00,trial,30,ES,5,5\n4,2026-10-01 10:00,,30,ES,5,5\n")
        self.assertEqual(r["mean_satisfaction"], {"basic": 2, "premium": 4, "all": 4})
        self.assertEqual(d["n_other_plan"], 2)

    def test_header_only_and_bom(self):
        r, _ = run("", bom=True)
        self.assertEqual(r["n_rows"], 0)
        self.assertIsNone(r["nps"])
        self.assertIsNone(r["premium_vs_basic"]["p_value"])
        self.assertEqual(r["mean_by_age_group"]["65+"], None)


class TestStats(unittest.TestCase):
    def test_t_distribution(self):
        self.assertAlmostEqual(A.t_two_sided_p(2, 10), 0.073388, places=5)
        self.assertAlmostEqual(A.t_quantile_975(10), 2.228139, places=5)
        self.assertAlmostEqual(A.t_quantile_975(1e6), 1.959964, places=4)

    def test_welch_known_case(self):
        # Diferencia 1,5; varianzas iguales -> df = 6, t = 1.5/sqrt(2*(5/3)/4)
        w = A.welch([2, 3, 4, 5], [1, 1.5, 2.5, 3])
        self.assertAlmostEqual(w["diff"], 1.5)
        self.assertLess(w["ci95"][0], w["diff"])
        self.assertGreater(w["ci95"][1], w["diff"])

    def test_welch_small_groups(self):
        self.assertIsNone(A.welch([3], [1, 2])["p_value"])


class TestRealFile(unittest.TestCase):
    def test_cli_on_encuesta(self):
        out = tempfile.mkdtemp()
        subprocess.run([sys.executable, "analyze.py", "encuesta.csv", out], check=True, capture_output=True)
        r = json.load(open(os.path.join(out, "results.json")))
        self.assertEqual((r["n_rows"], r["invalid_rows"], r["duplicates_removed"], r["n_valid"]),
                         (424, 1, 11, 412))
        self.assertEqual(r["n_rows"] - r["invalid_rows"] - r["duplicates_removed"], r["n_valid"])
        self.assertTrue(os.path.exists(os.path.join(out, "INFORME.md")))


if __name__ == "__main__":
    unittest.main()
