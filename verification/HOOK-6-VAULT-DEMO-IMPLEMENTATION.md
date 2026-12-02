# HOOK-6 integrated Vault/direct-exit demo implementation receipt

## Outcome and acceptance boundary

Implemented and executed a separate owned-Anvil Vault/direct-exit demo under the permitted new paths. The real production `EnsembleVault.deposit`/`exit`, `EnsembleRouter`, `EnsembleHook`, and pinned v4 `PoolManager` were used. No production source, accepted test, existing core-demo source/evidence, manifest, or prior review was edited.

**This is not final canonical design acceptance.** The evidence explicitly has `canonical=false` and `acceptance=BLOCKED_DESIGN_DEVIATIONS`. The executed graph and raw replay are real, but the following binding-design items remain open:

1. Design §§6.3–6.4 specify `-1e18` then `+2e18` swaps together with K1 center liquidity `1e18` and no allocated-boundary crossing. With only that center liquidity, the exact first swap crosses the center boundaries. The executed non-crossing vector uses K1 `1e15` each and K5 `1e20` each. This is an explicit deviation, not a relabelled canonical result.
2. Operation gas uses real owned-Anvil `eth_estimateGas` at the operation pre-state. The design's Forge `gasleft()` integration instrumentation is not implemented. `receipt.gasUsed` is separately retained and labelled.
3. The 22-case public-entrypoint mutation run is representative, not the exhaustive §10.3 permutation matrix. Separate fresh-chain negative lanes and fresh independent specification and quality/security reviews remain open. No self-approval is claimed.

No production defect was repaired. No external RPC, credentials, testnet/mainnet, deployment outside owned Anvil, publication, or submission was used. Bare `solc` is not invoked; the Solc version is read from the pinned offline Forge artifact.

## Files added

- `protocol/script/VaultDemo.s.sol` — script-only `LocalVaultClaimSource`, read-only `LocalVaultStateReader`, and script namespace.
- `tools/vault_demo/local_vault_demo.py` — owned chain lifecycle, deployment/linking, scenario, raw evidence, independent oracle, shared validator, replay, and mutation driver.
- `tools/vault_demo/abi_support.py` — local ABI canonicalization/encoding/decoding helpers.
- `tools/vault_demo/test_local_vault_demo.py` — additive math, graph, CLI, evidence, and lifecycle tests.
- `tools/vault_demo/README.txt` — commands, evidence boundary, and deviations. The `.txt` suffix avoids changing the existing documentation-audit discovery set.
- `demo/vault/` — generated evidence, captured artifacts, replay/mutation reports, and execution logs.
- This receipt.

## Exact commands and real results

All commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a `protocol/` working directory is shown.

```text
python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
```

Exit 0. Real run summary: **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 historical readbacks, 84 blocks including genesis, 16 deployments, 6 libraries, 16 runtimes, 6 canonical negative results, 10 operation-gas labels**.

```text
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault/replay/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/replay/evidence.json
```

All exited 0. Replay freshly executed the complete graph on a different owned Anvil and compared 75 raw transactions/receipts, 165 logs, 791 readbacks, 16 runtimes, 84 blocks, 16 deployments, 6 libraries, 9 source-derived library edges, 37 stages, 6 negative results, and 10 gas records. `semanticComparison=true`, `externalRpcUsed=false`, and no first difference. Both original and fresh evidence then passed offline verification.

```text
python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json
```

Exit 0; **22/22 cases passed their expected outcome**. Twenty offline-detectable mutations failed both public commands in `PRE_OWNED_CHAIN`. The coordinated raw-plus-decoded mint-log control passed offline internal consistency (`verify` exit 0) but failed fresh raw authentication in `POST_OWNED_CHAIN` (`replay` exit 1). The unchanged byte-for-byte control passed both verify and fresh replay. Mutation scratch copies were removed after the report was written; the report retains case names, outcomes, phases, reasons, and evidence hashes.

```text
cd protocol && forge test -vvv --json --offline
```

Exit 0. **255/255 Success, 255 unique identities, exact ordered identity list equal to `HOOK-5B-REVIEW-MANIFEST-03.json`; 0 missing, unexpected, duplicate, failed, or skipped identities.** Output is retained as `demo/vault/forge-test.json.gz`.

```text
cd protocol && forge fmt --check
cd protocol && forge build --sizes --force --offline
```

