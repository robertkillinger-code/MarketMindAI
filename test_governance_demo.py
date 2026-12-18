import unittest
from governance_demo import SHADOW, DRIFT, decision

class GovernanceDemo(unittest.TestCase):
    def test_qualified(self):
        self.assertEqual(decision(SHADOW, 150, 3, .049, verified=True), "PROMOTE")

    def test_reject_weak_evidence(self):
        for data, n, gain, p in [(SHADOW[:29], 150, 3, .01), (SHADOW, 149, 3, .01),
                                 (SHADOW, 150, 2, .01), (SHADOW, 150, 3, .05),
                                 ([(.01, .005, .009)] * 30, 150, 3, .01)]:
            self.assertEqual(decision(data, n, gain, p, verified=True), "HOLD")

    def test_rollback(self):
        for rows, verified in [(DRIFT, True), (SHADOW, False), ([(0, 0, 0)] * 5, True)]:
            self.assertEqual(decision(rows, 160, 4, .01, verified=verified, live=True), "ROLL BACK")

    def test_retain(self):
        self.assertEqual(decision(SHADOW, 160, 4, .01, verified=True, live=True), "RETAIN")
