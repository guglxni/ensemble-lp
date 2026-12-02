# HOOK-6 demo rebind independent review for HOOK-5B

## Verdict and scope

**REQUEST_CHANGES for local core-demo preparation: 0 CRITICAL, 2 IMPORTANT, 0 MINOR.** The current evidence replays successfully and its present deployment values independently cross-bind to the captured receipts and artifacts. However, both the offline verifier and fresh replay accept adversarially mislabeled DirectExit library/runtime evidence and falsified Router creation-link metadata. The approval condition of zero CRITICAL/IMPORTANT findings is therefore not met.

This review covers only the owned local-Anvil core demo, its evidence validator, fresh replay, regression controls, and cleanup. It does not execute or approve Vault deposits/exits, production security, testnet or mainnet deployment, publication, or submission.

## IMPORTANT findings

### IMPORTANT-1: DirectExit library deployment annotations are not authenticated

`validate_evidence` checks only that the four library names are present and that library runtime names are a subset of `codeReadbacks` (`tools/demo/local_demo.py:1475-1479`). It does not bind each `libraries[name]` address and transaction hash to its named stage receipt or runtime record. `replay` never reads the library deployment records when authenticating runtime code (`tools/demo/local_demo.py:1564-1567`).

**Reproduced:** in a scratch copy, swap the `address` and `transactionHash` fields of `DirectExitExecution` and `DirectExitLegacy`, leaving every raw transaction, receipt, and runtime record unchanged. Both `validate_evidence(..., check_sources=True)` and the real fresh `replay` returned success. Replay still reported 32 receipts, 55 readbacks, 11 runtimes, 39 blocks, and verified genesis.

A tampered bundle can therefore claim that the two DirectExit libraries were deployed at each other's addresses by each other's transactions while receiving a successful authentication report. This directly weakens the new four-library evidence gate.

**Required repair:** derive and compare the exact library tuple set from raw evidence. For every required library, require exactly one correctly named stage transaction/receipt, matching transaction hash and `contractAddress`, exactly one same-named runtime record at that address, and the artifact-declared creation/runtime links. Reject duplicates, unknown records, and mismatches. Add this metadata-swap mutation as a permanent verify-and-replay regression.

### IMPORTANT-2: Named runtime identity and Router creation-link metadata fail open

The runtime replay loop compares only each record's `address` and `runtimeCode` pair. It does not establish that the record's `name` identifies that code or reconstruct the code from the named artifact. Router offline validation trusts `routerLinking.verified` and its self-declared count, then compares only the two runtime count fields (`tools/demo/local_demo.py:1463-1474`). It does not authenticate the recorded creation transaction, creation bytecode hash, or constructor arguments.

Two independent scratch mutations reproduced the gap:

1. Keep the names `DirectExitExecution` and `DirectExitLegacy` fixed, but swap their complete address/runtime payloads, including runtime code, hashes, sizes, and link counts. Offline verification and fresh replay both returned success because each address/code pair exists onchain, even though each name now identifies the other library's runtime.
2. Replace `routerLinking.creationBytecodeSha256` with zero, point `creationTransactionHash` at the DirectExitLegacy library transaction, and replace `constructorArgs` with 64 zero bytes. Offline verification and fresh replay both returned success.

The present Router evidence really does contain nine creation and nine runtime links, but the validator does not enforce the recorded creation-link proof it reports. Named source/runtime binding is likewise not fail-closed.

**Required repair:** require the exact expected runtime-name set; recompute each named runtime from its captured artifact with explicit library addresses, masking only declared immutables; recompute runtime hashes and link counts; and bind each name to its deployment receipt. Reconstruct Router linked creation bytecode from the artifact, locate the deployment by the Router receipt address, compare the exact transaction input and constructor arguments, and recompute the creation hash and artifact-declared nine-link count. Add both mutations above as permanent regressions.

## Fresh execution gates