Both exited 0. Forced sizes remain exactly **EnsembleHook 24,318; EnsembleRouter 24,095; EnsembleVault 24,064** bytes. The size log is `demo/vault/forge-sizes.log`.

```text
python3 -m unittest discover -s tools/tests -v
python3 -m unittest tools.demo.test_local_demo -v
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
```

Results: **77/77 helper tests**, **17/17 existing core-demo tests**, and **11/11 new vault-demo tests**, all `OK`.

The 11 additive test identities are:

```text
test_exact_reviewed_cross_flow_identities
test_principal_branches_and_wrapping_fee_growth
test_tick_zero_and_nested_floor_amount0
test_public_commands_are_exposed
test_shared_preflight_rejects_wrong_schema
test_explicit_library_link_is_reconstructed
test_only_declared_immutable_spans_are_masked
test_script_contains_only_demo_fixtures_and_real_state_reads
test_normal_exit_reaps_owned_process_group_and_listener
test_occupied_port_fails_before_spawning
test_canonical_evidence_and_mutation_report_when_present
```

The lifecycle tests prove occupied-port refusal before spawn and normal process-group/listener/log cleanup. The canonical run and fresh replay both record `processGroupReaped=true`, `listenerGone=true`, and `logClosed=true`; a final `pgrep -x anvil` returned no process.

## Scenario and accounting evidence

The executed graph contains the IDLE K0 inception/non-divisible/exact-partial/later-deposit/quarantine/blocked-deposit/retirement sequence, fresh generation 2, real K1 center allocation and partial exit, claims/obligations, close/finalize, residual center owner removal with explicit zero minima, K0 cache synchronization and blocked deposit, generation-2 retirement, fresh generation 3, real K5 allocation and partial exit, residual five-range owner removal, last-holder K0 exit, and fresh generation 4.

The retained K0 vector was checked exactly, including payout/residual `40/63`, quarantine payout `1/1`, synthetic withdrawal remainder `117`, retirement payout `56/81`, and the full-precision identities `136*100=90*150+100`, `103*190=95*206`, `36*94=32*103+88`, `36*95=33*103+21`, `2*128=1*139+117`, and `137*128=126*139+22`.

For S16/S26 and S18/S27, raw same-pre-state and post-state slot0/position/fee-growth reads are retained for every leg. The independent integer oracle recomputes nested-floor principal, burn liquidity, wrapping fee growth, attributable/collected fees, fee payments, core takes, residuals, and position-set hashes before comparing production outputs. Both active partial exits have independently positive aggregate fees on both tokens. Raw Router/Vault events, PoolManager logs, ERC20 transfers, token deltas, claims/obligations, residual rows, comparator events, and retirement records are cross-bound.

## Runtime/library topology

All runtimes below were reconstructed from the captured artifact with explicit library links and only artifact-declared immutable spans masked. Deployment/final raw code and immutable values were compared; fresh replay compared complete raw runtime bytes.

| Name | Address | Runtime bytes | Runtime links | Immutable spans |
|---|---|---:|---:|---:|
| ForecastValidation | `0x5fbdb2315678afecb367f032d93f642f64180aa3` | 1,629 | 0 | 0 |
| FiveRangeAllocationExecution | `0xe7f1725e7734ce288f8367e1bb143e90bb3f0512` | 14,172 | 0 | 0 |
| DirectExitExecution | `0x9fe46736679d2d9a65f0992f2272de9f3c7fa6e0` | 15,258 | 0 | 1 |
| DirectExitLegacy | `0xcf7ed3acca5a467e9e704c703e8d87f634fb0fc9` | 15,063 | 1 | 1 |
| DirectExitEvidenceLib | `0xdc64a140aa3e981100a9beca4e685f962f0cf6c9` | 8,940 | 0 | 1 |
| DirectExitComparatorMath | `0x5fc8d32690cc91d4c39d9d3abcbd16989f875707` | 2,927 | 0 | 0 |
| PoolManager | `0x0165878a594ca255338adfa4d48449f69242eb8f` | 17,110 | 0 | 1 |
| TokenA | `0xa513e6e4b8f2a923d98304ec87f64353c4d5c853` | 2,695 | 0 | 3 |
| TokenB | `0x2279b7a0a67db372996a5fab50d91eaa73d2ebe6` | 2,695 | 0 | 3 |
| EnsembleRouter | `0x8a791620dd6260079bf849dc5567adc3f2fdc318` | 24,095 | 10 | 17 |
| EnsembleScoring | `0x610178da211fef7d417bc0e6fed39f05609ad788` | 3,348 | 2 | 0 |
| EnsembleHook | `0x2efb4fad9dc87c9ebceb14eea11b9f5a8dae0040` | 24,318 | 2 | 43 |
| LocalSwapRouter | `0x0dcd1bf9a1b36ce34237eeafef220932846bcd82` | 2,260 | 0 | 4 |
| EnsembleVault | `0x9a676e781a523b5d0c0e43731313a708cb607508` | 24,064 | 3 | 41 |
| LocalVaultClaimSource | `0x0b306bf915c4d645ff596e518faf3f9669b97016` | 285 | 0 | 0 |
| LocalVaultStateReader | `0x959922be3caee4b8cd9a407cc3ac1c251c2007b1` | 1,390 | 0 | 0 |

