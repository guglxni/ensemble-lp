# HOOK-6 local Anvil demo independent evidence re-review 02

## Verdict and scope

**CHANGES REQUIRED for the current local-demo preparation workspace. Not approved yet.** There are **0 CRITICAL, 1 IMPORTANT, and 0 MINOR** current findings. The original IMPORTANT-1, IMPORTANT-2, and MINOR-1 repairs are closed, and no new fail-open class was found in the repaired decoded-annotation, event/allocation/position, or block/receipt linkage paths.

The remaining blocker is source/evidence synchronization, not a reproduced authentication bypass: the unmodified stock `verify`, `replay`, and 13-test commands currently reject `protocol/src/libraries/ReturnAccounting.sol` because its current bytes differ from the evidence's recorded source hash. Chain-only diagnostics isolated that one stale source gate and otherwise passed, but those diagnostics are not a substitute for a clean stock run.

This review is limited to local-demo preparation. It grants no vault/deposit/exit approval, production security approval, testnet or mainnet approval, publication approval, or submission approval. Vault, deposit, and exit were not simulated.

## Current blocker

### IMPORTANT-1 — Current evidence is stale relative to the recorded source tree

The evidence records 23 source hashes. Exactly one current file differs, and none is missing:

| File | Evidence-recorded SHA-256 | Current SHA-256 |
|---|---|---|
| `protocol/src/libraries/ReturnAccounting.sol` | `b8539e0fc58b70c7a11f34b974c24b5ac3c164775a5d57a62233c42429144c02` | `4db7149cfb6d5b8b244069bf45c633b2c72cd3edc0fcc7de44d3c73f8ecf9580` |

Actual unmodified command results from `/Users/aaryanguglani/Projects/ensemble-lp`:

- `python3 tools/demo/local_demo.py verify`: exit 1, `source hash mismatch: protocol/src/libraries/ReturnAccounting.sol`.
- `python3 tools/demo/local_demo.py replay --evidence <owned-scratch>/evidence.json`: exit 1 at the same source gate before starting replay.
- `python3 tools/demo/test_local_demo.py -v`: exit 1; 13 tests ran with 2 failures and 1 error. The benign fresh replay errored at the source gate, and the wrong-runtime-link and missing-raw-log controls received that source error instead of their expected replay mismatch. The other controls passed.

**Required action:** after source writers quiesce, regenerate the local evidence and replay report with the actual runner, then rerun all three stock commands without any bypass. Do not approve a hand-edited source-hash refresh.

## Chain-only isolation diagnostics

To determine whether the stale source binding concealed a verifier defect, I repeated the diagnostics with only `check_sources` disabled in memory. Repository files and test code were not edited; raw transactions, receipts, blocks, readbacks, runtime code, and every recomputation check remained unchanged.

- Benign offline recomputation passed.
- Benign fresh owned-Anvil replay returned `status=success`, chain ID 31337, **30 replayed receipts, genesis verified, 37 verified post-genesis blocks, 55 verified historical readbacks, and 9 verified runtime contracts**, with `externalRpcUsed=false`.
- All **13 regression tests passed**, with no failures, errors, or skips.

These results establish that the current stock failure is the source-integrity gate doing its job. They do not make the stale evidence eligible for approval.

## Original findings closed

### Original IMPORTANT-1: decoded and derived annotations

Closed. The shared preflight used by offline validation and replay now:

- Recomputes all **55** decoded stage annotations from their raw historical `eth_call` results and compares the complete annotation structure, rejecting missing, extra, duplicate, unknown, or mismatched records.
- Redecodes the complete allocation request and plan ABI and reconstructs all 9 collected event groups, 14 collected events, and 10 position annotations from raw receipts/calls.
- Cross-binds active-set and allocation-evidence hashes across Router, Hook, PolicyRecord, historical reads, and allocation events.
- Recomputes epoch-outcome and final-roster WAD sums and binds them to `EpochScored`.

The four original fail-open annotation mutations and the altered raw final-roster control all rejected in the isolated 13-test run.

