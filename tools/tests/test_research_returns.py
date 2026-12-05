from decimal import Decimal
import unittest

from tools.research_returns import pool_markout, time_weighted_return


class ResearchReturnsTests(unittest.TestCase):
    def test_external_cash_flow_is_removed_from_return(self):
        windows = [
            {"start": 1, "end": 2, "postFlowNav": "100", "preFlowNav": "110"},
            {"start": 2, "end": 3, "postFlowNav": "160", "preFlowNav": "152"},
        ]
        self.assertEqual(time_weighted_return(windows), Decimal("0.045"))
        windows[1]["preFlowNav"] = None
        self.assertIsNone(time_weighted_return(windows))

    def test_markout_uses_atomic_scales_and_pool_direction(self):
        self.assertEqual(pool_markout(["2000000", "-1000000000000000000"], [6, 18], ["3", "8"]), 2)
        self.assertEqual(pool_markout(["-1000000", "2000000000000000000"], [6, 18], ["10", "4"]), 2)
        self.assertIsNone(pool_markout(["2000000", "-1000000000000000000"], [6, 18], ["3", None]))