Hook CREATE2 permission bits are exactly `AFTER_SWAP_FLAG` (`0x40`); PoolId is `0x1db3592e7899eefaf32037853990f949b0b7a6292f94aca0d76406e3421f06e0`.

The nine artifact-derived edges and multiplicities are:

| Consumer | Library | Creation / runtime references |
|---|---|---:|
| EnsembleHook | ForecastValidation | 2 / 2 |
| EnsembleScoring | ForecastValidation | 2 / 2 |
| EnsembleRouter | DirectExitEvidenceLib | 1 / 1 |
| EnsembleRouter | DirectExitExecution | 3 / 3 |
| EnsembleRouter | DirectExitLegacy | 4 / 4 |
| EnsembleRouter | FiveRangeAllocationExecution | 2 / 2 |
| EnsembleVault | DirectExitComparatorMath | 1 / 1 |
| EnsembleVault | DirectExitEvidenceLib | 2 / 2 |
| DirectExitLegacy | FiveRangeAllocationExecution | 1 / 1 |

## Operation gas labels

These are local diagnostics only. `gas` is `eth_estimateGas`; `wholeTransactionGas` is the distinct `receipt.gasUsed` label.

| Stage/operation | Operation gas | Whole transaction gas |
|---|---:|---:|
| S07 K0 exact partial exit | 471,327 | 448,453 |
| S09 K0 quarantine exit | 433,740 | 406,066 |
| S11 K0 retirement exit | 1,088,307 | 1,002,384 |
| S16 K1 partial exit | 741,506 | 670,806 |
| S18 center owner removal, zero minima | 225,855 | 180,684 |
| S19 K0 cache-sync exit | 394,958 | 372,084 |
| S21 generation-2 retirement | 743,066 | 672,134 |
| S26 K5 partial exit | 1,087,318 | 1,059,818 |
| S27 five-range owner removal, zero minima | 555,926 | 444,741 |
| S28 last-holder K0 exit | 743,078 | 672,146 |

## Hash receipt

Binding inputs were rechecked exactly:

- Design: `23bd9c3e6c16ee8c89dd102bb1c281985a2209a99410a27a998ffc96ba7bf902`.
- Design PASS review: `5e53cca98b019258c31441728538e3500b5c26e294dd87af6dabcad168ad46ed`.
- Accepted production manifest: `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`.
- `demo/vault/production-hashes.json`: **47/47** accepted production files match before/after; report SHA-256 `3d00c30bafa5dcae3b7236a7a4dac0efa535a7a4faf085f9176825a8a24ba7e3`.

New source SHA-256 values:

| File | SHA-256 |
|---|---|
| `protocol/script/VaultDemo.s.sol` | `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae` |
| `tools/vault_demo/local_vault_demo.py` | `06251e3e679c8b4a24fbba71987eddb62991844fdf1c14bb1c58873bb6794f73` |
| `tools/vault_demo/abi_support.py` | `0789385535e8e10cba36bd8c0fac0849af8630041c6003191cc09b1c75164278` |
| `tools/vault_demo/test_local_vault_demo.py` | `f971fa838bfaf36f20d737af84d02e0ff49d9c80fa54423d947107d999c69553` |
| `tools/vault_demo/README.txt` | `4fbfcf430a708cb5cdca9b89b10625325144d66cf696a2ce735435e12bee1f9b` |

Captured whole-artifact SHA-256 values:

