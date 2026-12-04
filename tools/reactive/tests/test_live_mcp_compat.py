"""Monitor compatibility with the REAL Reactive MCP responses and the real Lasna Cron100 log (captured 2026-12-02).

The fixtures are the retained raw MCP outputs under verification/reactive-mcp/lasna-testnet/, not hand-shaped dictionaries.
"""
import copy
import glob
import json
import unittest
from pathlib import Path

from tools.reactive.monitor import LASNA_CRON_EMITTER, Monitor, event_policy_finding
from tools.reactive.report import _validate_data
from tools.reactive.tests.test_monitor import FakeMCP, FakeRPC

ROOT = Path(__file__).resolve().parents[3]
CAPTURES = ROOT / "verification" / "reactive-mcp" / "lasna-testnet"
RC = "0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF"
DEPLOYER = "0x503906a0743D146cb0202b7De09e1218bd05285d"
CRON = "0x0000000000000000000000000000000000fffFfF"
CRON100 = "0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70"
BLOCK_TOPIC = "0x" + "0" * 58 + "959ad4"
EXPECTED = {"origin_chain_id": 5318007, "origin_contract": CRON, "topic0": CRON100,
            "topic1": "any", "topic2": "any", "topic3": "any"}


def capture(tool: str) -> dict:
    files = sorted(glob.glob(str(CAPTURES / f"*_{tool}_rc.json")))
    assert files, f"missing retained capture for {tool}"
    return json.loads(Path(files[0]).read_text())


def monitor(response) -> Monitor:
    return Monitor(FakeMCP(response), FakeRPC({}), mode="synthetic")


class LiveSubscriptionsTests(unittest.TestCase):
    def test_real_list_subscriptions_response_is_accepted_for_the_exact_cron_filter(self):
        result = monitor(capture("list_subscriptions")).subscriptions(RC, expected=EXPECTED)
        self.assertEqual(result["verdict"], "OK", result["findings"])
        self.assertEqual(result["data"]["diagnostic_verdict"], "OK_SUBSCRIPTIONS")
        (item,) = result["data"]["subscriptions"]
        self.assertTrue(item["active"])
        self.assertEqual(item["origin_chain_id"], 5318007)
        self.assertEqual(item["topics"], [CRON100, "any", "any", "any"])

    def test_deployer_check_is_not_claimed_when_the_mcp_does_not_report_it(self):
        result = monitor(capture("list_subscriptions")).subscriptions(RC, deployer=DEPLOYER, expected=EXPECTED)
        self.assertEqual(result["data"]["deployer_check"], "not-reported-by-mcp")
        self.assertIn("DEPLOYER_CHECK_NOT_REPORTED", {f["code"] for f in result["findings"]})
        self.assertEqual(result["verdict"], "WARN")

    def test_wrong_expected_filter_and_inactive_subscription_still_fail(self):
        wrong = dict(EXPECTED, topic0="0x" + "12" * 32)
        self.assertEqual(monitor(capture("list_subscriptions")).subscriptions(RC, expected=wrong)["verdict"], "FAIL")
        response = capture("list_subscriptions")
        response["data"]["subscriptions"][0]["active"] = False
        result = monitor(response).subscriptions(RC, expected=EXPECTED)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("SUBSCRIPTION_INACTIVE", {f["code"] for f in result["findings"]})

    def test_verdict_alias_applies_only_to_its_own_tool_and_exact_name(self):
        response = capture("list_subscriptions")
        response["verdict"] = "HEALTHY"  # a health verdict is not a subscriptions verdict
        result = monitor(response).subscriptions(RC, expected=EXPECTED)
        self.assertIn("MCP_VERDICT_UNKNOWN", {f["code"] for f in result["findings"]})
        response["verdict"] = "OK_SUBSCRIBED_FAILED"
        self.assertEqual(monitor(response).subscriptions(RC, expected=EXPECTED)["verdict"], "FAIL")

    def test_decorated_topic_must_match_the_exact_label_shape(self):
        response = capture("list_subscriptions")
        response["data"]["subscriptions"][0]["topic0"] = CRON100 + " extra"
        self.assertEqual(monitor(response).subscriptions(RC, expected=EXPECTED)["verdict"], "UNAVAILABLE")


