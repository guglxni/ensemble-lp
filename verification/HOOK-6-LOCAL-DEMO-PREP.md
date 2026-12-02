# HOOK-6 local Anvil demo preparation receipt

## Outcome and authority boundary

A real EnsembleLP lifecycle was executed on an owned, loopback-only Anvil chain using the immutable accepted-protocol snapshot. This is **local chain-31337 execution and replay evidence only**. No external RPC, testnet, mainnet, credentials, private keys, publication, deployment submission, or hackathon submission was used.

Vault, deposit, and exit remain **pending**. They were not simulated. Owner-supplied marks are explicit demo inputs, not oracle or calibration evidence. The two ERC20 fixtures are publicly mintable local MockERC20 tokens; PoolManager and the EnsembleLP protocol contracts are the real pinned sources.

## Reproduce and verify

From the repository root:

```sh
python3 tools/demo/local_demo.py run
python3 tools/demo/local_demo.py verify
python3 tools/demo/local_demo.py replay
```

The runner chooses a free loopback port, starts Anvil in its own process group, and terminates that group on success or failure. It has no RPC URL or credential option. `verify` validates the evidence and source hashes. `replay` starts a fresh owned Anvil with the captured genesis timestamp and compares every transaction hash, receipt, log, block, historical call, and runtime deployment.

Focused Solidity checks run in the snapshot, not against the ongoing workspace:

```sh
cd protocol
forge fmt --check script/LocalDemo.s.sol
forge test --offline --match-path test/integration/FiveRangeAllocationLifecycle.t.sol
forge test --offline --match-path test/integration/ScoringLifecycle.t.sol
forge test --offline --match-path test/integration/OccupancyLifecycle.t.sol
```

Results: formatting passed; 12 five-range, 14 scoring, and 10 occupancy tests passed, for 36/36 focused tests. No workspace-wide Forge suite was run. Build logs retain existing lint warnings/notes; this receipt does not claim lint-clean source.

## Final execution evidence

Primary artifacts:

- `demo/local/evidence.json`: schema `ensemblelp-local-anvil-evidence/v1`, 30 successful receipts, 37 blocks, 55 historical JSON-RPC readbacks, full transactions/receipts/logs, decoded state, exact commands, and 18 source hashes.
- `demo/local/replay-report.json`: successful fresh-chain replay of 30/30 receipts, 37/37 blocks, 55/55 readbacks, and 9/9 runtime deployments; `externalRpcUsed=false`.
- `demo/local/broadcast/`: unmodified per-stage Forge broadcast files.
- `demo/local/logs/`: stdout/stderr for the 16 final commands.
- `demo/local/artifacts/`: preserved unlinked deployment artifacts used for link verification.
- `demo/local/hook-initcode.txt`: exact linked hook creation bytecode and constructor arguments.

All final receipts have status `0x1`; `failedSteps` is empty. The snapshot manifest SHA-256 is `2db32b53d6f774ed016e87e86bda9f79f81c5ebcaf8b1ecb98e23ad306c28547`; all 1,044 listed files matched before and after execution. The final run's Anvil port was confirmed closed after cleanup.

### Receipt counts

| Stage | Successful receipts |
|---|---:|
| ForecastValidation library | 1 |
| FiveRangeAllocationExecution library | 1 |
| PoolManager, two tokens, Router, Scoring | 5 |
| CREATE2 hook, setHook, swap router | 3 |
| Initialize, open, two commits | 4 |
| Begin reveal, two reveals | 3 |
| Lock cohort | 1 |
| Four capital mints and five-range apply | 5 |
| Opposite-direction swaps | 1 + 1 |
| Close | 1 |
| Finalize and score | 1 |
| Full five-range removal | 1 |
| Reset and reopen | 2 |
| **Total** | **30** |

### Deployed identities and linking

| Contract | Address |
|---|---|
| ForecastValidation | `0x5FbDB2315678afecb367f032d93F642f64180aa3` |
| FiveRangeAllocationExecution | `0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512` |
| PoolManager | `0x9fE46736679d2D9a65F0992F2272dE9f3c7fa6e0` |
| token0 / token1 | `0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9` / `0xDc64a140Aa3E981100a9becA4E685f962f0cF6C9` |
| EnsembleRouter | `0x5FC8d32690cc91D4c39d9d3abcBD16989F875707` |
| EnsembleScoring | `0x0165878A594ca255338adfa4d48449f69242Eb8F` |
| EnsembleHook | `0x96ae8f9bc52812720F01CB604fF8c6e888C3c040` |
| LocalSwapRouter | `0x8A791620dd6260079BF849Dc5567aDC3F2FdC318` |

Router's actual creation input and runtime contain three verified `FiveRangeAllocationExecution` links. Hook creation/runtime contain two verified `ForecastValidation` links; Scoring runtime also has two verified ForecastValidation links. Runtime comparisons allow only declared immutable-reference bytes to differ.

The hook was mined from the actual Solidity-probed initcode using the default CREATE2 factory `0x4e59b44847b379578588920cA78FbF26c0B4956C`:

