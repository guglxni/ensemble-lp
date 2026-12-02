#!/usr/bin/env python3
"""Mechanical source-boundary checks for the Reactive keeper implementation."""
import hashlib
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = pathlib.Path(__file__).resolve().parent / "static-checks.json"
FILES = [
    "protocol/src/reactive/EnsembleEpochReactive.sol",
    "protocol/src/reactive/EnsembleReactiveAdapter.sol",
    "protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol",
    "protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol",
    "protocol/src/reactive/types/ReactiveKeeperTypes.sol",
]


def main():
    sources = {relative: (ROOT / relative).read_text() for relative in FILES}
    adapter = sources["protocol/src/reactive/EnsembleReactiveAdapter.sol"]
    rc = sources["protocol/src/reactive/EnsembleEpochReactive.sol"]
    selector = subprocess.run(
        ["cast", "sig", "keepEpoch(address,address,uint64,bytes32,bytes32)"],
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()
    checks = {
        "exact_pragma": all("pragma solidity 0.8.26;" in source for source in sources.values()),
        "callback_selector": selector == "0xeecbeb07",
        "adapter_fixed_hook_target": "IEnsembleEpochKeeperHook target = IEnsembleEpochKeeperHook(HOOK);" in adapter,
        "adapter_two_protocol_writes_only": adapter.count("target.requestClose();") == 1
        and adapter.count("target.finalizeManual();") == 1
        and not re.search(r"target\.(?!poolId|getConfigHash|getState|getConfig|requestClose|finalizeManual)", adapter),
        "adapter_two_sided_auth_order": "onlyServiceProvider\n        onlyCallbackSender(reactive)" in adapter,
        "rc_only_system_react": "function react(OmniLogRecord calldata logRecord) external onlySystem" in rc,
        "rc_canonical_cron_subscription": rc.count("CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE") >= 3,
        "no_delegatecall": all("delegatecall" not in source.lower() for source in sources.values()),
        "no_legacy_rvm": all("vmOnly" not in source and "rvmId" not in source for source in sources.values()),
        "no_secret_material": not re.search(r"PRIVATE_KEY|mnemonic|password", "\n".join(sources.values()), re.I),
    }
    report = {
        "files": [
            {"path": relative, "sha256": hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()}
            for relative in FILES
        ],
        "selector": selector,
        "checks": checks,
        "passed": all(checks.values()),
    }
    OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"artifact": str(OUT), "passed": report["passed"], "checks": checks}, indent=2))
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
