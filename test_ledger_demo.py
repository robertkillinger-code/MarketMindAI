import unittest
from dataclasses import replace

from ledger_demo import Forecast, audit


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.row = Forecast("ALFA", 0, 5, 5, 10250, 9830)
        self.closes = {("ALFA", 5): 9830}

    def test_target_day_counts(self):
        self.assertEqual(audit([self.row], self.closes, 5, {5: (1, 1)}), [])

    def test_future_close_is_ignored(self):
        pending = replace(self.row, actual=None)
        self.assertEqual(audit([pending], self.closes, 4, {5: (1, 0)}), [])
        flags = audit([self.row], self.closes, 4, {5: (1, 0)})
        self.assertEqual(flags[0][1], "premature settlement")

    def test_duplicate_does_not_inflate_totals(self):
        flags = audit([self.row] * 2, self.closes, 5, {5: (1, 1)})
        self.assertEqual([reason for _, reason in flags], ["duplicate forecast"])

    def test_unverified_results_are_excluded(self):
        for change, source, reason in [
            ({"actual": None}, self.closes, "overdue settlement"),
            ({"target": 6}, self.closes, "wrong target session"),
            ({"actual": 9831}, self.closes, "close mismatch"),
            ({}, {}, "missing reference close"),
        ]:
            with self.subTest(reason=reason):
                flags = audit([replace(self.row, **change)], source, 5, {5: (1, 0)})
                self.assertEqual([msg for _, msg in flags], [reason])

    def test_missing_and_extra_horizons(self):
        flags = audit([self.row], self.closes, 5, {60: (1, 1)})
        self.assertEqual([key for key, _ in flags], [5, 60])
