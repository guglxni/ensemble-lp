#!/usr/bin/env python3
"""Run WriterA mutation-sensitivity controls in the isolated scratch tree."""
import datetime
import hashlib
import json
import pathlib
import subprocess

SCRATCH = pathlib.Path("/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-writera-JSSjSNgD/protocol")
OUT = pathlib.Path(__file__).resolve().parent / "mutations"
RC = "src/reactive/EnsembleEpochReactive.sol"
ADAPTER = "src/reactive/EnsembleReactiveAdapter.sol"
OMNI = "src/reactive/interfaces/IOmniReactiveMinimal.sol"
MOCK = "test/reactive/mocks/MockKeeperHook.sol"

MUTATIONS = [
    ("remove-only-system", RC, [("function react(OmniLogRecord calldata logRecord) external onlySystem", "function react(OmniLogRecord calldata logRecord) external")], "test/reactive/EnsembleEpochReactive.t.sol", "test_reactRejectsNonSystemCaller"),
    ("remove-only-service-provider", ADAPTER, [("        onlyServiceProvider\n        onlyCallbackSender(reactive)", "        onlyCallbackSender(reactive)")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_directEoaCannotForgeReactive"),
    ("remove-only-callback-sender", ADAPTER, [("        onlyServiceProvider\n        onlyCallbackSender(reactive)", "        onlyServiceProvider")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_callbackRequiresExactInjectedReactive"),
    ("remove-pool-id-check", ADAPTER, [("        if (actualPoolId != POOL_ID) revert PoolMismatch(POOL_ID, actualPoolId);\n", "")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_callbackRejectsEveryDomainMismatch"),
    ("remove-epoch-check", ADAPTER, [("        if (epoch != EPOCH) revert EpochMismatch(EPOCH, epoch);\n", "")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_callbackRejectsEveryDomainMismatch"),
    ("remove-config-check", ADAPTER, [("        if (expectedConfigHash != EXPECTED_CONFIG_HASH) {\n            revert ConfigMismatch(EXPECTED_CONFIG_HASH, expectedConfigHash);\n        }\n", "")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_callbackRejectsEveryDomainMismatch"),
    ("omit-tx-and-log-identity", RC, [("                logRecord.txHash,\n                logRecord.logIndex,\n", "")], "test/reactive/EnsembleEpochReactive.t.sol", "test_requestKeyBindsCronIdentityAndExactDuplicate"),
    ("consume-on-not-due", ADAPTER, [("            if (block.timestamp < state.observationEndsAt) {\n                emit EpochKeepIgnored", "            if (block.timestamp < state.observationEndsAt) {\n                consumed[requestKey] = true;\n                emit EpochKeepIgnored")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_nonActionablePhasesAndEarlyCallsDoNotConsume"),
    ("remove-close-postcondition", ADAPTER, [("            if (closeResult != Phase.CLOSING) revert PostTransitionMismatch(Phase.CLOSING, closeResult);\n", "")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_postTransitionMismatchAndHookRevertRollBackConsumption"),
    ("callback-type-alias", OMNI, [("keepEpoch(address,address,uint64,bytes32,bytes32)", "keepEpoch(address,address,uint,bytes32,bytes32)")], "test/reactive/EnsembleEpochReactive.t.sol", "test_exactTickRequestsCanonicalBoundedCallback"),
    ("drift-unsubscribe-emitter", RC, [("    function pause() external {\n        if (msg.sender != owner) revert NotOwner(msg.sender);\n        ISystemContractMinimal(SYSTEM)\n            .unsubscribe(\n                LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE\n            );", "    function pause() external {\n        if (msg.sender != owner) revert NotOwner(msg.sender);\n        ISystemContractMinimal(SYSTEM)\n            .unsubscribe(\n                LASNA_CHAIN_ID, address(0), CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE\n            );")], "test/reactive/EnsembleEpochReactive.t.sol", "test_pauseUnsubscribesAndStopsCallbacks"),
    ("reset-budget-on-resume", RC, [("        if (remainingRequests == 0) revert NoRequestsRemaining();\n        _coverDebt();", "        if (remainingRequests == 0) revert NoRequestsRemaining();\n        remainingRequests = MAX_REQUESTS;\n        _coverDebt();")], "test/reactive/EnsembleEpochReactive.t.sol", "test_resumeCoversDebtAndPreservesRequestBudget"),
    ("skip-debt-cover-on-resume", RC, [("        if (remainingRequests == 0) revert NoRequestsRemaining();\n        _coverDebt();", "        if (remainingRequests == 0) revert NoRequestsRemaining();")], "test/reactive/EnsembleEpochReactive.t.sol", "test_resumeCoversDebtAndPreservesRequestBudget"),
    ("caller-supplied-target", ADAPTER, [("        if (hook != HOOK) revert HookMismatch(HOOK, hook);\n", ""), ("IEnsembleEpochKeeperHook target = IEnsembleEpochKeeperHook(HOOK);", "IEnsembleEpochKeeperHook target = IEnsembleEpochKeeperHook(hook);")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_callbackRejectsEveryDomainMismatch"),
    ("malicious-mock-value-transfer", MOCK, [("    bool public unexpectedValueTransfer;", "    bool public unexpectedValueTransfer = true;")], "test/reactive/EnsembleReactiveAdapter.t.sol", "test_callbackConservesTokenAndNativeValue"),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for name, relative, replacements, test_path, test_name in MUTATIONS:
        path = SCRATCH / relative
        baseline = path.read_bytes()
        text = baseline.decode()
        for old, new in replacements:
            count = text.count(old)
            if count != 1:
                raise SystemExit(f"{name}: expected one match in {relative}, got {count}")
            text = text.replace(old, new)
        path.write_text(text)
        try:
            completed = subprocess.run(
                ["forge", "test", "--match-path", test_path, "--match-test", test_name, "-vv"],
                cwd=SCRATCH,
                text=True,
                capture_output=True,
                timeout=600,
            )
            output = completed.stdout + completed.stderr
            (OUT / f"{name}.log").write_text(output)
            intended_failure = completed.returncode != 0 and "Compiler run failed" not in output and "[FAIL" in output
            records.append({
                "mutation": name,
                "file": relative,
                "test": test_name,
                "before_sha256": sha(baseline),
                "mutated_sha256": sha(text.encode()),
                "exit_code": completed.returncode,
                "intended_test_failure": intended_failure,
            })
        finally:
            path.write_bytes(baseline)
        restored = path.read_bytes()
        records[-1]["restored_sha256"] = sha(restored)
        records[-1]["restored_exactly"] = restored == baseline
        if not records[-1]["intended_test_failure"] or restored != baseline:
            (OUT / "summary.json").write_text(json.dumps(records, indent=2) + "\n")
            raise SystemExit(f"mutation control failed: {name}")
        print(f"PASS mutation sensitivity: {name} -> {test_name}", flush=True)
    report = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "scratch": str(SCRATCH),
        "all_failed_for_intended_test_reason": True,
        "all_restored_exactly": True,
        "records": records,
    }
    (OUT / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"mutations": len(records), "all_restored": True}))


if __name__ == "__main__":
    main()
