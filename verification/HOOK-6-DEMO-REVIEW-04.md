# HOOK-6 demo independent final authentication review 04 for HOOK-5B

## Verdict and scope

**APPROVED for local core-demo preparation: 0 CRITICAL, 0 IMPORTANT, 0 MINOR findings.** The two prior rebind findings are closed for the current bundle. The fifth library, `DirectExitEvidenceLib`, is explicitly deployed and authenticated; all named runtimes are recomputed from the exact captured artifacts; and Router creation input, hash, constructor arguments, and link counts fail closed under mutation.

This approval covers only the owned local-Anvil core demo, offline internal-consistency/source checks, fresh-chain replay authentication, regression controls, and cleanup. It does not execute or approve Vault deposits/exits, production security, testnet or mainnet deployment, publication, or submission.

`verification/HOOK-6-DEMO-REPAIR-03.md`, `verification/HOOK-6-DEMO-REPAIR-02.md`, and `verification/HOOK-6-DEMO-REBIND-REVIEW.md` were read for context. All execution and recomputation below were performed independently against the current inputs.

## Fresh execution gates

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` with bytecode writing disabled. Fresh replay used a review-owned scratch evidence/artifact copy, leaving the retained replay report untouched.

| Gate | Actual result |
|---|---|
| `python3 tools/demo/local_demo.py verify` | Exit 0; `status=success`, **33 receipts**, **55 readbacks** |
| `python3 tools/demo/local_demo.py replay --evidence <owned-scratch>/evidence.json` | Exit 0; owned chain 31337; **33/33 receipts**, **55/55 readbacks**, **12/12 runtimes**, **40/40 post-genesis blocks plus genesis**, `externalRpcUsed=false` |
| `python3 tools/demo/test_local_demo.py -v` | Exit 0; **17/17 passed**, no failures, errors, or skips |
| `python3 -m unittest discover -s tools/tests -v` | Exit 0; **77/77 passed**, no failures, errors, or skips |

The fresh replay compared actual transaction hashes, normalized receipts including `blockHash` and logs, historical raw calls, runtime code, genesis, and every block's number/hash/parent/timestamp/transaction list. Offline verification remains internal consistency plus source integrity, not standalone authentication of an arbitrary chain hash.

## Independent deployment and artifact recomputation

A separate review-owned implementation, rather than the validator's `link_object`/`runtime_check` helpers, reconstructed link references, immutable masks, creation inputs, runtime hashes, and constructor arguments. It confirmed:

- **33** unique successful receipts with the exact required stage counts, **55** raw readbacks, **40** sequential post-genesis blocks plus genesis, and **12** named runtime records.
- Exact **12-name artifact set** and **12/12 SHA-256 matches**: five libraries, PoolManager, TokenA, TokenB, EnsembleRouter, EnsembleScoring, EnsembleHook, and LocalSwapRouter.
- Exact **12-name runtime set**. Every runtime matches its named linked artifact outside artifact-declared immutable spans; every declared link matches the recorded library address; recorded addresses, lengths, SHA-256 hashes, link counts, immutable-mask counts, and final-block numbers recompute exactly.
- **28/28 recorded source hashes** match current files.

| Library | Named stage receipts | Creation/runtime links independently recomputed | Deployment identity |
|---|---:|---:|---|
| `ForecastValidation` | 1 | 0 / 0 | Stage tx, receipt address, exact creation input, and same-named runtime match |
| `FiveRangeAllocationExecution` | 1 | 0 / 0 | Same complete binding match |
| `DirectExitExecution` | 1 | 0 / 0 | Same complete binding match |
| `DirectExitLegacy` | 1 | 1 / 1 | FiveRange link and complete binding match |
| `DirectExitEvidenceLib` | 1 | 0 / 0 | `0xDc64a140Aa3E981100a9becA4E685f962f0cF6C9`; tx `0x071ce58c1d2df200f58488e146068c3d2482e506199c8b64828c590b5cc75b3d`; complete binding match |

Router reconstruction independently confirmed:

- Exactly one core deployment at `0x2279B7A0a67DB372996a5FaB50D91eAA73d2eBe6`, transaction `0x6d1482de97b73ef0ecad876ac2bd404c2e1dc48fb9d47aafba4a6eee983d1cff`.
- **10 creation links and 10 runtime links**, derived from the captured Router artifact and verified at their declared spans.
- Exact linked creation input plus ABI-encoded PoolManager/owner constructor arguments: `0x0000000000000000000000005fc8d32690cc91d4c39d9d3abcbd16989f875707000000000000000000000000f39fd6e51aad88f6f4ce6ab8827279cfffb92266`.
- Linked creation-bytecode SHA-256 `24e7184aff413a8f2042e5f25121386a508cca42eaf5c804f2ba4a4ee68aba53`, matching the raw transaction and `routerLinking` record.

Independent Keccak/CREATE2 recomputation also confirmed Hook `0xb431817706030353b0d299da07499E7842Ec4040`, initcode hash `0xe89c19f9df38099a20c9dc6cfeb6299bf812b4fa3d0c7ffaaa5cecc0fa6d1cd5`, exact factory input, and flags `0x40` (**AFTER_SWAP only**). Recomputed PoolId is `0xb66b8a6309c916263eb6561b4abf8f6e2eb2a9100b24c44732d5dc6be9a78612`.

## New adversarial mutations and benign controls

Three new scratch mutations used the real public validator and replay entrypoints with current source checking. The unchanged benign control passed offline verification and another fresh replay with the full **33/55/12/40+genesis** counts. Mutant replay calls rejected in the shared preflight, before starting a replacement chain.

| New mutation | Offline result | Replay entrypoint result | Assessment |
|---|---|---|---|
| Replace only `DirectExitEvidenceLib.transactionHash` with the valid DirectExitExecution deployment hash, leaving its address unchanged | Reject: `library transaction hash/stage mismatch: DirectExitEvidenceLib` | Same rejection | **FAIL CLOSED** at named deployment-stage binding |
| Preserve the `DirectExitEvidenceLib` runtime name but substitute DirectExitExecution's complete address/code/metadata payload | Reject: `DirectExitEvidenceLib runtime length mismatch` | Same rejection | **FAIL CLOSED** at named runtime/artifact identity |
| Flip a non-link byte in the captured Router creation artifact and honestly recompute `artifactHashes.EnsembleRouter` to `f5ffbec04f5becda173ff3c1d2078de8ea107d20b215573e89721249642ee437` | Reject: `Router creation input does not match captured linked artifact and constructor args` | Same rejection | **FAIL CLOSED** at Router creation binding even with a valid mutant artifact hash |

These are new controls, not reruns of the permanent DirectExitExecution/DirectExitLegacy swaps, exit-library removal test, or falsified Router annotation test. The permanent 17-test suite also passed all of those earlier controls and the wrong-runtime-link, raw/decoded, event, block/genesis, permission, and cleanup regressions.

## Startup and process cleanup

In addition to the passing permanent startup-timeout and normal-exit tests, an independent forced readiness failure launched a real review-owned Anvil child and confirmed:

- `Anvil.__enter__` raised `owned Anvil did not become ready`.
- The child exited with signal 15 (`returncode=-15`) and was reaped.
- Its process group was gone, log handle closed, and loopback port closed.

Final process inspection found **zero Anvil process lines**. No unowned process was signaled.

## Review-target hashes before and after

All four immutable inputs were identical before and after verification, replay, independent recomputation, and mutation probes:

| File | SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `d705ec0286b5e3b8b9b851ba1cba0e1d7901113efebcf18df4a99322fe456d03` |
| `tools/demo/test_local_demo.py` | `8adb37ebd881018ca5365716ed120442af97b7d0b14c096779f65baa5728b151` |
| `demo/local/evidence.json` | `0b548bb18e3d1bf2beefa75c4ace5319a5028b778b51b69677aef4c546baccbb` |
| `demo/local/replay-report.json` | `cf2ed1ff8e82b99d3a6c4b675683001dcc06e394334d698815759afed53ff499` |

No existing repository file was edited. The only retained repository write is this review report. Review-owned scratch evidence, artifacts, scripts, logs, Anvil outputs, and replay reports were removed. No Git, external network/RPC, credentials, testnet, mainnet, deployment, publication, or submission action occurred.
