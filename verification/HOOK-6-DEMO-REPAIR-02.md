# HOOK-6 demo rebind repair 02

## Status

**Verifier repair implemented and regression-green; final evidence regeneration is BLOCKED by a concurrent protocol-scope change.** This receipt does not claim a successful final `demo/local` rebind, offline verification of new evidence, or fresh replay of new evidence.

The current root `EnsembleRouter.sol` now imports and calls the external `DirectExitEvidence` library. An actual owned-Anvil run therefore auto-deploys that library during `deployCore()`, producing six core receipts rather than the accepted five. This conflicts with the delegated fixed acceptance of 32 receipts, 11 runtimes, four libraries, and Router 9+9 links. No production Solidity, stage counts, library set, or runtime set was changed to hide that conflict.

## Regression-first RED against the unchanged verifier

Added three permanent controls to `tools/demo/test_local_demo.py` before changing the verifier:

1. Swap `DirectExitExecution`/`DirectExitLegacy` library addresses and transaction hashes.
2. Preserve those two runtime names but swap their complete runtime payloads.
3. Point Router creation at the DirectExitLegacy transaction, zero `creationBytecodeSha256`, and replace manager/owner constructor args with 64 zero bytes.

Command:

```sh
python3 tools/demo/test_local_demo.py -v \
  EvidenceRegressionTests.test_benign_evidence_passes_shared_recomputation \
  EvidenceRegressionTests.test_benign_evidence_fresh_replay_passes \
  EvidenceRegressionTests.test_swapped_direct_exit_library_deployment_metadata_is_rejected \
  EvidenceRegressionTests.test_swapped_named_direct_exit_runtime_payloads_are_rejected \
  EvidenceRegressionTests.test_falsified_router_creation_metadata_is_rejected
```

Actual result: exit 1; both benign controls passed and all three new controls failed with `DemoError not raised`. A separate scratch driver then exercised both public entrypoints independently. All three mutations were accepted offline and by real fresh replay; each replay reported 32 receipts, 55 readbacks, 11 runtimes, 39 post-genesis blocks, and verified genesis. This reproduces IMPORTANT-1 and IMPORTANT-2 as fail-open RED, rather than inferring RED from a fixture error.

The existing wrong-Router-runtime-link control was also strengthened to require shared-preflight rejection. Against the old verifier it failed RED with `DemoError not raised`.

## Implemented authentication

`tools/demo/local_demo.py` now:

- Captures SHA-256 for the exact 11-name `ARTIFACTS` set during the actual run and verifies those hashes from an explicit `artifact_dir`.
- Requires exactly one runtime record for every expected artifact name, rejecting duplicates, unknowns, and missing names.
- Recomputes every named runtime with `runtime_check`, explicit library addresses, and only artifact-declared immutable masks; full record comparison covers address, code, byte length, SHA-256, link counts, immutable mask count, and match flags.
- Binds each of the four libraries to exactly one correctly named stage transaction/receipt, its recorded hash, receipt `contractAddress`, exact linked creation input, and one same-named runtime at that address. This includes DirectExitLegacy's FiveRange creation/runtime link.
- Reconstructs Router linked creation bytecode, finds exactly one core deployment by Router receipt address, and verifies recorded transaction hash, exact input, manager/owner constructor args, creation SHA-256, and artifact-declared nine creation/nine runtime links.
- Uses the same complete preflight for offline verify and replay. CLI verify/replay and replay fixtures use `artifacts/` adjacent to the selected evidence file.

`tools/demo/test_local_demo.py` copies captured artifacts into every scratch replay fixture. `tools/demo/README.md` documents the artifact bundle, authentication boundaries, adjacent-artifact replay behavior, and 17-test suite.

## GREEN execution before protocol conflict

Focused command covering both benign controls, the three new controls, and the strengthened wrong-runtime-link control:

```text
Ran 6 tests in 2.277s
OK
```

Full demo regression command:

```sh
python3 tools/demo/test_local_demo.py -v
```

Actual result: exit 0; **17/17 passed**, no failures, errors, or skips.

Helper command:

```sh
python3 -m unittest discover -s tools/tests -v
```

Actual result: exit 0; **77/77 passed**, no failures, errors, or skips.

## Actual regeneration attempts and blocker

All attempts used `python3 tools/demo/local_demo.py run` from the repository root and only owned loopback Anvil processes. No Forge test suite was run.

1. Initial attempt stopped in `forge build`: `ComparatorQuarantineReason` was temporarily absent from `VaultTypes.sol` while the protocol writer was editing.
2. After that declaration appeared, a second attempt stopped on temporarily missing Vault event declarations.
3. Once compilation succeeded, the run stopped with `core expected 5 receipts, got 6`.
4. A later retry reproduced the same six-core-receipt result.

The captured `broadcast/core.json` identifies the extra transaction as CREATE2 deployment of `DirectExitEvidence` at `0xd560b529d87da6add6da9967909bdf3169494608`. Current `EnsembleRouter.sol` imports `DirectExitEvidence` and calls `DirectExitEvidence.emitRouterExit(...)`. The run therefore cannot satisfy the fixed four-library/32-receipt acceptance on the current root sources.

`demo/local` currently contains the failed output of the actual latest runner attempt; it is not successful evidence and no successful replay is claimed. Final offline verify, fresh replay of regenerated evidence, final artifact hashes, and the required 32/55/39+genesis/11/four-library/Router-9+9 acceptance remain open pending coordinator resolution of the protocol/demo scope conflict.

## Current harness hashes and cleanup

| File | SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `ba1bd328dec772a5c7510ef5f79b6e04604fa8317a84a2824e0634c835afd8fc` |
| `tools/demo/test_local_demo.py` | `4c16cbba2cf9366b300179aaabfac8ed61d0560a164f439c668d2955ec56441a` |
| `tools/demo/README.md` | `2143cf361155ad09c909846dfb8a6d7fb66b8c9b96409604423a3e07ab747911` |
| `demo/local/evidence.json` (failed run, not accepted) | `426f486dd615c65ff7f96716055a2b5dc61d3c5dce17e595672c24f3fcabcc87` |

Final process inspection found zero Anvil process lines. No unowned process was signaled. No Git, external network/RPC, credentials, testnet, mainnet, deployment, publication, submission, or production/test Solidity edit occurred.
