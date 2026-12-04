#!/usr/bin/env python3
"""Reconstruct epoch 3's PRE-finalize Hook state with node-side state overrides and simulate the run-02 finalize delivery.

Why: the run-02 Hook is FINALIZED and public RPCs do not serve historical state, so the CLOSING-past-grace path cannot be
re-measured directly. This script reads the post-finalize storage, reverts exactly the slots `finalizeManual()` and
`_scoreFinalizedEpoch()` wrote (phase, finalizeReason, score records, scored flags, score-set hash, weights, roster hash;
the old weights/prior roster hash are read from the records the finalize itself stored), then uses `eth_simulateV1`
(nothing is sent) to run the adapter and the proxy's `deliverCallback` against that reconstructed state on the live node,
so the live gas schedule applies. Consistency check: the 600000-limit simulation must reproduce the real failed delivery.

    python3 verification/reactive-gas-fix/prefinalize_state_simulation.py
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.testnet_live.lane import Rpc  # noqa: E402
from tools.testnet_live import reactive_lane as rl  # noqa: E402

E = "https://ethereum-sepolia-rpc.publicnode.com"
HOOK = "0xD519E52279248fa5D1e64B9201535C295fBB8040"
ADAPTER = "0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e"  # run 02 (epoch 3)
RC = "0x9b5E9c365F74FeA300e759F617f8e9d785BdD591"
PROXY = "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4"
CFG = "0xd56adf5241c62ca94e56582caa5f9e34e17e3b5f2bd065c6d4c2bf8e39172dc8"
CURATORS = ["0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC", "0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F"]
EPOCH = 3
SLOT = {"_weights": 2, "_rosterHash": 4, "_state": 9, "_forecasts": 24, "_policies": 25, "_curatorScores": 32, "_epochScores": 33}
rpc = Rpc(E)
GAS_PRICE = hex(991)  # validator gas price observed in run 02; without a price the proxy skips its charge (gasUsed ~22.5k low)


def cast(*args):
    return subprocess.run(["cast", *args], capture_output=True, text=True, check=True).stdout.strip()


def storage(slot):
    return rpc.call("eth_getStorageAt", [HOOK, hex(slot) if isinstance(slot, int) else slot, "latest"])


def word(value):
    return "0x" + value.removeprefix("0x").rjust(64, "0")


def mapping_slot_uint(key, base):
    return int(cast("index", "uint256", str(key), str(base)), 16)


def mapping_slot_addr(key, base):
    return int(cast("index", "address", key, hex(base) if isinstance(base, int) else base), 16)


diff, notes = {}, []
state_base = SLOT["_state"]
# 1. phase FINALIZED(5) -> CLOSING(4); finalizeReason OBSERVATION_COMPLETE(2) -> NONE(0)
first = int(storage(state_base), 16)
assert first & 0xFF == 5, "unexpected phase byte"
diff[state_base] = word(hex((first & ~0xFF) | 4))
last = int(storage(state_base + 13), 16)
assert (last >> 8) & 0xFF == 2 and last & 0xFF == 1, "unexpected finalizeReason/validCohortLocked"
diff[state_base + 13] = word(hex(last & ~(0xFF << 8)))
# 2. old weights + prior roster hash as stored by the finalize itself
epoch_scores = mapping_slot_uint(EPOCH, SLOT["_epochScores"])
prior_roster = storage(epoch_scores + 6)
old_weights = []
for index, curator in enumerate(CURATORS):
    record = mapping_slot_addr(curator, mapping_slot_uint(EPOCH, SLOT["_curatorScores"]))
    assert int(storage(record), 16) == 1, "score record not available"
    old_weights.append(storage(record + 2))
    for k in range(4):
        diff[record + k] = word("0x0")
for k in range(8):
    diff[epoch_scores + k] = word("0x0")
diff[SLOT["_weights"]] = word(old_weights[0])
diff[SLOT["_weights"] + 1] = word(old_weights[1])
diff[SLOT["_rosterHash"]] = prior_roster
# 3. scored flags back to false; predictorScoreSetHash back to zero
for curator in CURATORS:
    forecast = mapping_slot_addr(curator, mapping_slot_uint(EPOCH, SLOT["_forecasts"]))
    flags = int(storage(forecast + 6), 16)
    assert flags == 0x010101, f"unexpected forecast flags {hex(flags)}"
    diff[forecast + 6] = word("0x010100" if False else "0x000101")
policy = mapping_slot_uint(EPOCH, SLOT["_policies"])
diff[policy + 7] = word("0x0")

overrides = {HOOK: {"stateDiff": {word(hex(slot)): value for slot, value in diff.items()}}}
payload = cast("calldata", rl.KEEP_EPOCH_SIGNATURE, RC, HOOK, str(EPOCH), CFG, "0x" + "7f" * 32)
signer = rl.REACTIVE_CALLBACK_SIGNER


def simulate(calls):
    request = {"blockStateCalls": [{"stateOverrides": overrides, "calls": calls}], "validation": False}
    return rpc.call("eth_simulateV1", [request, "latest"])[0]["calls"]


def summarize(call):
    topics = [log["topics"][0] for log in call.get("logs", [])]
    return {"status": call.get("status"), "gasUsed": int(call["gasUsed"], 16), "adapterApplied": rl.TOPIC_APPLIED in topics,
            "adapterIgnored": rl.TOPIC_IGNORED in topics, "proxyCallbackFailure": rl.TOPIC_CALLBACK_FAILURE in topics,
            "logTopic0s": topics, "returnData": call.get("returnData"), "error": call.get("error")}


# sanity: the reconstructed state reads back as CLOSING with the old weights
sanity = simulate([{"from": signer, "to": HOOK, "input": cast("calldata", "currentPhase()")}])[0]
phase = int(sanity["returnData"], 16)
results = {"reconstructedPhase": phase, "overriddenSlots": len(diff), "adapterLevel": [], "proxyLevel": []}
assert phase == 4, "state reconstruction failed"
for limit in (375_000, 600_000, 1_000_000, 1_500_000, 1_700_000, 1_750_000, 2_000_000, 2_275_000, 2_500_000):
    call = simulate([{"from": PROXY, "to": ADAPTER, "input": cast("calldata", rl.KEEP_EPOCH_SIGNATURE, RC, HOOK, str(EPOCH), CFG, "0x" + "7f" * 32), "gas": hex(limit), "gasPrice": GAS_PRICE}])[0]
    results["adapterLevel"].append({"gasLimit": limit, **summarize(call)})
for limit in (600_000, 1_500_000, 2_000_000, 2_200_000, 2_500_000):
    data = rl.delivery_calldata(chain_id=11155111, recipient=ADAPTER, gas_limit=limit, payload=payload)
    call = simulate([{"from": signer, "to": PROXY, "input": data, "gas": hex(limit), "gasPrice": GAS_PRICE}])[0]
    results["proxyLevel"].append({"callbackGasLimit": limit, **summarize(call)})
# proxy-level bisection of the smallest limit at which the whole path applies FINALIZE_MANUAL (every step retained)
def proxy_applies(limit):
    data = rl.delivery_calldata(chain_id=11155111, recipient=ADAPTER, gas_limit=limit, payload=payload)
    return summarize(simulate([{"from": signer, "to": PROXY, "input": data, "gas": hex(limit), "gasPrice": GAS_PRICE}])[0])["adapterApplied"]


results["proxyLevelBisection"] = rl.bisect_threshold(proxy_applies, 2_000_000, 2_200_000, resolution=500)
results["referenceBlock"] = int(rpc.call("eth_blockNumber"), 16)
results["gasPriceWei"] = int(GAS_PRICE, 16)
results["observedRun02"] = {"failedDeliveryGasUsed": 321222, "failedDeliveryTxGasLimit": 600000, "manualFinalizeGasUsed": 1574480}
Path(__file__).with_name("prefinalize-state-simulation.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
print(json.dumps({"phase": phase, "adapter": [(r["gasLimit"], r["status"], r["adapterApplied"], r["gasUsed"]) for r in results["adapterLevel"]],
                  "proxy": [(r["callbackGasLimit"], r["status"], r["adapterApplied"], r["proxyCallbackFailure"], r["gasUsed"]) for r in results["proxyLevel"]]}, indent=1))