class LiveHealthTests(unittest.TestCase):
    def test_real_get_rc_health_response_is_accepted(self):
        result = monitor(capture("get_rc_health")).health(RC)
        self.assertEqual(result["verdict"], "OK", result["findings"])
        data = result["data"]
        self.assertEqual(data["diagnostic_verdict"], "OK_HEALTH")
        self.assertEqual(data["debt"], 0)
        self.assertGreater(data["reserves"], 0)
        self.assertEqual(data["active_subscription_count"], 1)
        self.assertIs(data["can_pay"], True)
        self.assertIs(data["can_react"], True)
        self.assertEqual(data["react_revert_count"], 0)

    def test_real_shape_with_debt_or_no_subscription_fails_closed(self):
        response = capture("get_rc_health")
        response["data"]["account"]["debt"] = "5"
        result = monitor(response).health(RC)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("REACTIVE_DEBT", {f["code"] for f in result["findings"]})
        response = capture("get_rc_health")
        response["data"]["subscriptions"]["active"] = 0
        self.assertIn("HEALTH_NO_ACTIVE_SUBSCRIPTION", {f["code"] for f in monitor(response).health(RC)["findings"]})

    def test_real_shape_revert_rate_is_reported_as_a_warning(self):
        response = capture("get_rc_health")
        response["data"]["revertRate"]["reverts"] = 3
        result = monitor(response).health(RC)
        self.assertEqual(result["data"]["react_revert_count"], 3)
        self.assertIn("REACT_REVERT_HISTORY", {f["code"] for f in result["findings"]})

    def test_missing_nested_account_stays_unavailable(self):
        response = copy.deepcopy(capture("get_rc_health"))
        del response["data"]["account"]
        self.assertEqual(monitor(response).health(RC)["verdict"], "UNAVAILABLE")


class CronEventPolicyTests(unittest.TestCase):
    def policy(self, contract=CRON):
        return dict(EXPECTED, origin_contract=contract)

    def test_real_two_topic_cron_log_matches_the_policy(self):
        self.assertIsNone(event_policy_finding(self.policy(), 5318007, CRON, [CRON100, BLOCK_TOPIC]))

    def test_old_one_topic_shape_and_extra_topics_are_rejected_for_the_cron_emitter(self):
        for topics in ([CRON100], [CRON100, BLOCK_TOPIC, BLOCK_TOPIC], [CRON100, BLOCK_TOPIC, BLOCK_TOPIC, BLOCK_TOPIC]):
            finding = event_policy_finding(self.policy(), 5318007, CRON, topics)
            self.assertEqual(finding["code"], "ORIGIN_EVENT_FILTER_MISMATCH", topics)

    def test_wrong_topic0_or_emitter_is_rejected(self):
        self.assertEqual(event_policy_finding(self.policy(), 5318007, CRON, ["0x" + "99" * 32, BLOCK_TOPIC])["code"],
                         "ORIGIN_EVENT_FILTER_MISMATCH")
        self.assertEqual(event_policy_finding(self.policy(), 5318007, "0x" + "ab" * 20, [CRON100, BLOCK_TOPIC])["code"],
                         "ORIGIN_EVENT_FILTER_MISMATCH")

    def test_non_cron_all_wildcard_lanes_keep_the_one_topic_rule(self):
        other = "0x0000000000000000000000000000000000000001"
        self.assertIsNone(event_policy_finding(self.policy(other), 5318007, other, [CRON100]))
        self.assertEqual(event_policy_finding(self.policy(other), 5318007, other, [CRON100, BLOCK_TOPIC])["code"],
                         "ORIGIN_EVENT_FILTER_MISMATCH")

    def test_cron_emitter_constant_is_the_documented_address(self):
        self.assertEqual(LASNA_CRON_EMITTER.lower(), CRON.lower())


