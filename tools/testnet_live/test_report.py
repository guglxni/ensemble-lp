import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.testnet_live import report

TX = "0x" + "a1" * 32
KEY = "0x" + "b2" * 32
CFG = "0x" + "c3" * 32
RC = "0x" + "11" * 20
ADAPTER = "0x" + "22" * 20


def summary(with_callbacks: bool) -> dict:
    keeper = {
        "rc": {"address": RC, "block": 10, "gasUsed": 900000, "transaction": TX},
        "adapter": {"address": ADAPTER, "block": 20, "gasUsed": 700000, "transaction": TX},
        "readback": {
            "rc": {"callback": ADAPTER, "subscribed": "true", "runtimeSha256": "ab"},
            "adapter": {"_CALLBACK_SENDER": RC, "_SERVICE_PROVIDER": "0x" + "33" * 20, "runtimeSha256": "cd"},
        },
        "rcRequests": [],
        "destinationEvents": [],
        "finalReadback": {"rcStatus": {"remainingRequests": "20", "subscribed": "false"}},
    }
    if with_callbacks:
        keeper["rcRequests"] = [{"requestKey": KEY}]
        keeper["destinationEvents"] = [{
            "event": "EpochKeepApplied", "action": "REQUEST_CLOSE", "requestKey": KEY, "transactionHash": TX,
            "blockNumber": 30, "gasUsed": 80000,
        }]
    return {
        "lane": "ethereum-sepolia", "laneChainId": 11155111, "lasnaChainId": 5318007,
        "explorers": {"lane": "https://sepolia.etherscan.io", "lasna": "https://lasna.reactscan.net"},
        "reactiveNetwork": {"system": "0x" + "88" * 20, "cronEmitter": "0x" + "ff" * 20, "cron100Topic0": KEY,
                            "callbackProxy": "0x" + "33" * 20, "faucet": "0x" + "44" * 20},
        "hook": "0x" + "55" * 20, "poolId": KEY, "epoch": {"epoch": 2, "configHash": CFG},
        "parameters": {"callbackSignature": "keepEpoch(address,address,uint64,bytes32,bytes32)", "callbackSelector": "0xeecbeb07",
                       "callbackGasLimit": 2_550_000, "maxRequests": 20, "rcReserveWei": 2 * 10**18, "adapterReserveWei": 5 * 10**15},
        "funding": {"faucet": "0x" + "44" * 20, "transaction": TX, "valueWei": 5 * 10**16,
                    "lasnaBalanceBeforeWei": 0, "lasnaBalanceAfterWei": 5 * 10**18},
        "keeper": keeper,
        "transactions": [
            {"stage": "deploy-rc", "hash": TX, "chain": "lasna"},
            {"stage": "open-epoch", "hash": TX, "chain": "lane"},
            {"stage": "fallback-close", "hash": TX, "chain": "lane"},
        ],
    }


