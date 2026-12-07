import math
import unittest
from unittest.mock import Mock
from agents import Supervisor, sample, Evidence


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.team = Supervisor()

    def test_first_pass(self):
        result = self.team.run(sample("trend"))
        self.assertEqual(result["estimate"], 184)
        self.assertEqual(len(result["reviews"]), 1)
        self.assertEqual(result["reviews"][0]["windows"], 66)

    def test_retry_passes(self):
        result = self.team.run([100 + math.sin(i*math.tau/10) for i in range(80)])
        self.assertEqual(result["estimate"], 100)
        self.assertEqual(len(result["reviews"]), 2)

    def test_stop_after_retry(self):
        result = self.team.run(sample("flat"))
        self.assertEqual(result["decision"], "ABSTAIN")
        self.assertEqual(len(result["reviews"]), 2)
        self.assertIsNone(result["estimate"])
        self.assertNotIn("Experimental estimate", self.team.reporter.render(result))

    def test_validation_blocks_quant(self):
        self.team.quant.evaluate = Mock()
        with self.assertRaises(ValueError):
            self.team.run([1]*40 + [float("nan")])
        self.team.quant.evaluate.assert_not_called()

    def test_invalid_projection(self):
        for value in (0, -1, float("inf")):
            self.assertFalse(self.team.risk.decide(Evidence("trend", 66, 1, 2, value))[0])

    def test_no_future_input(self):
        seen = []
        self.team.quant.models = {"spy": lambda x: seen.append(tuple(x)) or x[-1]}
        self.team.quant.evaluate(list(range(30)), "spy")
        self.assertEqual(seen[:-1], [tuple(range(i, i+10)) for i in range(16)])

