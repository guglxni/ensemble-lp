# HOOK-6 local Anvil demo independent evidence re-review 03

## Verdict and scope

**APPROVED for local-demo preparation.** There are **0 CRITICAL, 0 IMPORTANT, and 0 MINOR findings** in the reviewed regenerated evidence and verifier paths. The REVIEW-02 source/evidence blocker is closed: the regenerated evidence now records the current `ReturnAccounting.sol` bytes, and all 23 recorded source hashes match the current tree.

This approval is limited to the owned local Anvil demo, its offline internal-consistency checks, fresh-chain authentication, regression controls, and cleanup behavior. It grants no vault/deposit/exit approval, production security approval, testnet or mainnet approval, publication approval, or submission approval. Vault, deposit, and exit were not simulated.

The prior `HOOK-6-LOCAL-DEMO-REVIEW-02.md` and `HOOK-6-LOCAL-DEMO-REPAIR-01.md` were read for context. No result bound to the stale evidence hash `3054d852...` was reused as current execution evidence.

## Fresh stock execution gates

All commands ran unmodified from `/Users/aaryanguglani/Projects/ensemble-lp` with Python 3.12.6 and Foundry/Anvil `1.5.0-stable`. Replay used a review-owned scratch copy so the repository evidence and replay report remained untouched.

| Gate | Actual result |
|---|---|
| `python3 tools/demo/local_demo.py verify` | Exit 0; `status=success`, **30 receipts**, **55 readbacks** |
| `python3 tools/demo/local_demo.py replay --evidence <owned-scratch>/evidence.json` | Exit 0; fresh owned chain 31337; **30/30 receipts**, **55/55 historical readbacks**, **9/9 runtime contracts**, **37/37 post-genesis blocks**, genesis verified, `externalRpcUsed=false` |
| `python3 tools/demo/test_local_demo.py -v` | Exit 0; **13/13 tests passed**, no failures, errors, or skips (`Ran 13 tests in 4.802s`, `OK`) |
| `python3 -m unittest discover -s tools/tests -v` | Exit 0; **77/77 helper tests passed**, no failures, errors, or skips (`Ran 77 tests in 1.178s`, `OK`) |

The fresh replay authenticated the regenerated genesis `0x72972b17cdac4ff79ccd42e23aedf0166ecbf9858c59abc8f0c7c65e82a1f7ea` and every recorded post-genesis block, receipt, historical raw call result, and runtime deployment at the required counts.

## Evidence integrity and recomputation

Independent enumeration confirmed:

- Schema `ensemblelp-local-anvil-evidence/v1`, `status=success`, chain ID 31337, and no failed steps accepted by the verifier.
- Exactly **30** unique successful receipts with the expected per-stage counts.
- Exactly **55** raw readbacks and **55** decoded stage annotations.
- Genesis plus exactly **37** sequential post-genesis blocks; final block number 37.
- Exactly **9** runtime records.
- **9** collected event groups containing **14** events, **10** position annotations, and **16** recorded commands.
- Exactly **23** recorded source hashes, with **zero missing or mismatched current files**.

Source inspection and execution confirmed that offline verification and replay share the same preflight. It redecodes every raw readback, reconstructs allocation/position/event annotations, cross-binds allocation and active-set hashes, recomputes scoring/roster sums, and checks block/transaction/receipt linkage. Fresh replay additionally compares actual genesis, block hashes/parents/numbers/timestamps/transaction lists, normalized receipts including `blockHash`, raw historical readbacks, and runtime code. Offline verification remains correctly labeled as internal consistency plus source integrity, not standalone authentication of uncrossreferenced raw chain data.

## New independent adversarial controls

These controls were newly created in review-owned scratch; they are not reruns of the repair receipt's mutation set. Each used the real verifier/replay entrypoints and current source checking. The unchanged benign control passed both offline validation and another fresh replay with 30 receipts, 55 readbacks, 9 runtimes, 37 blocks, verified genesis, and no external RPC.

| New control | Offline result | Fresh replay result | Assessment |
|---|---|---|---|
| **Raw-only lock-roster mutation:** change both raw `lock:roster` weights by `+1`/`-1`, preserving WAD, but leave decoded annotations unchanged | Reject: `decoded stage annotations do not match every raw eth_call result` | Reject in shared preflight with the same error | **FAIL CLOSED**; raw-vs-decoded recomputation is active |
| **Coordinated raw+decoded lock-roster mutation:** change raw and decoded weights together to `500000000000000001` / `499999999999999999`, preserving WAD and the recorded roster hash | Accept as internally consistent | Reject after actual chain execution: `readback mismatch: lock:roster` | **FAIL CLOSED end-to-end**; self-consistent forged annotations do not bypass fresh authentication |
| **Coordinated cross-block receipt linkage mutation:** for transaction `0xc5017e7ee62d2080a3c5d1f898b3c69f10f1b0d3b88608f20122e1491e0f791e` in block 1, replace both transaction and receipt `blockHash` with the valid nonzero sibling block-2 hash while leaving membership, indexes, and block records unchanged | Reject: `transaction/receipt block hash mismatch` | Reject in shared preflight with the same error | **FAIL CLOSED**; linkage does not rely on a zero/malformed hash or a receipt-only mismatch |

The coordinated raw+decoded control's offline acceptance is expected and is not a finding: the raw value remains internally decodable but is not authenticated until fresh replay. Replay rejected it at the exact mutated historical readback.

## Startup-failure and normal cleanup

The permanent 13-test suite's startup-timeout and normal-exit controls both passed. I also independently induced a startup timeout with a **real owned Anvil child**, rather than only the permanent fake-child control:

- `Anvil.__enter__` raised `owned Anvil did not become ready` under forced readiness failure and deadline expiry.
- Owned PID 22052 exited with signal 15 (`returncode=-15`) and was reaped.
- Its process group was gone, its log handle was closed, and loopback port 65276 was closed.

Final process inspection found **zero Anvil process lines**. No unowned process was signaled.

## Review-target hashes before and after

All four immutable inputs were identical before and after every check:

| File | Before and after SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `805e6de457b2fde7cfe2d8d86ed0cecee36fb0eebdcce6b68540a79117137e0a` |
| `tools/demo/test_local_demo.py` | `1a4e6bebf0d4390a1b15d98b8636636d42a48cb34f2737f4040e7e65e8302e17` |
| `demo/local/evidence.json` | `2714b4292e1570b488a6924515c969680ed30fd1bd6c7b28cf8a1966d70571c8` |
| `protocol/src/libraries/ReturnAccounting.sol` | `4db7149cfb6d5b8b244069bf45c633b2c72cd3edc0fcc7de44d3c73f8ecf9580` |

No existing repository file was edited. The only repository write is this review report. Review-owned scratch copies, mutation bundles, scripts, logs, and replay reports were removed. No Git, external network/RPC, credentials, testnet, mainnet, publication, deployment, or submission action was used.