| Artifact | SHA-256 |
|---|---|
| ForecastValidation | `180895b9bdaa6211647ae89ac5b05e3f7c610a54b25796e061769ee709ce47b0` |
| FiveRangeAllocationExecution | `b724fe081f5fe9f1048c531a2d518a089089abe2ee48ee16debe21169678bc5c` |
| DirectExitExecution | `613de90509083cf8ba0820de0cd49073051c1ba00f5af0137d623220826312a4` |
| DirectExitLegacy | `a3d093a688a1e74c976e4e5c19238b3ea91a4a9e2819cf71eafb248f5d0e3b51` |
| DirectExitEvidenceLib | `f8a82bf0de14b6361ef9c089baa67edfdf52ea8a98cb73c4d387d97c450e5ed0` |
| DirectExitComparatorMath | `b122703202a87842f23d07d37c18fa5cfbe23ac1992ceb1db9dbde9cc653a597` |
| PoolManager | `c33a6f2e58057a5e9d677f5073dd5e7906163ae7ebbc22f71c571bb7b19eb7f6` |
| TokenA | `8d61b0f0200447a3501414e79ce59f6d8547455118c649755d936a09785e555c` |
| TokenB | `8d61b0f0200447a3501414e79ce59f6d8547455118c649755d936a09785e555c` |
| EnsembleRouter | `f5335053ecce9bac453eeb3fc58232e5e9c11f44726d5cfed2b4aa1ff47eb0ba` |
| EnsembleScoring | `9f3782c1350326aa4c50379217a81d1eaf204b0ff6374dee3709419c6ea9a3e9` |
| EnsembleHook | `ac87d982f276f947bc38dde169c8117b6a28ca48f4b2afb0b812eafc8ed9aed8` |
| EnsembleVault | `a28229340260cf3a70c008506b4c54fc1771f6ceacc1b86808100e6c1bf2e97a` |
| LocalSwapRouter | `a4c9110c2cea4d6c855e4803650c62ef0d6ae522443a79b2f1c4d49abf6e24bf` |
| LocalVaultClaimSource | `4633fee1c8ab70176a4df7047cec624fec49b1c0b9da96904a76efd117bc4c93` |
| LocalVaultStateReader | `cd540acd08a682312be902319037688842f0a523f965fa3d6994d133487f5875` |

Evidence and execution-log SHA-256 values:

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `a955b357364e5d5cfa5fd4a6ceb8f9c9f6655c5cc066f17132b52999a587b5ae` |
| `demo/vault/replay/evidence.json` | `bcbdbccb58c6e320280239903aac875ea022ff68bd60b082cfd9484bc05d7ee4` |
| `demo/vault/replay/replay-report.json` | `a043a31bae3f9d17889542561456dda69850b68f7d8839c714b2bbd73c7a69cb` |
| `demo/vault/mutation-report.json` | `e67146791d6b467d6d86c9ca5c9184949a5e4c7c952977c5f0d5f3f032f79137` |
| `demo/vault/forge-test.json.gz` | `a6e44799ac448154339672a94da8efc518d368e568d88d3e95384f6d1021feb1` |
| `demo/vault/forge-sizes.log` | `802f95ac2d06a3a2eb682dc3567a1fba9acf97c085a1141633704addbde99832` |
| `demo/vault/python-helpers.log` | `a32f03ba5fc80d535f0eff6c79db0be4498de643a42cbd52d527abebd54050b5` |
| `demo/vault/core-demo-tests.log` | `ab744eefbb2e0b4938c32999ca5c9e5e237b592d4b3e28f24692c7ecd604f4ed` |
| `demo/vault/vault-demo-tests.log` | `b544aa076c45824f536b5e6fd3aacd313d118d55c751bf4100aa1b4a8e7b417a` |

Toolchain: Forge/Anvil `1.5.0-stable` commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; Python `3.12.6`; artifact compiler `0.8.26+commit.8a97fa7a`; `foundry.toml` SHA-256 `75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39`.

## TDD and remaining work

Focused tests were created before the corresponding runner/fixture/CLI implementation and observed RED for missing module, missing fixture, and missing public entrypoint. The first real runner execution also failed on unlinked artifact placeholder parsing; the runner was repaired and the complete scenario was then executed. Existing production behavior was not changed to make the demo pass.

Before any final acceptance, a fresh independent reviewer must resolve the exact swap-vector/non-crossing contradiction or approve a design revision, add the required Forge `gasleft()` operation labels, complete the exhaustive mutation/negative matrix, and repeat fresh replay and both offline verifications. Until then this receipt reports a real, replay-authenticated integrated local execution with explicit blockers, not an accepted canonical demo.
