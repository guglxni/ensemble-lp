# HOOK-6 local Anvil demo independent evidence review

## Verdict and scope

**CHANGES REQUIRED for the local-demo preparation scope.** There are **0 CRITICAL, 2 IMPORTANT, and 1 MINOR** findings. The captured original execution is genuine local chain-31337 evidence and its original annotations independently checked out, but the verification/replay harness does not fail closed for several mutated evidence fields. It therefore does not yet satisfy the requested negative-control gate.

This is not final HOOK-6 approval, deployment approval, production security approval, testnet evidence, publication approval, or submission approval. Vault, deposit, and exit remain pending and were not simulated.

## Independent execution

Commands were run from `/Users/aaryanguglani/Projects/ensemble-lp` with Foundry/Anvil `1.5.0-stable` and Python 3.12.6:

```sh
python3 tools/demo/local_demo.py verify
python3 tools/demo/local_demo.py replay --evidence <owned-scratch>/evidence.json
```

The replay used a scratch copy of the original evidence so the existing evidence and replay report remained read-only. Results:

- Offline verification: exit 0, `status=success`, 30 receipts, 55 readbacks.
- Fresh owned-Anvil replay: exit 0, chain 31337, 30/30 receipts, 37/37 blocks, 55/55 historical readbacks, 9/9 runtime deployments, `externalRpcUsed=false`.
- A separate fresh-chain audit also compared the genesis hash and all 37 actual block hashes: all matched. The stock replay does not make this comparison; see IMPORTANT-2.
- All 55 decoded stage annotations were independently recomputed from their raw historical `eth_call` results with no mismatches. The request/plan ABI and all nine collected event groups also matched the raw records.

## Original evidence confirmed

Independent checks, rather than only the builder's summary, confirmed:

- **Receipts and blocks:** exactly 30 unique successful receipts with the expected count at every stage; 37 sequential blocks; every transaction appears exactly once in the recorded block order; receipt block numbers and transaction indexes match.
- **Runtime and linking:** all nine deployed runtimes match the preserved linked artifacts outside artifact-declared immutable bytes. Router has exactly three `FiveRangeAllocationExecution` links; Hook and Scoring each have exactly two `ForecastValidation` links. Every actual link slot contains the recorded deployed library address.
- **CREATE2 hook permissions:** the recorded factory input is exactly the mined salt plus the actual initcode. Recomputed initcode hash and CREATE2 address match the deployed Hook `0x96ae8f9bc52812720F01CB604fF8c6e888C3c040`; address flags are exactly `0x40`. `getHookPermissions()` sets only `afterSwap`, and the constructor calls `Hooks.validateHookPermissions`.
- **Real two-party lifecycle:** the two commit transactions originate from Alice and Bob with `commit(bytes32)` calldata; the two reveals originate from Alice and Bob with reveal calldata. Commitments are nonzero, both reveals are valid, and the two-valid cohort locks.
- **Five real positions:** all five planned Router-owned positions have nonzero post-apply liquidity equal to the plan. Five positive PoolManager `ModifyLiquidity` events match each salt, bounds, Router sender, and positive delta. Five negative removal events exactly match full liquidity removal, and every post-removal position read is zero.
- **Opposite swaps and occupancy:** actual swap-router calldata is `zeroForOne=true, amountSpecified=-1e18` followed by `zeroForOne=false, amountSpecified=2e18`. Observed ticks chain `-120 -> -121 -> -120`. The close cursor equals the exclusive observation end, swap count is two, and elapsed bins `[0,0,100,0,0]` sum to the full 100-second observation.
- **Scoring/finalization:** final state is FINALIZED; both curator scores and the epoch score are available; epoch outcome and new roster weights each sum to WAD. The original weights are `534279664639595977` and `465720335360404023`.
- **Removal and reset/reopen:** Router marks the allocation inactive, epoch 2 reopens in COMMIT with an empty active set, and finalized epoch-1 state, score, set hash, and allocation evidence remain available.
- **Broadcast/log completeness:** the 12 Forge script broadcast files match evidence transaction order; the two library deployments are retained as command JSON logs. All 16 recorded commands exited zero and have stdout/stderr files.
- **Claims boundary:** evidence explicitly marks vault, deposit, exit, testnet, and submission pending. No vault/exit simulation or testnet/mainnet claim was found in the demo runner or final evidence.

## IMPORTANT findings

### IMPORTANT-1 — Replay trusts decoded and derived annotations instead of authenticating them

`Reader.call` records both raw results and decoded `stageReadbacks` (`tools/demo/local_demo.py:567-578`), and allocation/position/event annotations are added separately. However, `validate_evidence` (`1140-1190`) performs only selected structural checks, while `replay` (`1241-1248`) compares raw historical call results and runtime code without recomputing the decoded annotations or collected event/position/allocation summaries.

The following mutated copies were accepted by **both** `verify` and full `replay` (both exit 0):