class LiveShapeHardeningTests(unittest.TestCase):
    """Quality-review 01 follow-ups: strict label shapes, flat/nested agreement, truncation, report schema."""

    def test_label_must_match_exactly_including_trailing_text_and_newlines(self):
        for topic0 in (CRON100 + " (Cron100(uint256))\n", CRON100 + " (Cron100(uint256)) trailing", CRON100 + " ()"):
            response = capture("list_subscriptions")
            response["data"]["subscriptions"][0]["topic0"] = topic0
            self.assertEqual(monitor(response).subscriptions(RC, expected=EXPECTED)["verdict"], "UNAVAILABLE", repr(topic0))

    def test_chain_label_must_be_a_name_followed_by_one_numeric_id(self):
        for label in ("Reactive Lasna (5318007)\n", "(5318007)", "Reactive Lasna (5318007) x", "Reactive\nLasna (5318007)"):
            response = capture("list_subscriptions")
            response["data"]["subscriptions"][0]["chain"] = label
            self.assertEqual(monitor(response).subscriptions(RC, expected=EXPECTED)["verdict"], "UNAVAILABLE", repr(label))

    def test_conflicting_flat_and_nested_health_fields_are_malformed_not_silently_preferred(self):
        response = capture("get_rc_health")
        response["data"]["debt"] = "0"
        response["data"]["account"]["debt"] = "7"
        self.assertEqual(monitor(response).health(RC)["verdict"], "UNAVAILABLE")
        response = capture("get_rc_health")
        response["data"]["activeSubscriptionCount"] = 2
        self.assertEqual(monitor(response).health(RC)["verdict"], "UNAVAILABLE")
        response = capture("get_rc_health")
        response["data"]["reserves"] = response["data"]["account"]["reserves"]  # agreeing duplicates are fine
        self.assertEqual(monitor(response).health(RC)["verdict"], "OK")


    def test_a_present_but_non_object_nested_health_section_is_malformed_not_empty(self):
        for key in ("account", "subscriptions", "revertRate"):
            response = capture("get_rc_health")
            response["data"][key] = "unavailable"
            self.assertEqual(monitor(response).health(RC)["verdict"], "UNAVAILABLE", key)

    def test_truncated_subscription_list_is_unavailable_not_a_clean_absence(self):
        response = capture("list_subscriptions")
        response["data"]["subscriptionsTruncated"] = True
        result = monitor(response).subscriptions(RC, expected=EXPECTED)
        self.assertIn("SUBSCRIPTIONS_TRUNCATED", {f["code"] for f in result["findings"]})
        self.assertEqual(result["verdict"], "UNAVAILABLE")

    def test_report_schema_accepts_the_not_reported_deployer_state_and_nothing_else_new(self):
        result = monitor(capture("list_subscriptions")).subscriptions(RC, deployer=DEPLOYER, expected=EXPECTED)
        _validate_data("subscriptions", result["data"])
        data = dict(result["data"], deployer_check="made-up")
        with self.assertRaises(Exception):
            _validate_data("subscriptions", data)


class CallbackGasDecodingTests(unittest.TestCase):
    """The monitor must accept the raised 2,500,000 callback gas limit and still reject a mismatch."""

    ADAPTER = "0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e"
    REACTIVE_TX = "0x99c5436271225aec7e0abc986791a769e40c9c08d4bb0c7d26f311f0770b868b"
    SIGNATURE = "keepEpoch(address,address,uint64,bytes32,bytes32)"

    def response(self, gas_limit):
        return {"verdict": "OK_DECODE", "data": {
            "originChainId": 5318007, "originContract": CRON, "topics": [CRON100, BLOCK_TOPIC],
            "firstAddressSlotValid": True, "gasValid": True, "recipientHasCode": True, "callbackSenderMatchesRc": True,
            "destinationDebt": 0, "destinationDebtClear": True, "destinationChainId": 11155111,
            "recipient": self.ADAPTER, "rc": RC, "gasLimit": gas_limit}}

    def decode(self, response, gas_limit):
        return monitor(response).decode_callback(
            reactive_tx_hash=self.REACTIVE_TX, destination_chain_id=11155111, recipient=self.ADAPTER,
            gas_limit=gas_limit, rc=RC, function_signature=self.SIGNATURE, expected=EXPECTED)

    def test_raised_gas_limit_decodes_cleanly(self):
        result = self.decode(self.response(2_550_000), 2_550_000)
        self.assertEqual(result["verdict"], "OK", result["findings"])
        self.assertEqual(result["data"]["decoded_gas_limit"], 2_550_000)

    def test_old_limit_against_the_new_expectation_is_a_mismatch(self):
        result = self.decode(self.response(600_000), 2_550_000)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("DECODE_GAS_LIMIT_MISMATCH", {f["code"] for f in result["findings"]})

    def test_gas_invalid_flag_still_fails_at_the_new_limit(self):
        response = self.response(2_550_000)
        response["data"]["gasValid"] = False
        self.assertIn("CALLBACK_GAS_INVALID", {f["code"] for f in self.decode(response, 2_550_000)["findings"]})


if __name__ == "__main__":
    unittest.main()
