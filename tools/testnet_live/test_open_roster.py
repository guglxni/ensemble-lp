import unittest
from datetime import datetime, timezone

from tools.testnet_live.open_roster import (
    JUDGE_ACTIVATION_DEADLINE, JUDGE_CLOSE_CAP, JUDGE_COMMIT_DEADLINE, JUDGE_REVEAL_DEADLINE, MAX_COMMIT, ORDER,
    RESERVE_WEI, judge_config, utc, within_reserve,
)


class OpenRosterPlanTests(unittest.TestCase):
    def test_all_three_lanes_and_the_ethereum_reserve(self):
        self.assertEqual(ORDER, ("base-sepolia", "unichain-sepolia", "ethereum-sepolia"))
        self.assertEqual(RESERVE_WEI[11155111], 1_200_000_000_000_000_000)
        self.assertEqual(RESERVE_WEI[84532], 40_000_000_000_000_000)
        self.assertEqual(RESERVE_WEI[1301], RESERVE_WEI[84532])

    def test_judge_windows_cover_demo_day_inside_the_caps(self):
        opening = int(datetime(2026, 12, 4, 3, 0, tzinfo=timezone.utc).timestamp())
        config = judge_config(opening)
        self.assertEqual(config["commitDeadline"], JUDGE_COMMIT_DEADLINE)
        self.assertEqual(config["revealDeadline"], JUDGE_REVEAL_DEADLINE)
        self.assertEqual(config["activationDeadline"], JUDGE_ACTIVATION_DEADLINE)
        self.assertEqual(config["fixedCloseCap"], JUDGE_CLOSE_CAP)
        self.assertLess(config["commitDuration"], MAX_COMMIT)
        self.assertEqual(config["commitDeadlineUtc"], "2026-12-11 16:00:00 UTC")
        self.assertEqual(config["revealDeadlineUtc"], "2026-12-11 20:00:00 UTC")
        self.assertEqual(utc(JUDGE_CLOSE_CAP), "2026-12-12 06:00:00 UTC")
        self.assertLess(JUDGE_REVEAL_DEADLINE, JUDGE_ACTIVATION_DEADLINE)
        self.assertLessEqual(JUDGE_ACTIVATION_DEADLINE, JUDGE_CLOSE_CAP)

    def test_refuses_a_broadcast_that_would_spend_the_reserve(self):
        self.assertTrue(within_reserve(11155111, 2 * 10**18, 1_000_000_000))
        self.assertFalse(within_reserve(11155111, 1_200_000_000_000_000_000, 1))
        self.assertFalse(within_reserve(84532, 50_000_000_000_000_000, 10**9))

    def test_rejects_a_clock_past_the_commit_deadline(self):
        with self.assertRaises(ValueError):
            judge_config(JUDGE_COMMIT_DEADLINE)


if __name__ == "__main__":
    unittest.main()
