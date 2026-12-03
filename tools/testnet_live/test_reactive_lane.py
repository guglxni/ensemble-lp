import shutil
import subprocess
import unittest
from unittest import mock

from tools.testnet_live import lane, reactive_lane as rl

HOOK = "0x" + "11" * 20
RC = "0x" + "22" * 20
ADAPTER = "0x" + "44" * 20
KEY = "0x" + "ab" * 32
TX_HASH = "0x" + "cc" * 32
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
        self.assertEqual(rl.CALLBACK_GAS_LIMIT, 2_500_000)  # raised from 600000 by the 2026-12-03 gas decision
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
        words = [2, int(CONFIG, 16), 11155111, 9800000, int("0x" + "ee" * 32, 16), int("0x" + "ff" * 32, 16), 7, 600000, 19]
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
        self.assertEqual(decoded["cronTxHash"], "0x" + "ff" * 32)
        self.assertEqual(decoded["gasLimit"], 600000)

    def test_rejects_wrong_shape(self):
        self.assertIsNone(rl.decode_callback_requested({"topics": [rl.TOPIC_APPLIED], "data": "0x"}))
        short = {"topics": [rl.TOPIC_CALLBACK_REQUESTED, KEY, addr_topic(RC), addr_topic(HOOK)], "data": "0x" + "00" * 32 * 8,
                 "transactionHash": TX_HASH, "blockNumber": "0x1"}
        self.assertIsNone(rl.decode_callback_requested(short))


class ClassWiringTests(unittest.TestCase):
    def test_runner_stages_its_own_script_and_keeps_base_lane_defaults(self):
        self.assertEqual(rl.ReactiveRun.script_target, "script/ReactiveTestnet.s.sol:ReactiveTestnet")
        self.assertEqual(rl.ReactiveRun.script_file, "ReactiveTestnet.s.sol")
        self.assertEqual(lane.Lane.script_target, "script/TestnetDemo.s.sol:TestnetDemo")
        self.assertEqual(lane.Lane.script_file, "TestnetDemo.s.sol")


class GuardedSigningTests(unittest.TestCase):
    """A signing failure after broadcast must never be retried (a retry would use the next nonce and send twice)."""

    def runner(self, nonces):
        instance = object.__new__(rl.ReactiveRun)
        instance.name = "ethereum-sepolia"
        instance.live = True
        iterator = iter(nonces)
        instance.pending_nonce = lambda rpc: next(iterator)  # type: ignore[method-assign]
        instance.log = lambda message: None  # type: ignore[method-assign]
        return instance

    def test_transient_error_with_unmoved_nonce_is_retried(self):
        calls = []

        def attempt():
            calls.append(1)
            if len(calls) == 1:
                raise lane.LaneError("HTTP 429 too many requests")
            return "ok"

        with mock.patch.object(rl.time, "sleep"):
            self.assertEqual(self.runner([5, 5, 5, 5]).guarded_signing(None, attempt, "t"), "ok")
        self.assertEqual(len(calls), 2)

    def test_moved_nonce_means_possible_broadcast_and_blocks_any_retry(self):
        calls = []

        def attempt():
            calls.append(1)
            raise lane.LaneError("429 while waiting for the receipt")

        with mock.patch.object(rl.time, "sleep"), self.assertRaises(lane.LaneError) as caught:
            self.runner([5, 6]).guarded_signing(None, attempt, "faucet")
        self.assertEqual(len(calls), 1)
        self.assertIn("NOT retrying", str(caught.exception))

    def test_deterministic_failures_are_not_retried(self):
        calls = []

        def attempt():
            calls.append(1)
            raise lane.LaneError("execution reverted: NotOwner")

        with mock.patch.object(rl.time, "sleep"), self.assertRaises(lane.LaneError):
            self.runner([5, 5]).guarded_signing(None, attempt, "t")
        self.assertEqual(len(calls), 1)

    def test_retries_are_bounded(self):
        calls = []

        def attempt():
            calls.append(1)
            raise lane.LaneError("block not found")

        with mock.patch.object(rl.time, "sleep"), self.assertRaises(lane.LaneError):
            self.runner([5] * 20).guarded_signing(None, attempt, "t", attempts=3)
        self.assertEqual(len(calls), 3)


