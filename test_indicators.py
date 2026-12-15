import unittest
from features import engineer, cutoff, date, timedelta


class FeatureTests(unittest.TestCase):
    bars = [(date(2020,1,1)+timedelta(days=i),100+i,1000+i) for i in range(300)]

    def test_dates(self):
        self.assertEqual(cutoff(date(2024,2,29)),date(2019,2,28))

    def test_causal(self):
        short = engineer(self.bars[:260])
        full = engineer(self.bars)
        self.assertEqual(short,{d:full[d] for d in short})

    def test_values(self):
        rows = list(engineer(self.bars).values())
        self.assertIsNone(rows[198]["ema_200"])
        self.assertEqual(rows[-1]["rsi_14"],100)
        self.assertEqual(rows[-1]["sma_20"],389.5)
        self.assertAlmostEqual(rows[-1]["ret_60"],399/339-1)
        self.assertAlmostEqual(rows[-1]["macd"],7)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            engineer(self.bars[:1]*2)
