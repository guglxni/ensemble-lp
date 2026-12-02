import shutil
import subprocess
import unittest

from tools.testnet_live import lane, reactive_lane as rl

HOOK = "0x" + "11" * 20
RC = "0x" + "22" * 20
KEY = "0x" + "ab" * 32
CONFIG = "0x" + "cd" * 32


def pad(value: int) -> str:
    return f"{value:064x}"


def addr_topic(address: str) -> str:
    return "0x" + address.removeprefix("0x").rjust(64, "0")


class FundingTests(unittest.TestCase):
    def test_conversion_matches_documented_rate(self):
        self.assertEqual(rl.lreact_for_wei(5 * 10**16), 5 * 10**18)

    def test_default_amount_is_small_and_allowed(self):
        self.assertEqual(rl.check_funding_amount(rl.FUND_WEI), rl.FUND_WEI)
        self.assertLessEqual(rl.FUND_WEI, rl.FUND_CAP_WEI)
        self.assertLess(rl.FUND_CAP_WEI, rl.FAUCET_DOC_MAX_WEI)

    def test_rejects_zero_negative_and_over_cap(self):
        for bad in (0, -1, rl.FUND_CAP_WEI + 1, 5 * 10**18, 6 * 10**18):
            with self.assertRaises(lane.LaneError):
                rl.check_funding_amount(bad)

    def test_rejects_non_integers(self):
        with self.assertRaises(lane.LaneError):
            rl.check_funding_amount(0.05)  # type: ignore[arg-type]


class ConstructorArgumentTests(unittest.TestCase):
    def test_rc_tuple_follows_reactive_lane_config_field_order(self):
        arg = rl.rc_constructor_arg(destination_chain_id=11155111, hook=HOOK, pool_id=KEY, epoch=2, config_hash=CONFIG)
        self.assertEqual(arg, f"(11155111,{HOOK},{KEY},2,{CONFIG},{rl.MAX_REQUESTS})")

    def test_adapter_tuple_follows_adapter_lane_config_field_order(self):
        arg = rl.adapter_constructor_arg(destination_chain_id=11155111, callback_proxy="0x" + "33" * 20, reactive=RC, hook=HOOK,
                                         pool_id=KEY, epoch=2, config_hash=CONFIG)
        self.assertEqual(arg, f"(11155111,{'0x' + '33' * 20},{RC},{HOOK},{KEY},2,{CONFIG})")

    def test_request_budget_is_bounded(self):
        self.assertTrue(0 < rl.MAX_REQUESTS <= 50)


class FrozenConstantTests(unittest.TestCase):
    def test_callback_constants_match_frozen_spec(self):
        self.assertEqual(rl.KEEP_EPOCH_SIGNATURE, "keepEpoch(address,address,uint64,bytes32,bytes32)")
        self.assertEqual(rl.KEEP_EPOCH_SELECTOR, "0xeecbeb07")
        self.assertEqual(rl.CALLBACK_GAS_LIMIT, 600000)
        self.assertEqual(rl.LASNA["chainId"], 5318007)
        self.assertEqual(rl.LASNA["system"], "0x8888888888888888888888888888888888888888")
        self.assertEqual(rl.LASNA["cron100Topic0"], "0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70")

    def test_reference_lane_uses_first_party_documented_addresses(self):
        info = rl.REACTIVE_LANES["ethereum-sepolia"]
        self.assertEqual(info["callbackProxy"], "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4")
        self.assertEqual(info["faucet"], "0x9b9BB25f1A81078C544C829c5EB7822d747Cf434")
        self.assertEqual(lane.LANES["ethereum-sepolia"]["chainId"], 11155111)
        self.assertIn("https://dev.reactive.network/reactive-mainnet", info["docs"])

    @unittest.skipUnless(shutil.which("cast"), "cast not installed")
    def test_selector_and_event_topics_match_cast(self):
        def cast(*args: str) -> str:
            return subprocess.run(["cast", *args], capture_output=True, text=True, check=True).stdout.strip()

        self.assertEqual(cast("sig", rl.KEEP_EPOCH_SIGNATURE), rl.KEEP_EPOCH_SELECTOR)
        self.assertEqual(cast("sig-event", "EpochKeepApplied(bytes32,address,uint64,uint8,uint8,uint8,bytes32)"), rl.TOPIC_APPLIED)
        self.assertEqual(cast("sig-event", "EpochKeepIgnored(bytes32,address,uint64,uint8,uint8)"), rl.TOPIC_IGNORED)
        self.assertEqual(
            cast("sig-event", "EpochCallbackRequested(bytes32,address,address,uint64,bytes32,uint256,uint256,uint256,uint256,uint256,uint64,uint256)"),
            rl.TOPIC_CALLBACK_REQUESTED,
        )


