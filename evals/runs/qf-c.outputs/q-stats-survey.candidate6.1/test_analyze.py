"""Tests for analyze.py. Run: python3 -m unittest -v test_analyze"""
import csv
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

import analyze as A

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = "respondent_id,submitted_at,plan,age,country,satisfaction,recommend\n"


def run_csv(body, header=HEADER):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "in.csv")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(header + body)
        out = os.path.join(d, "r.json")
        A.main([p, "--out", out, "--report", os.path.join(d, "i.md")])
        with open(out) as fh:
            return json.load(fh)


class Distributions(unittest.TestCase):
    def test_t_quantiles_match_tables(self):
        self.assertAlmostEqual(A.t_ppf(0.975, 10), 2.228139, places=5)
        self.assertAlmostEqual(A.t_ppf(0.975, 1), 12.706205, places=4)
        self.assertAlmostEqual(A.t_ppf(0.975, 1e7), 1.959964, places=4)

    def test_two_sided_p(self):
        self.assertAlmostEqual(A.t_sf2(2.228139, 10), 0.05, places=5)
        self.assertAlmostEqual(A.t_sf2(0.0, 5), 1.0, places=9)


class Rules(unittest.TestCase):
    def test_invalid_ids_dropped(self):
        r = run_csv("TOTAL,,,,,,\n0,2026-10-01 10:00,basic,30,ES,3,5\n-2,2026-10-01 10:00,basic,30,ES,3,5\n"
                    ",2026-10-01 10:00,basic,30,ES,3,5\n7,2026-10-01 10:00,basic,30,ES,3,5\n")
        self.assertEqual((r["n_rows"], r["invalid_rows"], r["n_valid"]), (5, 4, 1))

    def test_latest_submission_wins_regardless_of_file_order(self):
        r = run_csv("5,2026-10-09 10:00,basic,30,ES,5,10\n5,2026-10-01 10:00,basic,30,ES,1,0\n"
                    "5,2026-10-05 10:00,basic,30,ES,2,0\n")
        self.assertEqual(r["duplicates_removed"], 2)
        self.assertEqual(r["mean_satisfaction"]["all"], 5)
        self.assertEqual(r["nps"], 100)

    def test_exact_duplicate_counts_once(self):
        r = run_csv("5,2026-10-09 10:00,basic,30,ES,4,8\n5,2026-10-09 10:00,basic,30,ES,4,8\n")
        self.assertEqual((r["duplicates_removed"], r["n_valid"]), (1, 1))

    def test_plan_normalised_and_trial_excluded_from_comparison(self):
        r = run_csv("1,2026-10-01 10:00, BASIC ,30,ES,2,5\n"
                    "2,2026-10-01 10:00,Premium ,30,ES,4,5\n3,2026-10-01 10:00,trial,30,ES,5,5\n")
        m = r["mean_satisfaction"]
        self.assertEqual((m["basic"], m["premium"], m["all"]), (2, 4, 11 / 3))
        self.assertEqual(r["premium_vs_basic"]["diff"], 2)
        self.assertEqual(r["premium_vs_basic"]["ci95"], [None, None])  # n=1 per group

    def test_age_boundaries(self):
        rows = [(1, "17", 1), (2, "18", 2), (3, "29", 2), (4, "30", 3), (5, "44", 3), (6, "45", 4),
                (7, "64", 4), (8, "65", 5), (9, "99", 5), (10, "100", 1), (11, "abc", 1), (12, "", 1)]
        body = "".join(f"{i},2026-10-01 10:00,basic,{a},ES,{s},5\n" for i, a, s in rows)
        g = run_csv(body)["mean_by_age_group"]
        self.assertEqual(g, {"18-29": 2, "30-44": 3, "45-64": 4, "65+": 5, "unknown": 1})

    def test_satisfaction_and_recommend_validity(self):
        body = ("1,2026-10-01 10:00,basic,30,ES,N/A,9\n2,2026-10-01 10:00,basic,30,ES,0,10\n"
                "3,2026-10-01 10:00,basic,30,ES,6,11\n4,2026-10-01 10:00,basic,30,ES, 4 ,-3\n"
                "5,2026-10-01 10:00,basic,30,ES,3.5,6\n6,2026-10-01 10:00,basic,30,ES,,7\n")
        r = run_csv(body)
        self.assertEqual(r["n_valid"], 6)            # missing answers keep the row
        self.assertEqual(r["n_satisfaction"], 1)     # only " 4 "
        self.assertEqual(r["mean_satisfaction"]["all"], 4)
        # recommend valid: 9, 10, 6, 7 -> 2 promoters, 1 detractor of 4
        self.assertAlmostEqual(r["nps"], 25.0)

    def test_empty_groups_give_null_not_crash(self):
        r = run_csv("1,2026-10-01 10:00,trial,30,ES,N/A,N/A\n")
        self.assertIsNone(r["mean_satisfaction"]["basic"])
        self.assertIsNone(r["premium_vs_basic"]["diff"])
        self.assertIsNone(r["nps"])

    def test_header_only(self):
        r = run_csv("")
        self.assertEqual((r["n_rows"], r["n_valid"]), (0, 0))

    def test_semicolon_and_bom(self):
        r = run_csv("1;2026-10-01 10:00;basic;30;ES;3;9\n", header="﻿" + HEADER.replace(",", ";"))
        self.assertEqual(r["mean_satisfaction"]["basic"], 3)


