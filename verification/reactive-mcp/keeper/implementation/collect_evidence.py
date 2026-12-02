#!/usr/bin/env python3
"""Collect command-backed Reactive implementation evidence without rerunning tools."""
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[4]
SCRATCH = pathlib.Path("/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-writera-JSSjSNgD")
PROTOCOL = SCRATCH / "protocol"
OUT = pathlib.Path(__file__).resolve().parent
OWNED = [
    "protocol/src/reactive/EnsembleEpochReactive.sol",
    "protocol/src/reactive/EnsembleReactiveAdapter.sol",
    "protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol",
    "protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol",
    "protocol/src/reactive/types/ReactiveKeeperTypes.sol",
    "protocol/test/reactive/EnsembleEpochReactive.t.sol",
    "protocol/test/reactive/EnsembleReactiveAdapter.t.sol",
    "protocol/test/reactive/ReactiveKeeperFuzz.t.sol",
    "protocol/test/reactive/ReactiveKeeperIntegration.t.sol",
    "protocol/test/reactive/mocks/MockCallbackProxy.sol",
    "protocol/test/reactive/mocks/MockFeeToken.sol",
    "protocol/test/reactive/mocks/MockKeeperHook.sol",
    "protocol/test/reactive/mocks/MockOmniSystem.sol",
]
LOGS = {
    "reactive": "reactive-final.log",
    "scoring_regression": "regression-scoring.log",
    "epoch_regression": "regression-epoch.log",
    "occupancy_regression": "regression-occupancy.log",
    "position_regression": "regression-position.log",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def suite_summary(path):
    text = path.read_text()
    matches = re.findall(r"Ran \d+ test suites? .*?: (\d+) tests passed, (\d+) failed, (\d+) skipped \((\d+) total tests\)", text)
    if len(matches) != 1:
        raise RuntimeError(f"unexpected suite summary count in {path}: {len(matches)}")
    passed, failed, skipped, total = map(int, matches[0])
    if passed != total or failed or skipped:
        raise RuntimeError(f"non-green suite in {path}")
    gas = {name: int(value) for name, value in re.findall(r"^  ([A-Z0-9_]+): (\d+)$", text, re.M)}
    return {"passed": passed, "failed": failed, "skipped": skipped, "total": total, "gas": gas}


def main():
    suites = {name: suite_summary(SCRATCH / filename) for name, filename in LOGS.items()}
    files = []
    for relative in OWNED:
        root_path = ROOT / relative
        scratch_path = PROTOCOL / relative.removeprefix("protocol/")
        root_hash = sha(root_path)
        scratch_hash = sha(scratch_path)
        if root_hash != scratch_hash:
            raise RuntimeError(f"root/scratch mismatch: {relative}")
        files.append({"path": relative, "sha256": root_hash, "scratch_matches": True})
    runtime = []
    for contract in ["EnsembleEpochReactive", "EnsembleReactiveAdapter"]:
        artifact = PROTOCOL / "out" / f"{contract}.sol" / f"{contract}.json"
        data = json.loads(artifact.read_text())
        bytecode = data["deployedBytecode"]["object"]
        size = (len(bytecode) - 2) // 2 if bytecode.startswith("0x") else len(bytecode) // 2
        runtime.append({"contract": contract, "runtime_bytes": size, "eip170_limit": 24576, "within_limit": size <= 24576})
    mcp = {}
    for kind in ["reactive", "callback"]:
        record = json.loads((OUT / f"rc-007-{kind}-check.json").read_text())
        mcp[kind] = {
            "artifact": f"rc-007-{kind}-check.json",
            "verdict": record["parsed_stdout"]["verdict"],
            "defects": record["parsed_stdout"]["data"]["summary"]["defects"],
            "source_sha256": record["source_sha256"],
        }
    mutations = json.loads((OUT / "mutations" / "summary.json").read_text())
    static = json.loads((OUT / "static-checks.json").read_text())
    gas = suites["reactive"]["gas"]
    report = {
        "suites": suites,
        "files": files,
        "runtime": runtime,
        "mcp_rc007": mcp,
        "mutations": {
            "count": len(mutations["records"]),
            "all_failed_for_intended_test_reason": mutations["all_failed_for_intended_test_reason"],
            "all_restored_exactly": mutations["all_restored_exactly"],
        },
        "static_checks_passed": static["passed"],
        "headroom": {
            "react_below_900000": 900000 - gas["REACTIVE_REACT_EXACT_TICK_GAS"],
            "close_one_valid_below_600000": 600000 - gas["REAL_ADAPTER_CLOSE_ONE_VALID_GAS"],
            "close_two_valid_below_600000": 600000 - gas["REAL_ADAPTER_CLOSE_TWO_VALID_GAS"],
            "finalize_one_valid_below_600000": 600000 - gas["REAL_ADAPTER_FINALIZE_ONE_VALID_GAS"],
            "finalize_two_valid_below_600000": 600000 - gas["REAL_ADAPTER_FINALIZE_TWO_VALID_GAS"],
        },
        "production_hashes": {
            "protocol/src/EnsembleHook.sol": sha(ROOT / "protocol/src/EnsembleHook.sol"),
            "protocol/src/EnsembleEpochController.sol": sha(ROOT / "protocol/src/EnsembleEpochController.sol"),
            "protocol/foundry.toml": sha(ROOT / "protocol/foundry.toml"),
        },
    }
    destination = OUT / "execution-summary.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "artifact": str(destination),
        "reactive_tests": suites["reactive"]["total"],
        "regression_tests": sum(suites[name]["total"] for name in suites if name != "reactive"),
        "runtime": runtime,
        "headroom": report["headroom"],
    }, indent=2))


if __name__ == "__main__":
    main()
