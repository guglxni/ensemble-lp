import copy
import unittest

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
                       "callbackGasLimit": 600000, "maxRequests": 20, "rcReserveWei": 2 * 10**18, "adapterReserveWei": 5 * 10**15},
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


if __name__ == "__main__":
    unittest.main()
