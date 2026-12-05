import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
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


class ArchivedEpochRecoveryTests(unittest.TestCase):
    def test_finishes_expired_commit_with_normal_epoch_transitions(self):
        runner = object.__new__(rl.ReactiveRun)
        runner.state = {"reactive": {}, "env": {"LIVE_HOOK": HOOK}}
        runner.rpc = mock.Mock()
        runner.rpc.timestamp.return_value = 100
        runner.save = mock.Mock()
        runner.log = mock.Mock()
        runner.send = mock.Mock()
        state = {
            "phase": 1, "epoch": 4, "configHash": CONFIG, "revealDeadline": 90,
            "fixedCloseCap": 100, "observationInitialized": "false",
        }
        final = {**state, "phase": 5, "finalizeReason": "1"}
        runner.wait_state = mock.Mock(side_effect=[{**state, "phase": 2}, final])
        self.assertEqual(runner.retire_expired_commit(state), final)
        self.assertEqual(runner.send.call_args_list, [
            mock.call("retire-expired-begin-reveal", HOOK, "beginReveal()"),
            mock.call("retire-expired-lock-cohort", HOOK, "lockCohort()"),
        ])

        runner.send.reset_mock()
        with self.assertRaisesRegex(lane.LaneError, "fully expired"):
            runner.retire_expired_commit({**state, "fixedCloseCap": 101})
        runner.send.assert_not_called()

    def test_new_run_uses_the_tracked_finalized_ethereum_hook(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = rl.ReactiveRun(
                "ethereum-sepolia", live=True, url="https://example.test", lasna_url=None,
                wallets=mock.Mock(), output=Path(directory),
            )
            runner.load_lane_environment()
            self.assertEqual(runner.state["env"]["LIVE_HOOK"], "0xD519E52279248fa5D1e64B9201535C295fBB8040")
            runner.state["env"]["LIVE_HOOK"] = HOOK
            with self.assertRaisesRegex(lane.LaneError, "different hook"):
                runner.load_lane_environment()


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
        self.assertEqual(rl.CALLBACK_GAS_LIMIT, 2_550_000)  # raised from 600000 by the 2026-12-03 gas decision
        self.assertEqual(rl.LASNA["chainId"], 5318007)
        self.assertEqual(rl.LASNA["system"], "0x8888888888888888888888888888888888888888")
        self.assertEqual(rl.LASNA["cron100Topic0"], "0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70")

    def test_reference_lane_uses_first_party_documented_addresses(self):
        info = rl.REACTIVE_LANES["ethereum-sepolia"]
        self.assertEqual(info["callbackProxy"], "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4")
        self.assertEqual(info["faucet"], "0x9b9BB25f1A81078C544C829c5EB7822d747Cf434")
        self.assertEqual(lane.LANES["ethereum-sepolia"]["chainId"], 11155111)
        self.assertIn("https://dev.reactive.network/reactive-mainnet", info["docs"])

    def test_each_destination_proxy_is_the_published_testnet_address(self):
        expected = {
            "ethereum-sepolia": "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4",
            "base-sepolia": "0x476F44b11F5C942c58f4c8E3d0300E5710743585",
            "unichain-sepolia": "0x775c9B990ADe401060B78D0e98684eEf8d2466C1",
        }
        self.assertEqual(set(rl.REACTIVE_LANES), set(expected))
        for name, proxy in expected.items():
            info = rl.REACTIVE_LANES[name]
            self.assertEqual(info["callbackProxy"], proxy)
            self.assertEqual(info["callbackProxyRuntimeSha256"], rl.PROXY_RUNTIME_SHA256)
            self.assertEqual(lane.LANES[name]["chainId"] in (11155111, 84532, 1301), True)
        self.assertNotIn("faucet", rl.REACTIVE_LANES["unichain-sepolia"])
        # This constructor takes one destination. The network allows several callbacks; this source requests one.
        eth = rl.rc_constructor_arg(destination_chain_id=11155111, hook=HOOK, pool_id=KEY, epoch=2, config_hash=CONFIG)
        base = rl.rc_constructor_arg(destination_chain_id=84532, hook=HOOK, pool_id=KEY, epoch=2, config_hash=CONFIG)
        self.assertNotEqual(eth, base)
        self.assertTrue(eth.startswith("(11155111,"))
        self.assertTrue(base.startswith("(84532,"))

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
    def test_requirement_is_the_live_proxy_path_minimum_plus_margin(self):
        self.assertEqual(rl.LIVE_PROXY_PATH_MIN_GAS, 2_003_515)
        self.assertEqual(rl.required_callback_gas(), -(-rl.LIVE_PROXY_PATH_MIN_GAS * (100 + rl.GAS_MARGIN_PERCENT) // 100))
        self.assertEqual(rl.required_callback_gas(), 2_504_394)
        self.assertGreaterEqual(rl.GAS_MARGIN_PERCENT, 25)

    def test_configured_limit_passes_and_both_earlier_limits_are_rejected(self):
        rl.check_callback_gas(rl.CALLBACK_GAS_LIMIT)
        self.assertGreaterEqual(rl.CALLBACK_GAS_LIMIT, rl.required_callback_gas())
        self.assertLessEqual(rl.CALLBACK_GAS_LIMIT * 100, rl.LIVE_PROXY_PATH_MIN_GAS * 130)  # at most 30% over the measurement
        for earlier in (600_000, 2_500_000):  # the frozen limit, and the first raise (24.8% margin)
            with self.assertRaises(lane.LaneError):
                rl.check_callback_gas(earlier)

    def test_bounds_are_enforced(self):
        for bad in (0, 99_999, rl.required_callback_gas() - 1, 16_777_217, 10**9):
            with self.assertRaises(lane.LaneError):
                rl.check_callback_gas(bad)

    def test_summary_parameters_keep_the_gas_limit_of_each_run(self):
        self.assertEqual(rl.LEGACY_PARAMETERS["callbackGasLimit"], 600000)



OBSERVED_DELIVERY_INPUT = (
    "0x8d1f0fa100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000040000000000000000000000000000000000000000000000000000000000000018000000000000000000000000000000000000000000000000000000000000000200000000000000000000000000000000000000000000000000000000000aa36a70000000000000000000000009c282ce8f2933b0ed10c8ee4a3dc00725fcb2e5e00000000000000000000000000000000000000000000000000000000000927c0000000000000000000000000000000000000000000000000000000000000008000000000000000000000000000000000000000000000000000000000000000a4eecbeb070000000000000000000000009b5e9c365f74fea300e759f617f8e9d785bdd591000000000000000000000000d519e52279248fa5d1e64b9201535c295fbb80400000000000000000000000000000000000000000000000000000000000000003d56adf5241c62ca94e56582caa5f9e34e17e3b5f2bd065c6d4c2bf8e39172dc83a146fc4a708ce6ee4c0b161b6243711ba15c9c75e2af44d5741b138ca8e301e00000000000000000000000000000000000000000000000000000000"
)  # calldata of the real run-02 delivery tx 0x019ce74fdc48327b120e9de1a8e3387eaa4c0a0c259b7a9320ff97260ba0a02f


class GasProbeSupportTests(unittest.TestCase):
    def test_merged_parameters_keep_legacy_values_for_runs_that_recorded_none(self):
        self.assertEqual(rl.merged_parameters(None)["callbackGasLimit"], 600000)
        self.assertEqual(rl.merged_parameters({"rcReserveWei": 1})["callbackGasLimit"], 600000)  # run 02 recorded reserves only
        self.assertEqual(rl.merged_parameters({"rcReserveWei": 1})["rcReserveWei"], 1)

    def test_a_run_that_records_the_new_limit_reports_it(self):
        recorded = {"rcReserveWei": rl.RC_RESERVE_WEI, "adapterReserveWei": rl.ADAPTER_RESERVE_WEI, "callbackGasLimit": rl.CALLBACK_GAS_LIMIT}
        self.assertEqual(rl.merged_parameters(recorded)["callbackGasLimit"], 2_550_000)

    def test_preflight_refuses_an_rc_whose_gas_limit_is_below_the_requirement(self):
        runner = object.__new__(rl.ReactiveRun)
        runner.preflight = lambda: None  # type: ignore[method-assign]
        with mock.patch.object(rl, "CALLBACK_GAS_LIMIT", 600000), self.assertRaises(lane.LaneError):
            runner.keeper_preflight()

    def test_gate_accepts_the_requirement_and_the_destination_cap_but_nothing_above(self):
        rl.check_callback_gas(rl.required_callback_gas())
        rl.check_callback_gas(rl.DESTINATION_TX_GAS_CAP)
        with self.assertRaises(lane.LaneError):
            rl.check_callback_gas(rl.DESTINATION_TX_GAS_CAP + 1)

    def test_python_and_solidity_agree_on_the_callback_gas_limit(self):
        source = (lane.ROOT / "protocol" / "src" / "reactive" / "interfaces" / "IOmniReactiveMinimal.sol").read_text()
        match = __import__("re").search(r"uint64 constant CALLBACK_GAS_LIMIT = ([0-9_]+);", source)
        self.assertIsNotNone(match)
        self.assertEqual(int(match.group(1).replace("_", "")), rl.CALLBACK_GAS_LIMIT)

    def test_reserves_keep_the_reviewed_sizes(self):
        self.assertEqual(rl.ADAPTER_RESERVE_WEI, 5 * 10**15)
        self.assertEqual(rl.RC_RESERVE_WEI, 5 * 10**17)

    @unittest.skipUnless(shutil.which("cast"), "cast not installed")
    def test_delivery_calldata_reproduces_the_real_validator_transaction_byte_for_byte(self):
        words = [OBSERVED_DELIVERY_INPUT[10 + i * 64: 10 + (i + 1) * 64] for i in range((len(OBSERVED_DELIVERY_INPUT) - 10) // 64)]
        payload = "0x" + "".join(words[9:])[: 0xA4 * 2]
        rebuilt = rl.delivery_calldata(chain_id=11155111, recipient="0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e",
                                       gas_limit=600000, payload=payload)
        self.assertEqual(rebuilt, OBSERVED_DELIVERY_INPUT)

    def test_probe_limits_bracket_the_measured_threshold_and_the_configured_limit(self):
        self.assertIn(rl.CALLBACK_GAS_LIMIT, rl.GAS_PROBE_LIMITS)
        self.assertIn(600_000, rl.GAS_PROBE_LIMITS)
        self.assertTrue(any(limit < rl.LIVE_PROXY_PATH_MIN_GAS for limit in rl.GAS_PROBE_LIMITS))
        self.assertTrue(any(limit >= rl.LIVE_PROXY_PATH_MIN_GAS for limit in rl.GAS_PROBE_LIMITS))
        self.assertEqual(rl.REACTIVE_CALLBACK_SIGNER.lower(), "0xf9f61c1d3325e2d4abb55dd9e0db84f7a0d914b0")


def word_hex(value: int) -> str:
    return f"{value:064x}"


class SimulatedCallClassificationTests(unittest.TestCase):
    def call(self, topic0=None, words=(), status="0x1"):
        logs = [] if topic0 is None else [{"topics": [topic0, KEY, addr_topic(HOOK), "0x" + word_hex(3)], "data": "0x" + "".join(word_hex(w) for w in words)}]
        return {"status": status, "logs": logs}

    def test_finalize_close_ignored_failure_revert_and_nothing(self):
        self.assertEqual(rl.classify_simulated_call(self.call(rl.TOPIC_APPLIED, (2, 4, 5, 0))), "APPLIED_FINALIZE_MANUAL")
        self.assertEqual(rl.classify_simulated_call(self.call(rl.TOPIC_APPLIED, (1, 3, 4, 0))), "APPLIED_REQUEST_CLOSE")
        self.assertEqual(rl.classify_simulated_call(self.call(rl.TOPIC_IGNORED, (1, 4))), "IGNORED_NOT_DUE")
        self.assertEqual(rl.classify_simulated_call(self.call(rl.TOPIC_IGNORED, (3, 5))), "IGNORED_ALREADY_SATISFIED")
        self.assertEqual(rl.classify_simulated_call({"status": "0x1", "logs": [{"topics": [rl.TOPIC_CALLBACK_FAILURE, KEY], "data": "0x"}]}), "CALLBACK_FAILURE")
        self.assertEqual(rl.classify_simulated_call(self.call(status="0x0")), "REVERT")
        self.assertEqual(rl.classify_simulated_call(self.call()), "NO_LOG")

    def test_a_proxy_failure_log_wins_over_an_applied_log_and_status_alone_is_never_success(self):
        call = {"status": "0x1", "logs": [{"topics": [rl.TOPIC_APPLIED, KEY, KEY, KEY], "data": "0x" + word_hex(2) * 4},
                                          {"topics": [rl.TOPIC_CALLBACK_FAILURE, KEY], "data": "0x"}]}
        self.assertEqual(rl.classify_simulated_call(call), "CALLBACK_FAILURE")
        self.assertNotEqual(rl.classify_simulated_call(self.call()), "APPLIED_FINALIZE_MANUAL")  # status 0x1, no log


class BisectionTests(unittest.TestCase):
    def test_finds_the_threshold_within_the_resolution_and_records_every_step(self):
        result = rl.bisect_threshold(lambda limit: limit >= 1_737_000, 1_500_000, 2_000_000, resolution=1000)
        self.assertLessEqual(result["minimumPassing"] - 1_737_000, 1000)
        self.assertGreaterEqual(result["minimumPassing"], 1_737_000)
        self.assertTrue(result["verified"])
        self.assertEqual(len(result["steps"]), len({step["gasLimit"] for step in result["steps"]}))

    def test_a_non_monotone_probe_is_flagged_by_the_final_bracket_verification_and_never_crashes(self):
        flaky = lambda limit: limit % 2000 == 0  # passes only on some limits, so the bracket cannot verify  # noqa: E731
        result = rl.bisect_threshold(flaky, 1, 1_000_001, resolution=1000)
        self.assertFalse(result["verified"])
        self.assertGreater(len(result["steps"]), 0)

    def test_a_clean_threshold_verifies(self):
        self.assertTrue(rl.bisect_threshold(lambda limit: limit >= 5000, 0, 100_000, resolution=100)["verified"])

    def test_terminates_when_already_within_resolution_and_when_capped(self):
        self.assertEqual(rl.bisect_threshold(lambda limit: True, 100, 600, resolution=1000)["steps"], [])
        self.assertLessEqual(len(rl.bisect_threshold(lambda limit: False, 0, 10**12, resolution=1, max_steps=5)["steps"]), 5)


class ProxyOverheadAndJournalTests(unittest.TestCase):
    def test_proxy_overhead_is_checked_against_the_assumption(self):
        self.assertEqual(rl.check_proxy_overhead(150_000, 50_000), 200_000)
        with self.assertRaises(lane.LaneError):
            rl.check_proxy_overhead(150_000, 50_001)

    def runner(self):
        instance = object.__new__(rl.ReactiveRun)
        instance.state = {"reactive": {}}
        instance.save = lambda: None  # type: ignore[method-assign]
        instance.pending_nonce = lambda rpc: 7  # type: ignore[method-assign]
        return instance

    def test_intent_is_journaled_before_signing_and_a_leftover_blocks_the_next_attempt(self):
        runner = self.runner()
        runner.begin_inflight("fund-lasna", "lane", None)
        self.assertEqual(runner.reactive()["inflight"]["nonceBefore"], 7)
        with self.assertRaises(lane.LaneError) as caught:
            runner.begin_inflight("deploy-rc", "lasna", None)
        self.assertIn("--clear-inflight", str(caught.exception))

    def test_failures_proven_not_to_have_broadcast_release_the_intent_but_possible_broadcasts_keep_it(self):
        runner = self.runner()
        runner.begin_inflight("x", "lane", None)
        runner.end_inflight_unless_broadcast(lane.LaneError("execution reverted"))
        self.assertNotIn("inflight", runner.reactive())
        runner.begin_inflight("x", "lane", None)
        runner.end_inflight_unless_broadcast(lane.LaneError("x: the transaction may have been broadcast (nonce moved); NOT retrying."))
        self.assertIn("inflight", runner.reactive())


class CrossBindingAndFundingTests(unittest.TestCase):
    def runner(self, answers):
        instance = object.__new__(rl.ReactiveRun)
        instance.name = "ethereum-sepolia"
        instance.reactive_lane = rl.REACTIVE_LANES["ethereum-sepolia"]
        instance.lane = lane.LANES["ethereum-sepolia"]
        instance.state = {"env": {"LIVE_HOOK": HOOK}, "pool_id": KEY, "done": [], "reactive": {}}
        instance.lasna = mock.Mock(url="https://lasna.example")
        instance.view = lambda address, signature, *args, url=None: answers(address, signature)  # type: ignore[method-assign]
        instance.log = lambda message: None  # type: ignore[method-assign]
        return instance

    def good_answers(self, rc, adapter):
        proxy = rl.REACTIVE_LANES["ethereum-sepolia"]["callbackProxy"]
        table = {
            (rc, "callback()(address)"): adapter, (rc, "subscribed()(bool)"): "true", (rc, "HOOK()(address)"): HOOK,
            (rc, "POOL_ID()(bytes32)"): KEY, (rc, "EPOCH()(uint64)"): "4", (rc, "EXPECTED_CONFIG_HASH()(bytes32)"): CONFIG,
            (rc, "DESTINATION_CHAIN_ID()(uint256)"): "11155111",
            (adapter, "_CALLBACK_SENDER()(address)"): rc, (adapter, "_SERVICE_PROVIDER()(address)"): proxy, (adapter, "HOOK()(address)"): HOOK,
            (adapter, "POOL_ID()(bytes32)"): KEY, (adapter, "EPOCH()(uint64)"): "4", (adapter, "EXPECTED_CONFIG_HASH()(bytes32)"): CONFIG,
        }
        return table

    def test_matching_bindings_pass_and_any_single_mismatch_stops_before_funding(self):
        rc, adapter = RC, ADAPTER
        epoch = {"epoch": 4, "configHash": CONFIG}
        table = self.good_answers(rc, adapter)
        self.runner(lambda address, signature: table[(address, signature)]).assert_cross_binding(rc, adapter, epoch)
        for key in list(table):
            broken = dict(table)
            broken[key] = "0x" + "99" * 20 if "address" in key[1] else ("false" if "bool" in key[1] else "9")
            with self.subTest(field=key), self.assertRaises(lane.LaneError):
                self.runner(lambda address, signature, t=broken: t[(address, signature)]).assert_cross_binding(rc, adapter, epoch)

    def test_the_faucet_is_not_called_when_the_lasna_balance_already_covers_the_run(self):
        runner = self.runner(lambda address, signature: "")
        runner.wallets = mock.Mock()
        runner.wallets.address = lambda role: "0x" + "55" * 20
        runner.lasna.balance = lambda address: rl.MIN_REUSE_LREACT_WEI
        runner.save = lambda: None  # type: ignore[method-assign]
        runner.mark = lambda stage: runner.state["done"].append(stage)  # type: ignore[method-assign]
        runner.done = lambda stage: stage in runner.state["done"]  # type: ignore[method-assign]
        runner.send = mock.Mock(side_effect=AssertionError("faucet must not be called"))
        runner.fund_lasna()
        self.assertTrue(runner.state["reactive"]["funding"]["reused"])
        self.assertIn("fund-lasna", runner.state["done"])


class GasProbeWiringTests(unittest.TestCase):
    ADAPTER_MIN = 1_736_968

    class FakeRpc:
        """eth_simulateV1 stub: the adapter applies FINALIZE_MANUAL from a threshold; the proxy path from a higher one."""

        def __init__(self, adapter, proxy, adapter_min, proxy_min, finalizable=True):
            self.adapter, self.proxy = adapter, proxy
            self.adapter_min, self.proxy_min, self.finalizable = adapter_min, proxy_min, finalizable
            self.requests = []

        def call(self, method, params):
            assert method == "eth_simulateV1", method  # the probe must never use any other (e.g. sending) method
            call = params[0]["blockStateCalls"][0]["calls"][0]
            self.requests.append(call)
            limit = int(call["gas"], 16)
            applied = {"address": "0x" + "44" * 20, "topics": [rl.TOPIC_APPLIED, KEY, addr_topic(HOOK), "0x" + word_hex(4)],
                       "data": "0x" + "".join(word_hex(w) for w in (2, 4, 5, 0))}
            ignored = {"address": "0x" + "44" * 20, "topics": [rl.TOPIC_IGNORED, KEY, addr_topic(HOOK), "0x" + word_hex(4)],
                       "data": "0x" + word_hex(1) + word_hex(4)}
            failure = {"address": "0x" + "55" * 20, "topics": [rl.TOPIC_CALLBACK_FAILURE, KEY], "data": "0x"}
            if call["to"] == self.adapter:
                if not self.finalizable:
                    logs, status = [ignored], "0x1"
                elif limit >= self.adapter_min:
                    logs, status = [applied], "0x1"
                else:
                    logs, status = [], "0x0"
            else:
                logs, status = ([applied] if limit >= self.proxy_min else [failure]), "0x1"
            return [{"calls": [{"status": status, "gasUsed": hex(min(limit, 1_700_000)), "logs": logs}]}]

    def runner(self, directory, phases, **rpc_kwargs):
        adapter = "0x" + "44" * 20
        instance = object.__new__(rl.ReactiveRun)
        instance.name = "ethereum-sepolia"
        instance.reactive_lane = rl.REACTIVE_LANES["ethereum-sepolia"]
        instance.lane = lane.LANES["ethereum-sepolia"]
        instance.output = Path(directory)
        instance.url = "https://rpc.example"
        instance.state = {"env": {"LIVE_HOOK": HOOK}, "reactive": {"epoch": {"epoch": 4, "configHash": CONFIG},
                                                                     "keeper": {"adapter": {"address": adapter}, "rc": {"address": RC}}}}
        instance.rpc = self.FakeRpc(adapter, rl.REACTIVE_LANES["ethereum-sepolia"]["callbackProxy"], self.ADAPTER_MIN, rl.LIVE_PROXY_PATH_MIN_GAS, **rpc_kwargs)
        instance.expect_chain = lambda rpc, chain: None  # type: ignore[method-assign]
        instance.wait_until = lambda timestamp: None  # type: ignore[method-assign]
        sequence = iter(phases)
        instance.epoch_state = lambda: {"phase": next(sequence), "observationEndsAt": 1000}  # type: ignore[method-assign]
        return instance

    def probe(self, runner):
        fake_run = mock.Mock(return_value=mock.Mock(stdout="0xdeadbeef\n"))
        with mock.patch.object(rl, "run", fake_run), mock.patch.object(rl, "delivery_calldata", lambda **kwargs: "0xfeed"):
            return runner.gas_probe()

    def test_finalizable_closing_state_yields_a_valid_report_with_a_verified_bracket(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = self.runner(directory, phases=[4, 4])
            report = self.probe(runner)
            self.assertTrue(report["valid"])
            self.assertEqual(report["adapterCeilingAt3M"]["classification"], "APPLIED_FINALIZE_MANUAL")
            self.assertTrue(report["adapterLevelBisection"]["verified"])
            self.assertLess(report["adapterLevelBisection"]["minimumPassing"] - self.ADAPTER_MIN, 1000)
            by_limit = {row["callbackGasLimit"]: row["classification"] for row in report["proxyLevelSimulation"]}
            self.assertEqual(by_limit[600_000], "CALLBACK_FAILURE")
            self.assertEqual(by_limit[rl.CALLBACK_GAS_LIMIT], "APPLIED_FINALIZE_MANUAL")
            self.assertTrue((Path(directory) / "diagnosis-gas-probe.json").exists())
            # read-only: every request was a simulation call carrying the observed gas price
            self.assertTrue(all(call["gasPrice"] == hex(rl.SIMULATION_GAS_PRICE_WEI) for call in runner.rpc.requests))

    def test_a_finalize_tick_landing_during_the_probe_marks_it_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            report = self.probe(self.runner(directory, phases=[4, 5]))
            self.assertFalse(report["valid"])
            self.assertEqual(report["hookPhaseAfter"], "FINALIZED")

    def test_a_non_closing_hook_is_refused_before_any_simulation(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = self.runner(directory, phases=[3])
            with self.assertRaises(lane.LaneError):
                self.probe(runner)
            self.assertEqual(runner.rpc.requests, [])

    def test_a_non_finalizable_state_fails_the_3m_precondition(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(lane.LaneError) as caught:
                self.probe(self.runner(directory, phases=[4, 4], finalizable=False))
            self.assertIn("IGNORED_NOT_DUE", str(caught.exception))


class WiringTests(unittest.TestCase):
    def test_preflight_rereads_the_proxy_overhead_and_refuses_an_upgraded_proxy(self):
        def runner(extra):
            instance = object.__new__(rl.ReactiveRun)
            instance.reactive_lane = rl.REACTIVE_LANES["ethereum-sepolia"]
            instance.state = {"reactive": {}}
            instance.rpc = mock.Mock()
            instance.rpc.call = lambda method, params: "0x" + "00" if method == "eth_getCode" else None
            instance.preflight = lambda: None  # type: ignore[method-assign]
            instance.log = lambda message: None  # type: ignore[method-assign]
            return instance

        instance = runner(0)
        hashes = [instance.reactive_lane["faucetRuntimeSha256"], instance.reactive_lane["callbackProxyRuntimeSha256"]] * 2
        with mock.patch.object(rl, "code_sha256", side_effect=hashes):
            instance.rpc.call = lambda method, params: "0x6000"
            instance.view = lambda address, signature, *args, url=None: {"_extraGas()(uint256)": "150000", "_maxChargeGas()(uint256)": "50000",
                                                                         "_gasPriceCoeffPer1000()(uint256)": "1100"}.get(signature, "0x" + "00" * 20)
            instance.lasna = None
            instance.state["env"] = {"LIVE_HOOK": HOOK}
            instance.wallets = mock.Mock(address=lambda role: "0x" + "00" * 20)
            instance.keeper_preflight()
            self.assertEqual(instance.state["reactive"]["proxyParameters"], {"_extraGas": 150000, "_maxChargeGas": 50000, "_gasPriceCoeffPer1000": 1100})
            instance.view = lambda address, signature, *args, url=None: {"_extraGas()(uint256)": "250000", "_maxChargeGas()(uint256)": "50000",
                                                                         "_gasPriceCoeffPer1000()(uint256)": "1100"}.get(signature, "0x" + "00" * 20)
            with self.assertRaises(lane.LaneError):
                instance.keeper_preflight()

    def test_send_journals_the_intent_and_clears_it_only_after_success_or_a_proven_non_broadcast(self):
        instance = object.__new__(rl.ReactiveRun)
        instance.lasna = mock.Mock(url="https://lasna.example")
        instance.rpc = mock.Mock()
        instance.url = "https://rpc.example"
        instance.lane = lane.LANES["ethereum-sepolia"]
        instance.state = {"reactive": {}, "txs": [], "lasnaTxs": []}
        instance.wallets = mock.Mock(address=lambda role: "0x" + "55" * 20)
        instance.save = lambda: None  # type: ignore[method-assign]
        instance.log = lambda message: None  # type: ignore[method-assign]
        instance.expect_chain = lambda rpc, chain: None  # type: ignore[method-assign]
        instance.settle_nonce = lambda rpc, address: None  # type: ignore[method-assign]
        instance.pending_nonce = lambda rpc: 3  # type: ignore[method-assign]
        receipt = json.dumps({"status": "0x1", "transactionHash": "0x" + "ab" * 32, "gasUsed": "0x10"})
        instance.guarded_signing = lambda rpc, fn, label: receipt  # type: ignore[method-assign]
        instance.send("stage", "0x" + "11" * 20, "f()", chain="lane")
        self.assertNotIn("inflight", instance.reactive())
        instance.guarded_signing = lambda rpc, fn, label: (_ for _ in ()).throw(lane.LaneError("execution reverted"))  # type: ignore[method-assign]
        with self.assertRaises(lane.LaneError):
            instance.send("stage2", "0x" + "11" * 20, "f()", chain="lane")
        self.assertNotIn("inflight", instance.reactive())  # proven not broadcast
        instance.guarded_signing = lambda rpc, fn, label: (_ for _ in ()).throw(lane.LaneError("x: may have been broadcast (nonce moved); NOT retrying."))  # type: ignore[method-assign]
        with self.assertRaises(lane.LaneError):
            instance.send("stage3", "0x" + "11" * 20, "f()", chain="lane")
        self.assertIn("inflight", instance.reactive())  # possible broadcast keeps the entry
        with self.assertRaises(lane.LaneError):
            instance.send("stage4", "0x" + "11" * 20, "f()", chain="lane")  # and blocks the next send

    def test_the_warning_helper_names_the_unpaused_rc_and_stays_quiet_otherwise(self):
        import contextlib
        import io

        runner = mock.Mock()
        runner.state = {"reactive": {"keeper": {"rc": {"address": RC}}}}
        runner.done = lambda stage: False
        buffer = io.StringIO()
        with contextlib.redirect_stderr(buffer):
            rl._warn_if_subscribed(runner)
        self.assertIn(RC, buffer.getvalue())
        runner.done = lambda stage: stage == "pause-rc"
        buffer = io.StringIO()
        with contextlib.redirect_stderr(buffer):
            rl._warn_if_subscribed(runner)
            rl._warn_if_subscribed(None)
        self.assertEqual(buffer.getvalue(), "")

    def test_the_adapter_frame_measurement_is_below_the_proxy_path_requirement(self):
        self.assertLess(rl.LIVE_ADAPTER_FRAME_GAS, rl.LIVE_PROXY_PATH_MIN_GAS)


if __name__ == "__main__":
    unittest.main()
