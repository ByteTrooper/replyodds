import unittest

from replyodds import stats


class TestWilson(unittest.TestCase):
    def test_zero_total(self):
        self.assertEqual(stats.wilson(0, 0), (0.0, 0.0, 0.0))

    def test_point_estimate_is_the_plain_rate(self):
        lo, hi, p = stats.wilson(34, 191)
        self.assertAlmostEqual(p, 34 / 191, places=6)

    def test_interval_brackets_the_point(self):
        lo, hi, p = stats.wilson(34, 191)
        self.assertLess(lo, p)
        self.assertGreater(hi, p)

    def test_small_sample_is_wide(self):
        lo, hi, _ = stats.wilson(2, 3)
        self.assertLess(lo, 0.3)
        self.assertGreater(hi, 0.9)

    def test_large_sample_is_narrow(self):
        lo, hi, _ = stats.wilson(500, 1000)
        self.assertGreater(hi - lo, 0.0)
        self.assertLess(hi - lo, 0.07)

    def test_interval_stays_in_range(self):
        for s, n in [(0, 5), (5, 5), (1, 1)]:
            lo, hi, _ = stats.wilson(s, n)
            self.assertGreaterEqual(lo, 0.0)
            self.assertLessEqual(hi, 1.0)


class TestFunnel(unittest.TestCase):
    def test_rates(self):
        f = stats.funnel({"applied": 100, "heard_back": 40, "moved_forward": 10, "rejected": 40})
        self.assertEqual(f["reply_rate"], 0.4)
        self.assertEqual(f["move_rate"], 0.1)
        self.assertEqual(f["ghost_rate"], 0.6)

    def test_silence_defaults_to_the_gap(self):
        f = stats.funnel({"applied": 10, "heard_back": 4})
        self.assertEqual(f["silence"], 6)

    def test_empty_funnel_does_not_divide_by_zero(self):
        f = stats.funnel({})
        self.assertEqual(f["applied"], 0)
        self.assertEqual(f["reply_rate"], 0.0)

    def test_confidence_labels(self):
        self.assertEqual(stats.confidence_label(5), "too small to trust")
        self.assertEqual(stats.confidence_label(12), "thin")
        self.assertEqual(stats.confidence_label(50), "fair")
        self.assertEqual(stats.confidence_label(500), "strong")


class TestRankAndOdds(unittest.TestCase):
    def test_percentile(self):
        self.assertEqual(stats.rank_percentile([10, 20, 30, 40], 35), 0.75)
        self.assertEqual(stats.rank_percentile([10, 20], 5), 0.0)
        self.assertIsNone(stats.rank_percentile([], 5))

    def test_odds_multiplies(self):
        self.assertAlmostEqual(stats.odds(0.5, 0.5), 0.25)


if __name__ == "__main__":
    unittest.main()
