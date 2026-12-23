import unittest
from datetime import timedelta

from envirotrace.aggregation import summarize
from envirotrace.model import Reading, Window, parse_timestamp


def at(minute):
    return parse_timestamp("2026-11-03T08:00:00Z") + timedelta(minutes=minute)


def sample(minute, value, quality="good"):
    return Reading(at(minute), value, quality)


def window(hold=45, coverage=0.8):
    return Window(at(0), at(60), timedelta(minutes=hold), coverage)


class AggregationTests(unittest.TestCase):
    def test_regular_sampling_is_unchanged(self):
        rows = [sample(0, 22), sample(15, 24), sample(30, 26), sample(45, 28)]
        result = summarize(rows, window())
        self.assertEqual(result.mean_c, 25)
        self.assertEqual(result.covered_seconds, 3600)
        self.assertEqual(result.status, "ok")

    def test_irregular_samples_are_weighted_by_seconds(self):
        rows = [sample(0, 20), sample(10, 30), sample(50, 25)]
        result = summarize(rows, window())
        self.assertAlmostEqual(result.mean_c, 27.5)
        self.assertEqual(result.coverage_ratio, 1)

    def test_reading_before_window_carries_forward(self):
        rows = [sample(-10, 20), sample(10, 30)]
        result = summarize(rows, window(hold=60))
        self.assertAlmostEqual(result.mean_c, (20 * 10 + 30 * 50) / 60)
        self.assertEqual(result.covered_seconds, 3600)

    def test_stale_readings_do_not_fill_gaps(self):
        rows = [sample(0, 20), sample(40, 30)]
        result = summarize(rows, window(hold=15, coverage=.5))
        self.assertEqual(result.mean_c, 25)
        self.assertEqual(result.covered_seconds, 1800)
        self.assertEqual(result.coverage_ratio, .5)

    def test_invalid_reading_interrupts_previous_hold(self):
        rows = [sample(0, 20), sample(10, 999, "invalid"), sample(40, 30)]
        result = summarize(rows, window(hold=60, coverage=.5))
        self.assertAlmostEqual(result.mean_c, (20 * 10 + 30 * 20) / 30)
        self.assertEqual(result.covered_seconds, 1800)

    def test_low_coverage_suppresses_mean(self):
        rows = [sample(10, 20)]
        result = summarize(rows, window(hold=10))
        self.assertIsNone(result.mean_c)
        self.assertEqual(result.status, "insufficient_coverage")
        self.assertAlmostEqual(result.coverage_ratio, 1 / 6)

    def test_end_is_exclusive_and_no_future_backfill(self):
        rows = [sample(50, 30), sample(60, 90)]
        result = summarize(rows, window(coverage=0))
        self.assertEqual(result.mean_c, 30)
        self.assertEqual(result.covered_seconds, 600)

    def test_empty_coverage_even_with_zero_threshold(self):
        result = summarize([], window(coverage=0))
        self.assertIsNone(result.mean_c)
        self.assertEqual(result.covered_seconds, 0)
        self.assertEqual(result.status, "insufficient_coverage")

    def test_expired_pre_window_is_not_carried(self):
        rows = [sample(-20, 100), sample(30, 24)]
        result = summarize(rows, window(hold=20, coverage=0))
        self.assertEqual(result.mean_c, 24)
        self.assertEqual(result.covered_seconds, 1200)