### Original IMPORTANT-2: genesis, blocks, and receipt linkage

Closed. Offline validation now checks sequential block numbers, parent links, timestamps, transaction membership and indexes, and transaction/receipt `blockHash` binding. Fresh replay compares the actual genesis hash/number/parent/timestamp and every actual post-genesis block hash, parent, number, timestamp, and transaction list. Receipt normalization includes `blockHash`.

The original altered-genesis and altered-block controls rejected. The benign chain-only replay authenticated the recorded genesis `0xb251c5fe6d47f62468e8e61eacef64d550dd211908a5f1054c74cce4c485e4fa`, all 37 blocks, and all 30 receipts.

### Original MINOR-1: startup-failure cleanup

Closed. In an independent induced readiness-timeout check, a real owned Anvil child was started while RPC readiness was forced to fail and the deadline was forced to expire. `__enter__` raised `owned Anvil did not become ready`; the child exited with signal 15 (`returncode=-15`), was reaped, its process group was gone, and its log handle was closed. The permanent fake-child startup-timeout and normal-exit regressions also passed. A final process check found no remaining Anvil process.

## New independent mutation controls

These are newly created reviewer controls, not reruns of the repair receipt's mutations. Because the stock source gate currently stops every replay first, these targeted diagnostics used the same chain-only in-memory bypass described above.

| New control | Offline chain-only result | Fresh replay chain-only result | Assessment |
|---|---|---|---|
| Add `finalize:reviewer-forged-extra` to decoded stage annotations with no corresponding raw readback | Reject: decoded annotations do not match every raw result | Reject in shared preflight | **FAIL CLOSED** |
| Increment both the raw `open-commit:config` final ABI word and decoded `tickSecondsPackingSafety`, keeping raw and decoded annotations mutually consistent | Accept as internally consistent | Reject: `readback mismatch: open-commit:config` | **FAIL CLOSED end-to-end**; offline verification correctly does not claim to authenticate uncrossreferenced raw chain data |
| Replace only the first receipt's `blockHash` with zero, leaving its transaction and block record unchanged | Reject: transaction/receipt block-hash mismatch | Reject in shared preflight | **FAIL CLOSED** |
| Replace genesis `parentHash` with `0x11...11` | Accept as internally consistent | Reject: replayed genesis hash/number/parent/timestamp mismatch | **FAIL CLOSED end-to-end** |

The coordinated raw-plus-decoded control is important: simply making annotations self-consistent does not bypass fresh replay. The receipt-only control reaches the new receipt/block linkage directly rather than relying on the prior whole-block-hash mutation.

## Evidence counts and integrity

The reviewed evidence contains genesis plus 37 blocks, 30 successful receipts, 55 raw readbacks and 55 decoded stage annotations, 9 runtime records, 9 event groups containing 14 events, 5 post-apply and 5 post-removal position annotations, 16 recorded commands, and 23 source hashes. Fresh chain-only replay authenticated the raw chain records at the exact requested counts.

Review-target hashes were unchanged before and after all checks:

| File | Before and after SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `805e6de457b2fde7cfe2d8d86ed0cecee36fb0eebdcce6b68540a79117137e0a` |
| `tools/demo/test_local_demo.py` | `1a4e6bebf0d4390a1b15d98b8636636d42a48cb34f2737f4040e7e65e8302e17` |
| `demo/local/evidence.json` | `3054d8527ee5a96f1f4d621c0b6dc5374a592aeeeb5785fce2b387d5b7497f1d` |

No production, protocol-test, demo-runner, demo-test, or existing evidence file was edited. No Git, external network/RPC, credentials, testnet, mainnet, publication, or submission action was used. Review-owned scratch directories were removed, and no review-owned Anvil process remains.

## Approval gate

Local-demo preparation can be approved once the evidence is genuinely regenerated against a quiescent source tree and the unmodified stock offline verify, fresh replay, and all 13 regression tests pass. The repaired authentication and cleanup logic itself passed this re-review; the current stale source binding remains the sole reproduced IMPORTANT blocker.