All stock commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` with bytecode writing disabled. Replay used a review-owned scratch evidence copy so repository evidence and its existing replay report remained untouched.

| Gate | Actual result |
|---|---|
| `python3 tools/demo/local_demo.py verify` | Exit 0; `status=success`, **32 receipts**, **55 readbacks** |
| `python3 tools/demo/local_demo.py replay --evidence <owned-scratch>/evidence.json` | Exit 0; fresh owned chain 31337; **32/32 receipts**, **55/55 readbacks**, **11/11 runtimes**, **39/39 post-genesis blocks plus genesis**, `externalRpcUsed=false` |
| `python3 tools/demo/test_local_demo.py -v` | Exit 0; **14/14 passed**, no failures, errors, or skips |
| `python3 -m unittest discover -s tools/tests -v` | Exit 0; **77/77 passed**, no failures, errors, or skips |

The fresh replay authenticated genesis `0x508ab228c823da7a1aedc0fa1cdeb7c587839ea7d77cf91e8ea7d7df4dfbe763` and every recorded block, receipt, historical raw call, and address/runtime pair. These successful gates do not close the annotation-binding findings above.

## Independent current-evidence cross-binding

Separate programmatic assertions, rather than the self-declared evidence flags, confirmed:

- Exactly **32** unique successful receipts with the required stage counts, **55** raw readbacks, **39** sequential post-genesis blocks, and **11** runtime records.
- Exactly four explicitly deployed libraries: `ForecastValidation`, `FiveRangeAllocationExecution`, `DirectExitExecution`, and `DirectExitLegacy`. Each library record currently matches its named stage receipt, deployment address, exact linked creation transaction input, and same-named runtime record.
- `DirectExitLegacy` currently has one creation/runtime link to `FiveRangeAllocationExecution`; the other three libraries have no creation links.
- All **11** recorded runtimes currently match their captured linked artifacts outside declared immutables, with every declared runtime link verified.
- Router creation input currently matches the explicitly linked artifact plus constructor arguments, its creation bytecode hash is correct, and both creation and runtime artifacts declare and contain **nine** links: three `DirectExitExecution`, four `DirectExitLegacy`, and two `FiveRangeAllocationExecution`.
- Hook `0x2C689e43a9Ec380f873E483D9d67b053894C8040` has flags exactly `0x40`, i.e. **AFTER_SWAP only**. Its two creation links, initcode hash, and deployed address match the captured artifact evidence.
- Recomputed PoolId is `0x32c8a3230ae0fe68265ff0a6043c630d4aa08e0ba8fd74b282e1dbbf3aabf826`, matching the actual Hook PoolKey.
- All **27** recorded source hashes exactly match the current source set.

Thus the findings concern fail-open validation of mutated evidence, not an observed forgery or mismatch in the present bundle.

## New adversarial controls and benign controls

All probes used the real validator and real fresh replay entrypoints with current source checking. The unchanged benign control passed offline validation and fresh replay with the full required counts.

| New scratch control | Offline result | Fresh replay result | Assessment |
|---|---|---|---|
| Swap DirectExitExecution/DirectExitLegacy library addresses and transaction hashes only | Accept | Accept, full success report | **FAIL OPEN: IMPORTANT-1** |
| Replace DirectExitLegacy's exact artifact-declared FiveRange runtime link with ForecastValidation and recompute the recorded runtime SHA-256 | Accept | Reject: `runtime code replay mismatch: DirectExitLegacy` | Fail closed at authentication boundary |
| Replace DirectExitLegacy's source hash with the valid hash of DirectExitExecution source | Reject: source hash mismatch | Reject in shared preflight | Fail closed |
| Swap complete DirectExitExecution/DirectExitLegacy runtime payloads while preserving their names | Accept | Accept, full success report | **FAIL OPEN: IMPORTANT-2** |
| Falsify Router creation transaction, creation bytecode hash, and constructor arguments together | Accept | Accept, full success report | **FAIL OPEN: IMPORTANT-2** |

Offline acceptance of the raw runtime-link substitution is not separately classified: fresh replay is the documented raw-chain authenticator and rejected it. The accepted metadata/name swaps are different because neither entrypoint rejects the false identities.

## Startup and process cleanup

The permanent startup-timeout and normal-exit regression tests passed. An additional forced readiness failure launched a real review-owned Anvil child and confirmed:

- `Anvil.__enter__` raised `owned Anvil did not become ready`.
- The child exited with signal 15 (`returncode=-15`) and was reaped.
- Its process group was gone, log handle closed, and loopback port closed.

Final process inspection found **zero Anvil process lines**. No unowned process was signaled.

## Review-target hashes before and after

The following hashes were identical before and after all execution and mutation probes:

| File | SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `b93d158b43d974640d8e3a8cb24cb09498c7fcf29e02782e8f1e3d1d72135701` |
| `tools/demo/test_local_demo.py` | `6dd56612f051f4bf51b0663d8c344e2f120c0c30d7d691dd79025f966b45ba3a` |
| `demo/local/evidence.json` | `7749938c8fdaae6e9dbe1678bebbb6a63ca91f1855a8648ae8aaaf7fd29cda92` |
| `demo/local/replay-report.json` | `57b3804bc50331690284b9abf9b435c8b3d661a2d80aa7838bd706991f924097` |
| `verification/HOOK-6-DEMO-REBIND-01.md` | `2349d9b42018129f1e95082c4679fc3c382b564a67f2de5f948934f146cfecdf` |

No existing repository file was edited. The only retained repository write is this review report. Review-owned scratch evidence, scripts, logs, Anvil outputs, and replay reports were removed. No Git, external network/RPC, credentials, testnet, mainnet, deployment, publication, or submission action occurred.