class IndependentCheck(unittest.TestCase):
    """Recompute the real file with separate code; permutation test for the p-value."""

    def test_real_file(self):
        path = os.path.join(HERE, "encuesta.csv")
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "r.json")
            subprocess.run([sys.executable, os.path.join(HERE, "analyze.py"), path, "--out", out,
                            "--report", ""], check=True, capture_output=True)
            res = json.load(open(out))

        rows = list(csv.reader(open(path, encoding="utf-8-sig")))[1:]
        good = [r for r in rows if r[0].strip().isdigit() and int(r[0]) > 0]
        best = {}
        for i, r in enumerate(good):
            k = (r[1], i)  # ISO timestamps sort as text
            if r[0] not in best or k > best[r[0]][0]:
                best[r[0]] = (k, r)
        kept = [r for _, r in best.values()]
        num = lambda s, lo, hi: int(s) if s.strip().lstrip("-").isdigit() and lo <= int(s) <= hi else None
        sat = lambda plan: [num(r[5], 1, 5) for r in kept if r[2].strip().lower() == plan and num(r[5], 1, 5)]
        b, p = sat("basic"), sat("premium")
        recs = [num(r[6], 0, 10) for r in kept if num(r[6], 0, 10) is not None]

        self.assertEqual(res["n_rows"], len(rows))
        self.assertEqual(res["n_valid"], len(kept))
        self.assertEqual(res["invalid_rows"] + res["duplicates_removed"] + res["n_valid"], res["n_rows"])
        self.assertAlmostEqual(res["mean_satisfaction"]["basic"], sum(b) / len(b))
        self.assertAlmostEqual(res["mean_satisfaction"]["premium"], sum(p) / len(p))
        nps = 100 * (sum(x >= 9 for x in recs) - sum(x <= 6 for x in recs)) / len(recs)
        self.assertAlmostEqual(res["nps"], nps)
        pv = res["premium_vs_basic"]
        self.assertTrue(pv["ci95"][0] < pv["diff"] < pv["ci95"][1])

        rng = random.Random(1)
        obs, pool, hits, n = abs(sum(p) / len(p) - sum(b) / len(b)), p + b, 0, 20000
        for _ in range(n):
            rng.shuffle(pool)
            pp, bb = pool[:len(p)], pool[len(p):]
            hits += abs(sum(pp) / len(pp) - sum(bb) / len(bb)) >= obs - 1e-12
        perm_p = (hits + 1) / (n + 1)
        self.assertLess(abs(perm_p - pv["p_value"]), 0.001)


if __name__ == "__main__":
    unittest.main()