class ReactiveSectionTests(unittest.TestCase):
    def test_absent_callbacks_are_stated_plainly_and_fallback_is_labelled(self):
        text = report.render_reactive(summary(False), None, None)
        self.assertIn("NO REACTIVE CALLBACK WAS EVER REQUESTED OR DELIVERED", text)
        self.assertIn("**MANUAL FALLBACK** close", text)
        self.assertIn("Open epoch 2 (new epoch)", text)
        self.assertIn("NOT proven: that a Reactive callback closes or finalizes an epoch", text)
        self.assertNotIn("were delivered and applied", text)

    def test_delivered_callbacks_are_reported_when_both_chains_show_them(self):
        text = report.render_reactive(summary(True), None, None)
        self.assertIn("1 Reactive callback(s) were delivered and applied", text)
        self.assertIn("REQUEST_CLOSE", text)
        self.assertNotIn("NO REACTIVE CALLBACK WAS EVER", text)

    def test_request_without_destination_application_is_not_a_success(self):
        data = summary(True)
        data["keeper"]["destinationEvents"] = []
        self.assertIn("NO REACTIVE CALLBACK WAS EVER", report.render_reactive(data, None, None))

    def test_does_not_mutate_input_and_links_use_the_right_explorer(self):
        data = summary(False)
        before = copy.deepcopy(data)
        text = report.render_reactive(data, None, None)
        self.assertEqual(data, before)
        self.assertIn(f"https://lasna.reactscan.net/address/{RC}", text)
        self.assertIn(f"https://sepolia.etherscan.io/address/{ADAPTER}", text)

    def test_finding_section_uses_the_diagnosis_record(self):
        diagnosis = {
            "expectedByFrozenRc": {"opCode": 1},
            "observedTicks": [{
                "cronTransaction": TX, "cronBlock": 5, "reactiveTransaction": TX, "reactiveGasUsed": 65803,
                "logRecordAsDeliveredToReact": {"opCode": 2, "topic1": "0x959ad4", "dataLength": 0},
            }],
        }
        text = report.render_reactive(summary(False), None, diagnosis)
        self.assertIn("rejects every real Cron100 tick", text)
        self.assertIn("`opCode = 2`", text)

    def full_cycle(self):
        data = summary(True)
        close = data["keeper"]["destinationEvents"][0]
        finalize = {**close, "action": "FINALIZE_MANUAL", "requestKey": "0x" + "d4" * 32, "rcRequest": {"transactionHash": TX, "cronTxHash": TX}}
        data["keeper"]["destinationEvents"] = [{**close, "rcRequest": {"transactionHash": TX, "cronTxHash": TX}}, finalize]
        data["keeper"]["rcRequests"] = [{"requestKey": KEY}, {"requestKey": finalize["requestKey"]}]
        data["transactions"] = [tx for tx in data["transactions"] if not tx["stage"].startswith("fallback-")]
        data["keeper"]["finalReadback"]["state"] = {"phase": 5}
        return data

    def test_full_callback_cycle_without_fallback_is_reported_as_proven_with_both_chains_traced(self):
        text = report.render_reactive(self.full_cycle(), None, None)
        self.assertIn("Reactive callbacks closed AND finalized the epoch", text)
        self.assertIn("with no manual call in the callback path", text)
        self.assertIn("Cron tx", text)
        self.assertIn(f"https://lasna.reactscan.net/tx/{TX}", text)

    def test_full_cycle_with_a_manual_fallback_is_never_called_proven(self):
        data = self.full_cycle()
        data["transactions"].append({"stage": "fallback-finalize", "hash": TX, "chain": "lane"})
        text = report.render_reactive(data, None, None)
        self.assertNotIn("closed AND finalized the epoch", text)
        self.assertIn("a labelled manual fallback finished it", text)

    def test_reused_balance_funding_is_described_without_a_faucet_claim(self):
        data = summary(False)
        data["funding"] = {"reused": True, "lasnaBalanceWei": 3 * 10**18}
        text = report.render_reactive(data, None, None, heading="## Run 02", rel="deployments/reactive/run-02")
        self.assertIn("## Run 02", text)
        self.assertIn("No faucet request in this run", text)
        self.assertIn("deployments/reactive/run-02/summary.json", text)

    def test_failed_finalize_deliveries_are_reported_and_the_result_is_not_called_proven(self):
        data = summary(True)  # one applied REQUEST_CLOSE
        data["transactions"].append({"stage": "fallback-finalize", "hash": TX, "chain": "lane"})
        data["keeper"]["proxyCallbackFailures"] = [{
            "requestKey": KEY, "transactionHash": TX, "txGasLimit": 600000, "gasUsed": 321222,
            "rcRequest": {"transactionHash": TX}}]
        text = report.render_reactive(data, None, None)
        self.assertIn("Callbacks that reached the proxy but failed", text)
        self.assertIn("321222", text)
        self.assertIn("did **not** finalize the epoch", text)
        self.assertNotIn("closed AND finalized the epoch", text)

    def test_gas_probe_and_the_runs_own_gas_limit_are_rendered(self):
        data = summary(True)
        data["keeper"]["proxyCallbackFailures"] = [{"requestKey": KEY, "transactionHash": TX, "txGasLimit": 2550000, "gasUsed": 1, "rcRequest": None}]
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "deployments" / "reactive" / "run-03"
            run.mkdir(parents=True)
            (run / "diagnosis-finalize-gas-simulation.json").write_text(json.dumps(
                {"succeeds_at_gas_limit": {"1500000": False, "2000000": True}, "bisectedMinimumGasLimitWithin5000": 1750000}))
            (run / "diagnosis-gas-probe.json").write_text(json.dumps({
                "valid": True,
                "adapterLevelFixed": [{"gasLimit": 600000, "classification": "REVERT"}, {"gasLimit": 2550000, "classification": "APPLIED_FINALIZE_MANUAL"}],
                "adapterLevelBisection": {"minimumPassing": 1738000, "resolution": 1000, "steps": [{}, {}], "verified": True},
                "proxyLevelSimulation": [
                    {"callbackGasLimit": 600000, "gasUsed": 321222, "classification": "CALLBACK_FAILURE"},
                    {"callbackGasLimit": 2550000, "gasUsed": 1764378, "classification": "APPLIED_FINALIZE_MANUAL"}]}))
            with mock.patch.object(report, "ROOT", Path(directory)):
                text = report.render_reactive(data, None, None, heading="## Run 03", rel="deployments/reactive/run-03")
        self.assertIn("Finalize-path gas probe", text)
        self.assertIn("limit 2550000: APPLIED_FINALIZE_MANUAL, 1764378 gas used", text)
        self.assertIn("limit 600000: CALLBACK_FAILURE, 321222 gas used", text)
        self.assertIn("minimum passing limit about 1738000", text)
        self.assertIn("This run's callback gas limit was `2550000`", text)
        self.assertIn("consistent with `finalizeManual()` running out of gas", text)
        self.assertNotIn("frozen 600000", text)

    def test_no_fallback_text_without_a_fallback_transaction(self):
        data = summary(False)
        data["transactions"] = [tx for tx in data["transactions"] if not tx["stage"].startswith("fallback-")]
        text = report.render_reactive(data, None, None)
        self.assertIn("NO REACTIVE CALLBACK WAS EVER REQUESTED OR DELIVERED", text)
        self.assertNotIn("manual fallback", text.split("### Keeper contracts")[0])

    def test_full_cycle_is_not_called_proven_without_a_finalized_readback(self):
        data = self.full_cycle()
        data["keeper"]["finalReadback"]["state"] = {"phase": 4}
        self.assertNotIn("closed AND finalized the epoch", report.render_reactive(data, None, None))
        del data["keeper"]["finalReadback"]["state"]
        self.assertNotIn("closed AND finalized the epoch", report.render_reactive(data, None, None))

    def test_failures_without_a_fallback_do_not_claim_a_manual_fallback(self):
        data = summary(True)
        data["transactions"] = [tx for tx in data["transactions"] if not tx["stage"].startswith("fallback-")]
        data["keeper"]["proxyCallbackFailures"] = [{"requestKey": KEY, "transactionHash": TX, "txGasLimit": 1, "gasUsed": 1, "rcRequest": None}]
        text = report.render_reactive(data, None, None)
        self.assertIn("no callback finalized the epoch", text)
        self.assertNotIn("labelled manual fallback", text)


if __name__ == "__main__":
    unittest.main()