class FundingConstantTests(unittest.TestCase):
    def test_reserves_are_small_and_within_their_caps(self):
        self.assertTrue(0 < rl.RC_RESERVE_WEI <= rl.RC_RESERVE_CAP_WEI)
        self.assertTrue(0 < rl.ADAPTER_RESERVE_WEI <= rl.ADAPTER_RESERVE_CAP_WEI)
        self.assertLess(rl.RC_RESERVE_CAP_WEI, 5 * 10**18)
        self.assertEqual(rl.LEGACY_PARAMETERS, {"rcReserveWei": 2 * 10**18, "adapterReserveWei": 5 * 10**15, "callbackGasLimit": 600000})

    def test_faucet_is_skipped_only_when_balance_covers_reserve_plus_gas(self):
        self.assertGreater(rl.MIN_REUSE_LREACT_WEI, rl.RC_RESERVE_WEI)


class CallbackFailureDecodingTests(unittest.TestCase):
    def log(self, payload: bytes, topics=None) -> dict:
        data = (32).to_bytes(32, "big") + len(payload).to_bytes(32, "big") + payload + b"\x00" * (-len(payload) % 32)
        return {"topics": topics or [rl.TOPIC_CALLBACK_FAILURE, addr_topic(ADAPTER)], "data": "0x" + data.hex(),
                "transactionHash": "0x" + "ee" * 32, "blockNumber": "0x10"}

    def payload(self, key: bytes = b"\x42" * 32) -> bytes:
        return (bytes.fromhex("eecbeb07") + b"\x00" * 12 + bytes.fromhex(RC.removeprefix("0x")) + b"\x00" * 12
                + bytes.fromhex(HOOK.removeprefix("0x")) + (2).to_bytes(32, "big") + bytes.fromhex(CONFIG.removeprefix("0x")) + key)

    def test_decodes_failure_and_extracts_request_key(self):
        decoded = rl.decode_callback_failure(self.log(self.payload()))
        self.assertEqual(decoded["recipient"], ADAPTER)
        self.assertEqual(decoded["requestKey"], "0x" + "42" * 32)
        self.assertEqual(decoded["injectedReactive"], RC)
        self.assertEqual(decoded["blockNumber"], 16)

    def test_rejects_wrong_selector_length_and_topic(self):
        wrong_selector = b"\x00\x00\x00\x00" + self.payload()[4:]
        self.assertIsNone(rl.decode_callback_failure(self.log(wrong_selector)))
        self.assertIsNone(rl.decode_callback_failure(self.log(self.payload()[:-1])))
        self.assertIsNone(rl.decode_callback_failure(self.log(self.payload(), topics=[rl.TOPIC_APPLIED, addr_topic(ADAPTER)])))
        self.assertIsNone(rl.decode_callback_failure({**self.log(self.payload()), "data": "0x00"}))

    def test_topic_matches_the_proxy_event_signature(self):
        if not shutil.which("cast"):
            self.skipTest("cast not installed")
        out = subprocess.run(["cast", "sig-event", "CallbackFailure(address,bytes)"], capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(out, rl.TOPIC_CALLBACK_FAILURE)


class CallbackGasGateTests(unittest.TestCase):
    def test_requirement_is_the_measured_worst_case_plus_margin(self):
        measured = rl.LIVE_FINALIZE_FRAME_GAS + rl.PROXY_RESERVED_GAS + rl.PROXY_INTRINSIC_GAS
        self.assertEqual(rl.required_callback_gas(), -(-measured * (100 + rl.GAS_MARGIN_PERCENT) // 100))
        self.assertGreaterEqual(rl.GAS_MARGIN_PERCENT, 25)

    def test_configured_limit_passes_and_the_old_limit_is_rejected(self):
        rl.check_callback_gas(rl.CALLBACK_GAS_LIMIT)
        self.assertGreaterEqual(rl.CALLBACK_GAS_LIMIT, rl.required_callback_gas())
        self.assertLess(rl.CALLBACK_GAS_LIMIT, 2_600_000)  # the smallest round value with the margin, not open-ended
        with self.assertRaises(lane.LaneError):
            rl.check_callback_gas(600000)

    def test_bounds_are_enforced(self):
        for bad in (0, 99_999, rl.required_callback_gas() - 1, 16_777_217, 10**9):
            with self.assertRaises(lane.LaneError):
                rl.check_callback_gas(bad)

    def test_summary_parameters_keep_the_gas_limit_of_each_run(self):
        self.assertEqual(rl.LEGACY_PARAMETERS["callbackGasLimit"], 600000)


if __name__ == "__main__":
    unittest.main()