class CodeHashTests(unittest.TestCase):
    def test_code_hash_of_known_bytes(self):
        self.assertEqual(rl.code_sha256("0x"), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(rl.code_sha256("00"), rl.code_sha256("0x00"))


class AdapterLogDecodingTests(unittest.TestCase):
    base = {"transactionHash": "0x" + "99" * 32, "blockNumber": "0x10", "logIndex": "0x2"}

    def log(self, topic0: str, data: str) -> dict:
        return {**self.base, "topics": [topic0, KEY, addr_topic(HOOK), "0x" + pad(2)], "data": "0x" + data}

    def test_decodes_applied_close(self):
        data = pad(1) + pad(3) + pad(4) + CONFIG.removeprefix("0x")
        decoded = rl.decode_adapter_log(self.log(rl.TOPIC_APPLIED, data))
        self.assertEqual(decoded["event"], "EpochKeepApplied")
        self.assertEqual(decoded["action"], "REQUEST_CLOSE")
        self.assertEqual((decoded["priorPhase"], decoded["resultingPhase"]), ("ACTIVE", "CLOSING"))
        self.assertEqual(decoded["requestKey"], KEY)
        self.assertEqual(decoded["epoch"], 2)
        self.assertEqual(decoded["blockNumber"], 16)
        self.assertEqual(decoded["expectedConfigHash"], CONFIG)

    def test_decodes_applied_finalize(self):
        data = pad(2) + pad(4) + pad(5) + CONFIG.removeprefix("0x")
        decoded = rl.decode_adapter_log(self.log(rl.TOPIC_APPLIED, data))
        self.assertEqual(decoded["action"], "FINALIZE_MANUAL")
        self.assertEqual((decoded["priorPhase"], decoded["resultingPhase"]), ("CLOSING", "FINALIZED"))

    def test_decodes_ignored_outcomes(self):
        for code, name in rl.OUTCOMES.items():
            decoded = rl.decode_adapter_log(self.log(rl.TOPIC_IGNORED, pad(code) + pad(3)))
            self.assertEqual(decoded["outcome"], name)
            self.assertEqual(decoded["observedPhase"], "ACTIVE")

    def test_rejects_unknown_topic_and_malformed_shapes(self):
        self.assertIsNone(rl.decode_adapter_log(self.log("0x" + "00" * 32, pad(1) + pad(3))))
        self.assertIsNone(rl.decode_adapter_log({**self.base, "topics": [rl.TOPIC_IGNORED], "data": "0x"}))
        self.assertIsNone(rl.decode_adapter_log(self.log(rl.TOPIC_APPLIED, pad(1))))
        self.assertIsNone(rl.decode_adapter_log(self.log(rl.TOPIC_IGNORED, pad(1))))


class CallbackRequestedDecodingTests(unittest.TestCase):
    def test_decodes_rc_event(self):
        words = [2, int(CONFIG, 16), 11155111, 9800000, int("0x" + "ee" * 32, 16), int("0x" + "ff" * 32, 16), 7, 19]
        log = {
            "topics": [rl.TOPIC_CALLBACK_REQUESTED, KEY, addr_topic(RC), addr_topic(HOOK)],
            "data": "0x" + "".join(pad(word) for word in words),
            "transactionHash": "0x" + "88" * 32,
            "blockNumber": "0x95",
        }
        decoded = rl.decode_callback_requested(log)
        self.assertEqual(decoded["callback"], RC)
        self.assertEqual(decoded["hook"], HOOK)
        self.assertEqual(decoded["destinationChainId"], 11155111)
        self.assertEqual(decoded["remainingRequests"], 19)
        self.assertEqual(decoded["cronLogIndex"], 7)
        self.assertEqual(decoded["cronBlockHash"], "0x" + "ee" * 32)

    def test_rejects_wrong_shape(self):
        self.assertIsNone(rl.decode_callback_requested({"topics": [rl.TOPIC_APPLIED], "data": "0x"}))


class ClassWiringTests(unittest.TestCase):
    def test_runner_stages_its_own_script_and_keeps_base_lane_defaults(self):
        self.assertEqual(rl.ReactiveRun.script_target, "script/ReactiveTestnet.s.sol:ReactiveTestnet")
        self.assertEqual(rl.ReactiveRun.script_file, "ReactiveTestnet.s.sol")
        self.assertEqual(lane.Lane.script_target, "script/TestnetDemo.s.sol:TestnetDemo")
        self.assertEqual(lane.Lane.script_file, "TestnetDemo.s.sol")


if __name__ == "__main__":
    unittest.main()
