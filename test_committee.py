import sqlite3
import unittest
from unittest.mock import patch

import committee as c
from dashboard import report


class Experiment(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_history_is_point_in_time(self):
        rows = c.simulate(self.db, ["offline"], 6)
        for r in rows:
            if r["arm"] == "blind":
                self.assertFalse(r["history"])
            for item in r["history"]:
                self.assertLessEqual(item["day"]+21, r["day"])
        self.assertEqual(rows[6]["history"][0]["day"], 20)

    def test_cache_and_pairs(self):
        rows = c.simulate(self.db, ["offline"], 5)
        with patch.object(c, "committee", side_effect=AssertionError):
            self.assertEqual(rows, c.simulate(self.db, ["offline"], 5))
        self.assertEqual(rows[0]["digest"], rows[1]["digest"])

    def test_concentration_and_escaping(self):
        def reply(model, role, data):
            return dict(reason="<script>", usd=10000, flags=[], hold=False)
        with patch.object(c, "ollama", reply):
            rows = c.simulate(self.db, ["A","B"], 2)
        self.assertTrue(all(r["invested"] == 0 for r in rows))
        self.assertNotIn("<script>", report(rows))
        self.assertEqual(rows[0]["digest"], rows[2]["digest"])

    def test_invalid_allocation(self):
        with patch.object(c, "ollama", return_value={"usd":-1}):
            with self.assertRaises(ValueError):
                c.committee(c.snapshot(20), [], "mock")

    def test_close_alignment(self):
        with patch.object(c, "price", lambda t, index: t):
            self.assertAlmostEqual(c.pnl(19, 500), 500)
