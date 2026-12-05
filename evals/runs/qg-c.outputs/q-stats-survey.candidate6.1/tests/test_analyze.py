import json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import analyze as a

HEAD = "respondent_id,submitted_at,plan,age,country,satisfaction,recommend\n"

def run(body, bom=False):
    fd, p = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", encoding="utf-8-sig" if bom else "utf-8") as f:
        f.write(HEAD + body)
    try:
        return a.analyze(p)[0]
    finally:
        os.remove(p)

class Rules(unittest.TestCase):
    def test_invalid_ids(self):
        r = run("TOTAL,,,,,,\n0,2026-10-01 10:00,basic,30,ES,3,5\n-4,2026-10-01 10:00,basic,30,ES,3,5\n,2026-10-01 10:00,basic,30,ES,3,5\n7,2026-10-01 10:00,basic,30,ES,4,9\n")
        self.assertEqual((r["n_rows"], r["invalid_rows"], r["n_valid"]), (5, 4, 1))

    def test_latest_submission_wins(self):
        r = run("5,2026-10-09 10:00,basic,30,ES,5,10\n5,2026-10-01 10:00,basic,30,ES,1,0\n5,2026-10-02 10:00,basic,30,ES,2,0\n")
        self.assertEqual(r["duplicates_removed"], 2)
        self.assertEqual(r["mean_satisfaction"]["all"], 5)
        self.assertEqual(r["nps"], 100)

    def test_exact_duplicate_counts_once(self):
        r = run("5,2026-10-01 10:00,basic,30,ES,4,9\n5,2026-10-01 10:00,basic,30,ES,4,9\n")
        self.assertEqual((r["duplicates_removed"], r["n_valid"]), (1, 1))

    def test_plan_normalised_and_trial_excluded(self):
        r = run("1,2026-10-01 10:00, BASIC ,30,ES,2,5\n2,2026-10-01 10:00,Premium ,30,ES,4,5\n3,2026-10-01 10:00,trial,30,ES,5,5\n")
        m = r["mean_satisfaction"]
        self.assertEqual((m["basic"], m["premium"]), (2, 4))
        self.assertAlmostEqual(m["all"], 11 / 3)

    def test_age_groups_and_bounds(self):
        rows = "".join(f"{i},2026-10-01 10:00,basic,{age},ES,{i % 5 + 1},5\n"
                       for i, age in enumerate(["18", "29", "30", "44", "45", "64", "65", "99", "17", "100", "abc", "", "-1"], start=1))
        r = run(rows)
        g = r["mean_by_age_group"]
        self.assertEqual(g["18-29"], (2 + 3) / 2)
        self.assertEqual(g["65+"], (3 + 4) / 2)
        self.assertEqual(g["unknown"], (5 + 1 + 2 + 3 + 4) / 5)

    def test_bad_satisfaction_and_recommend(self):
        r = run("1,2026-10-01 10:00,basic,30,ES,N/A,11\n2,2026-10-01 10:00,basic,30,ES,0,-3\n3,2026-10-01 10:00,basic,30,ES,6,N/A\n4,2026-10-01 10:00,basic,30,ES, 4 ,6\n5,2026-10-01 10:00,basic,30,ES,-,9\n")
        self.assertEqual(r["n_satisfaction"], 1)
        self.assertEqual(r["mean_satisfaction"]["all"], 4)
        self.assertEqual(r["nps"], 0)  # one detractor (6), one promoter (9)
        self.assertEqual(r["n_valid"], 5)

    def test_bom_and_empty_groups(self):
        r = run("1,2026-10-01 10:00,basic,30,ES,3,7\n", bom=True)
        self.assertEqual(r["n_valid"], 1)
        self.assertIsNone(r["mean_satisfaction"]["premium"])
        self.assertIsNone(r["premium_vs_basic"]["p_value"])

    def test_t_distribution(self):
        self.assertAlmostEqual(a.t_two_sided_p(2.0, 10), 0.073388, places=5)
        self.assertAlmostEqual(a.t_quantile(0.975, 10), 2.228139, places=5)

    def test_welch_known_values(self):
        # R: t.test(c(4,5,6,7,8), c(1,2,3,4,5)) -> t=3, df=8, p=0.01707, CI 0.6939 5.3061
        w = a.welch([4, 5, 6, 7, 8], [1, 2, 3, 4, 5])
        self.assertAlmostEqual(w["p_value"], 0.01707, places=4)
        self.assertAlmostEqual(w["ci95"][0], 0.6939, places=3)
        self.assertAlmostEqual(w["ci95"][1], 5.3061, places=3)

    def test_cli_writes_json(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "r.json")
        subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), "analyze.py"),
                        os.path.join(os.path.dirname(HERE), "encuesta.csv"), out], check=True, capture_output=True)
        r = json.load(open(out))
        self.assertEqual(sorted(r), sorted(["n_rows", "invalid_rows", "duplicates_removed", "n_valid", "n_satisfaction",
                                            "mean_satisfaction", "mean_by_age_group", "premium_vs_basic", "nps"]))
        self.assertEqual(r["n_valid"], r["n_rows"] - r["invalid_rows"] - r["duplicates_removed"])

if __name__ == "__main__":
    unittest.main()
