import unittest
import marketmind as mm


class Workflow(unittest.TestCase):
    def test_abstain_on_tie(self):
        self.assertIsNone(mm.review([100]*30)["estimate"])

    def test_horizon(self):
        result = mm.review(list(range(1, 41)))
        self.assertEqual(result["estimate"], 45)
        self.assertEqual(result["flat_mae"], 5)
        self.assertEqual(result["trend_mae"], 0)

    def test_invalid(self):
        for bad in [0, -1, float("nan"), float("inf")]:
            with self.assertRaises(ValueError):
                mm.run([100]*30 + [bad])

    def test_short(self):
        with self.assertRaises(ValueError):
            mm.run([100]*29)