- Set `allocation.allocationEvidenceHash` equal to `activePositionSetHash`, contradicting the authentic apply readbacks.
- Add one to a decoded epoch-score bin and a decoded final roster weight, making both sums invalid while leaving raw readbacks unchanged.
- Add one to a planned position's liquidity and its post-apply position annotation.
- Remove one collected removal `ModifyLiquidity` annotation while leaving the authentic receipt unchanged.

Thus a replay report can say `status=success` while trusted-looking decoded evidence is false. This does **not** indicate that the original annotations are false; the independent recomputation above found them correct. It means the harness does not protect consumers of a mutated evidence bundle.

**Required fix:** during verification/replay, deterministically recompute every decoded stage annotation from its raw result; redecode request/plan ABI; reconstruct position reads and collected events from receipts/raw calls; and cross-check active-set/allocation hashes across Router, Hook, PolicyRecord, and event data. Validate score and weight sums from the recomputed records. Add the four fail-open cases above as permanent negative controls.

### IMPORTANT-2 — `verifiedBlocks=37` does not include block-hash verification

The replay loop checks block timestamps, transaction lists, and final block number (`1218-1240`), but never compares `actual_block["hash"]` with the recorded hash. `normalize_receipt` (`1132-1137`) also omits `blockHash`, and the genesis hash is not compared.

A control with `blocks[0].hash` replaced by `0x0000...0000` passed both `verify` and full `replay`, which still reported 37 verified blocks. This contradicts the README's claim that replay fails on any block mismatch.

**Required fix:** compare genesis and every replayed block hash, include expected/actual receipt `blockHash` binding, and retain the altered-block-hash control. The original hashes are not in doubt: the separate independent audit matched genesis and all 37 block hashes.

## MINOR finding

### MINOR-1 — Anvil startup-timeout path can bypass process cleanup

`Anvil.__exit__` terminates the owned process group (`427-439`), but readiness failures raise inside `Anvil.__enter__` (`403-425`). Python does not call `__exit__` when `__enter__` raises, so a live but unready Anvil can survive the 30-second timeout. This is source-derived and was not triggered in the successful runs.

**Suggested fix:** wrap startup/readiness in `try/except` and terminate the owned process group before re-raising, or move startup into a context manager whose cleanup is guaranteed on entry failure.

## New mutated-evidence controls

These are new controls, not reruns of the builder's four. “Fail closed” means the offline check or mandatory fresh replay rejected the bundle.

| Control | `verify` | `replay` | Outcome |
|---|---:|---:|---|
| Wrong Hook permission flags (`0x80`) | 1: AFTER_SWAP evidence rejected | Not needed | **FAIL CLOSED** |
| Wrong actual Router runtime library link | 0 | 1: Router runtime mismatch | **FAIL CLOSED by replay** |
| Missing raw removal `ModifyLiquidity` log and annotation | 0 | 1: removal receipt mismatch | **FAIL CLOSED by replay** |
| Altered raw final-roster historical readback | 0 | 1: `finalize:roster` mismatch | **FAIL CLOSED by replay** |
| Allocation evidence hash changed to active-set hash | 0 | 0 | **FAIL OPEN — IMPORTANT-1** |
| Altered decoded score/weight sums | 0 | 0 | **FAIL OPEN — IMPORTANT-1** |
| Altered plan/position liquidity annotations | 0 | 0 | **FAIL OPEN — IMPORTANT-1** |
| Missing collected removal-event annotation only | 0 | 0 | **FAIL OPEN — IMPORTANT-1** |
| Altered recorded block hash | 0 | 0 | **FAIL OPEN — IMPORTANT-2** |

The benign original passed both commands. The first four controls demonstrate active permission, runtime, receipt-log, and raw-readback checks. The five accepted mutations prevent approval under the requested fail-closed standard. Also, `verify` alone is not a full evidence authenticator: replay is required to catch raw runtime, receipt, and readback mutations.

## Runner security and cleanup assessment

- RPC construction is fixed to `http://127.0.0.1:<chosen-port>`; there is no RPC URL option. Forge stages use `--offline`, and recorded RPC arguments are loopback only.
- The runner uses Anvil's unlocked public test accounts and `--unlocked`; no private keys, credentials, keystores, or signing secrets were used or read. Environment scrubbing removes recognized key/mnemonic/RPC variables, and only `LOCAL_*` environment values are recorded.
- Anvil is started with `--host 127.0.0.1`, chain ID 31337, Cancun, its own process group, and normal exit cleanup. The startup-timeout exception is the MINOR-1 caveat.
- No transaction hashes are hardcoded in the Python runner; hashes come from Forge output and live loopback RPC receipts.
- No external network/RPC, testnet, mainnet, Git, production source edit, credential, publication, or submission action was used in this review.
- All review-owned Anvil processes and scratch artifacts were removed after the checks; no Anvil process remained.

## Approval gate

Re-review can approve the local-demo preparation only after IMPORTANT-1 and IMPORTANT-2 are fixed, the five fail-open mutations reject closed, the benign original and existing fail-closed controls still pass, and cleanup is reconfirmed. MINOR-1 should also be fixed to support the README's unconditional cleanup claim.