- Salt: `0x0000000000000000000000000000000000000000000000000000000000000d24`
- Initcode Keccak-256: `0x7178a68e85352e68fcf946b4b1e36bb80b0afebb26ce8cf0e3433e762d5083ad`
- Predicted and deployed address: `0x96ae8f9bc52812720F01CB604fF8c6e888C3c040`
- Address flags: `0x40` (`AFTER_SWAP_FLAG` only)
- Factory transaction: `0xbbd6f75811a08ffaeb57af90eb047c05288f4e93266dc42e4f8ac079d810da52`, block 8
- The factory input exactly matches the mined salt plus recorded initcode.

The initialized PoolId is `0xe411c0a55cbff7a0094ce7058264e2c96c6a77042551a1d7f2141952f6b9925e`; the opening slot0 tick is `-120`.

### Lifecycle and state evidence

- Commitments: Alice `0x821e00dc4ca2089cd0c1c8bd5ae9ec15b8e0a1305fcd6b246212f03c3597f368`; Bob `0x8435f4666f98b5ef34a9e7d74119ffc12351dbfd69693e8c4b779c4e7157c0c6`. Both reveals are valid and the two-valid cohort locked.
- Apply transaction: `0xe6df5b05d75484d179e6afb78c9f67cb3dc2511e333d4c51d8bd8f25993c1a84`, block 26.
- Active-position-set hash: `0x64a37380675bd0cd55f071b7c380c74ab3653c7476783ae983d93f37c71b603d`.
- Allocation evidence hash: `0x7d869ee9f95990d53265387dea565c5921dd8f68fbbfbe477386880820ee886d`; it is distinct from the active-set hash and matches Router, Hook, PolicyRecord, and event readbacks.
- Five direct PoolManager positions owned by Router cover `[-887220,-480]`, `[-480,-240]`, `[-240,0]`, `[0,240]`, and `[240,887220]`. Every post-apply liquidity read equals its nonzero plan value; every post-removal read is zero.
- Swap one: `0x9624a5a49c920a1842577e5632bf9ffe04ab98f176addcd8d87cafc10bc72ded`, block 28, tick `-120 -> -121`.
- Swap two: `0x964220ace81c1bfb0341454ab9f52b535ba35ac98eee4ad72acf88c700320088`, block 30, tick `-121 -> -120`. Both have exactly one real `SwapObserved` event and chained previous ticks.
- Close: `0x9b10a257327dc91a9ae13e30f7847a073ef2f8a5e654f2366086a9da3befbc60`, block 32. `lastObservedAt == observationEndsAt`, swap count is 2, and elapsed seconds sum to the full 100-second observation window.
- Finalize: `0x4039a87c4e4811d822f56279c83174ed1ce8e88c23011994f507d3f70ad07e2d`, block 34. Both curator score records and the epoch score are available. Score-set hash: `0xdd1b0e7a8416f68ab9e482ac58e3aad677bdc75d5311f1e97ff8f65c0d255282`. New weights are `534279664639595977` and `465720335360404023`, summing to WAD.
- Removal: `0x3421273b3c8384dd03ffc51906be7c9e3915e4bf2559bbeab986a0249c66a1c5`, block 35. Five real `ModifyLiquidity` events are present, Router marks the allocation inactive, and all five position liquidity reads are zero.
- Reset/reopen: `0x5412d750a9751d823aee665ee2f9adf185a78d0bec08ab18aa4b51a3d43499f1` and `0x9ceaca6bf37cf51f578b470caf56a2756a6ecb998ee75ce326682916a69c646f`, blocks 36-37. Current state is COMMIT epoch 2 with empty allocation/active-set fields; historical epoch 1 remains FINALIZED with its allocation evidence and score available.

### Negative controls and harness failures

Four mutated-evidence controls were executed and all exited nonzero: missing receipt, reverted receipt, transaction/receipt hash mismatch, and a full replay with a mutated historical readback. The last control failed at `core:router-manager` after replaying the chain, proving readback comparison is active.

Development attempts exposed and fixed harness-only failures: Foundry 1.5's function-specific broadcast filename, an incorrect runner tickSpacing word that caused the expected hook-permission revert, a swap-event annotation key typo, and missing replay receipt polling. These failures are not represented as successful protocol evidence. The final run and replay contain only the verified successful execution described above.

## Source binding

- `protocol/script/LocalDemo.s.sol`: `ad4a3c947f9108dd86de5a72592e132d57c5dc86077d02bf7076438394e28c96`
- `tools/demo/local_demo.py`: `524d7df3ba05fe76e0ef612ac8b901dcfd377646560f579c8fb41766866dd0fe`
- `tools/demo/README.md`: `b9b0866d5d64f74881bf5eb6cfa8bca67602afb62ac26de377919cf6c0d894ae`

The complete 18-file source-hash map is in `evidence.json`. Any later testnet reuse requires separate explicit gates and a different credential and broadcast workflow.
