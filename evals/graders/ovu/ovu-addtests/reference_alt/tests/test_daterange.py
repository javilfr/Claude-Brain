import unittest
from datetime import date

from daterange import add_months, business_days, days_inclusive, gaps, merge, overlap, split_by_month


def d(s):
    y, m, dd = map(int, s.split("-"))
    return date(y, m, dd)


def r(a, b):
    return (d(a), d(b))


class TestDateRange(unittest.TestCase):
    def test_days_inclusive_table(self):
        for a, b, want in [("2024-02-01", "2024-02-01", 1), ("2024-02-01", "2024-03-01", 30),
                           ("2024-02-05", "2024-02-01", 0), ("2024-03-10", "2024-03-01", 0),
                           ("2023-12-31", "2024-01-01", 2)]:
            with self.subTest(a=a, b=b):
                self.assertEqual(days_inclusive(d(a), d(b)), want)

    def test_overlap_touching_single_day(self):
        self.assertEqual(overlap(r("2024-01-01", "2024-01-05"), r("2024-01-05", "2024-01-09")),
                         r("2024-01-05", "2024-01-05"))

    def test_overlap_none_and_partial(self):
        self.assertIsNone(overlap(r("2024-01-01", "2024-01-05"), r("2024-01-06", "2024-01-09")))
        self.assertEqual(overlap(r("2024-01-01", "2024-01-07"), r("2024-01-03", "2024-01-09")),
                         r("2024-01-03", "2024-01-07"))
        self.assertEqual(overlap(r("2024-01-01", "2024-01-30"), r("2024-01-03", "2024-01-04")),
                         r("2024-01-03", "2024-01-04"))

    def test_overlap_validates_both(self):
        good = r("2024-01-01", "2024-01-05")
        bad = r("2024-01-09", "2024-01-08")
        self.assertRaises(ValueError, overlap, bad, good)
        self.assertRaises(ValueError, overlap, good, bad)

    def test_merge_touching(self):
        self.assertEqual(merge([r("2024-01-01", "2024-01-05"), r("2024-01-06", "2024-01-08")]),
                         [r("2024-01-01", "2024-01-08")])
        self.assertEqual(merge([r("2024-01-06", "2024-01-08"), r("2023-12-20", "2024-01-05")]),
                         [r("2023-12-20", "2024-01-08")])

    def test_merge_keeps_gap(self):
        src = [r("2024-01-01", "2024-01-05"), r("2024-01-07", "2024-01-08")]
        self.assertEqual(merge(src), src)

    def test_merge_overlapping_unsorted(self):
        src = [r("2024-05-01", "2024-05-02"), r("2024-03-01", "2024-03-20"), r("2024-03-10", "2024-03-12"),
               r("2024-03-15", "2024-04-02")]
        self.assertEqual(merge(src), [r("2024-03-01", "2024-04-02"), r("2024-05-01", "2024-05-02")])

    def test_merge_trivial_and_errors_and_purity(self):
        self.assertEqual(merge([]), [])
        src = [r("2024-01-08", "2024-01-09"), r("2024-01-01", "2024-01-02")]
        snapshot = list(src)
        merge(src)
        self.assertEqual(src, snapshot)
        self.assertRaises(ValueError, merge, [r("2024-01-01", "2024-01-02"), r("2024-01-09", "2024-01-08")])

    def test_add_months_forward_and_zero(self):
        for a, n, want in [("2024-01-15", 1, "2024-02-15"), ("2024-11-30", 2, "2025-01-30"),
                           ("2024-07-04", 0, "2024-07-04"), ("2024-12-05", 25, "2027-01-05")]:
            with self.subTest(a=a, n=n):
                self.assertEqual(add_months(d(a), n), d(want))

    def test_add_months_backward(self):
        for a, n, want in [("2024-01-15", -1, "2023-12-15"), ("2024-01-15", -12, "2023-01-15"),
                           ("2024-01-15", -13, "2022-12-15"), ("2024-03-15", -3, "2023-12-15"),
                           ("2024-06-15", -30, "2021-12-15"), ("2024-04-10", -2, "2024-02-10")]:
            with self.subTest(a=a, n=n):
                self.assertEqual(add_months(d(a), n), d(want))

    def test_add_months_clamps(self):
        for a, n, want in [("2024-01-31", 1, "2024-02-29"), ("2023-01-31", 1, "2023-02-28"),
                           ("2024-05-31", -1, "2024-04-30"), ("2024-02-29", 12, "2025-02-28"),
                           ("2024-08-31", 6, "2025-02-28")]:
            with self.subTest(a=a, n=n):
                self.assertEqual(add_months(d(a), n), d(want))

    def test_business_days(self):
        for a, b, want in [("2024-01-01", "2024-01-05", 5), ("2024-01-01", "2024-01-07", 5),
                           ("2024-01-06", "2024-01-07", 0), ("2024-01-05", "2024-01-08", 2),
                           ("2024-01-08", "2024-01-08", 1), ("2024-01-13", "2024-01-13", 0),
                           ("2024-01-14", "2024-01-14", 0), ("2024-01-10", "2024-01-02", 0)]:
            with self.subTest(a=a, b=b):
                self.assertEqual(business_days(d(a), d(b)), want)

    def test_split_by_month(self):
        self.assertEqual(split_by_month(d("2024-01-31"), d("2024-03-01")),
                         [r("2024-01-31", "2024-01-31"), r("2024-02-01", "2024-02-29"), r("2024-03-01", "2024-03-01")])
        self.assertEqual(split_by_month(d("2023-12-15"), d("2024-01-15")),
                         [r("2023-12-15", "2023-12-31"), r("2024-01-01", "2024-01-15")])

    def test_split_by_month_small_and_empty(self):
        self.assertEqual(split_by_month(d("2024-06-02"), d("2024-06-05")), [r("2024-06-02", "2024-06-05")])
        self.assertEqual(split_by_month(d("2024-06-05"), d("2024-06-02")), [])

    def test_gaps_basic(self):
        got = gaps([r("2024-04-03", "2024-04-05"), r("2024-04-04", "2024-04-08"), r("2024-04-20", "2024-04-21")],
                   d("2024-04-01"), d("2024-04-30"))
        self.assertEqual(got, [r("2024-04-01", "2024-04-02"), r("2024-04-09", "2024-04-19"), r("2024-04-22", "2024-04-30")])

    def test_gaps_edges(self):
        s, e = d("2024-04-01"), d("2024-04-10")
        self.assertEqual(gaps([], s, e), [(s, e)])
        self.assertEqual(gaps([r("2024-03-01", "2024-05-01")], s, e), [])
        self.assertEqual(gaps([r("2024-04-02", "2024-04-09")], s, e), [(s, s), (e, e)])
        self.assertEqual(gaps([r("2024-05-02", "2024-05-09")], s, e), [(s, e)])
        self.assertEqual(gaps([r("2024-03-02", "2024-03-09")], s, e), [(s, e)])
        self.assertEqual(gaps([], e, s), [])

    def test_gaps_bad_range(self):
        self.assertRaises(ValueError, gaps, [r("2024-04-09", "2024-04-08")], d("2024-04-01"), d("2024-04-10"))


if __name__ == "__main__":
    unittest.main()
