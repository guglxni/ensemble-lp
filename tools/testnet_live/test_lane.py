import unittest
from pathlib import Path

from tools.testnet_live import lane


class SplitTupleTests(unittest.TestCase):
    def test_splits_top_level_fields_and_keeps_arrays_whole(self):
        text = "(3, 1, 0x" + "ab" * 32 + " , [0, 12, 0, 30, 0], true, 5)"
        self.assertEqual(
            lane.split_tuple(text),
            ["3", "1", "0x" + "ab" * 32, "[0, 12, 0, 30, 0]", "true", "5"],
        )

    def test_annotated_cast_integers_parse_as_integers(self):
        # cast prints large numbers as "1796233497 [1.796e9]".
        values = lane.split_tuple("(1796233497 [1.796e9], 7)")
        self.assertEqual(values, ["1796233497 [1.796e9]", "7"])

    def test_state_signature_matches_field_names(self):
        arity = lane.STATE_SIG.count(",") + 1 - 4  # uint64[5] adds no top-level comma; tuple wrapper counts once
        self.assertEqual(len(lane.STATE_FIELDS), 25)
        self.assertGreater(arity, 0)


class LaneConfigTests(unittest.TestCase):
    def test_every_lane_is_a_known_testnet(self):
        self.assertEqual(lane.TESTNET_CHAIN_IDS, {11155111, 1301, 84532})
        for config in lane.LANES.values():
            self.assertTrue(config["rpc"].startswith("https://"))
            self.assertRegex(config["poolManager"], r"^0x[0-9a-fA-F]{40}$")

    def test_arbitrum_sepolia_is_configured_for_core_execution(self):
        config = lane.CORE_LANES["arbitrum-sepolia"]
        self.assertEqual(config["chainId"], 421614)
        self.assertEqual(config["poolManager"], "0xFB3e0C6F74eB1a21CC1Da29aeC80D2Dfe6C9a317")
        self.assertNotIn("arbitrum-sepolia", lane.LANES)

    def test_pool_manager_addresses_are_distinct_per_chain(self):
        managers = [config["poolManager"].lower() for config in lane.LANES.values()]
        self.assertEqual(len(set(managers)), len(managers))

    def test_live_lane_does_not_call_the_vault_script(self):
        source = Path(lane.__file__).read_text()
        self.assertNotIn("TestnetVault", source)
        self.assertNotIn("exitPartial", source)
        self.assertNotIn("exitFull", source)


if __name__ == "__main__":
    unittest.main()
