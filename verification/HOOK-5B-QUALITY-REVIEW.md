# HOOK-5B Independent Quality/Security Review

**Verdict: APPROVED — reviewed local scope only.**  
**CRITICAL: 0. IMPORTANT: 0.** Non-blocking quality notes and residual limitations are recorded below.

This approval is based on independent source inspection, the complete retained suites, seven newly constructed public-entrypoint adversarial probes, local Slither analysis, and final frozen-hash verification. It is not a production audit or a deployment, oracle, target-chain/token-runtime, integrated vault/exit-demo, economic, publication, or submission approval.

## 1. Exact review basis and integrity

| Artifact | SHA-256 | Result |
| --- | --- | --- |
| `verification/HOOK-5B-REVIEW-MANIFEST-03.json` | `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be` | Exact match |
| `verification/HOOK-5B-SPEC-REVIEW-03.md` | `e037f4118e8054807b669c016e234164dd026625027c99214d28925d72c8cd8f` | Exact match; specification verdict PASS |
| `verification/HOOK-5B-DESIGN.md` | `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4` | Exact accepted-control match |
| `verification/HOOK-5B-DESIGN-REVIEW-04.md` | `8be8d6e14c0518031742289e180e72e9d538f1c5417b7132a7843e80238bd01c` | Exact accepted-control match |
| `verification/HOOK-5A-ACCEPTANCE.md` | `7b53c98406d7ef839ed012225229d538e6bb3feacfcbd083c7e210f603124614` | Exact accepted-control match |
| `verification/HOOK-5-PREFLIGHT-MANIFEST.json` | `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912` | Exact accepted-control match |

- Recomputed every manifest-listed file before review and after probe removal/final gates: **47/47 matched, 0 mismatches** both times.
- Recomputed the accepted preflight manifest's listed files: **14/14 matched, 0 mismatches**.
- Final integrity receipt SHA-256: `ef4fa87eb9c1840439b920d06d6011e080694f313d64b3346ea839d270033a3d`.
- Reviewed the complete Vault, Router, direct-exit execution/legacy/comparator/evidence libraries, direct-exit/vault types, Inventory, ReturnAccounting, Hook callback path, all direct-exit tests, canonical event tests, and the accepted 5A accounting controls. Conclusions below come from the code and fresh executions, not test names or earlier review verdicts.

## 2. Findings

### Critical

None.

### Important

None.

### Non-blocking quality notes

1. Slither reports the unused internal `EnsembleRouter._resolveDelta` and uncached storage-array lengths in the two post-exit consumption loops. These are maintenance/local-gas observations, not authorization or accounting defects; the measured operation-gas and EIP-170 gates pass. Residual risk: future refactors must rerun the same size and gas gates.
2. The local gas fixtures are bounded evidence, not a universal target-chain worst case. Arbitrary non-standard tokens and untrusted claim implementations can still force fail-closed reverts. Residual risk remains outside the admitted exact-ERC20, owner-configured-claim, local-fixture scope.

## 3. Security and accounting conclusions

### Authorization, callback identity, and reentrancy

- `EnsembleVault.exit` is non-reentrant and binds share owner, initiator/allowance, per-owner nonce, total supply, epoch, recipient, support hash, and inventory hash before calling Router (`protocol/src/EnsembleVault.sol:303-346`).
- Router accepts exits only from the configured Vault, rejects an existing pending operation, binds the complete operation to chain/Router/Hook/PoolManager, and requires the PoolManager callback plus Router self-call identity (`protocol/src/EnsembleRouter.sol:162-270`).
- `applyComparatorExit` accepts only a Vault self-call; Hook residual mutation accepts only Router. Nested PoolManager unlock is rejected by the pinned manager. Fresh payout and claim callbacks reproduced the exact `ReentrantCall`, `UnauthorizedVault`, `UnauthorizedSelfCall`, `ExitRequestMismatch`, `UnauthorizedRouter`, and `AlreadyUnlocked` controls without rolling back a benign outer exit.
- Public library entrypoints do not create a production caller-selected delegatecall target. In the production path, linked public-library calls execute with Vault/Router storage and emitter identity; direct library execution cannot impersonate those contract addresses.

### Success-only shares, supply, and entitlement conservation

- Share burn, allowance deduction, nonce advancement, support consumption, cash reconciliation, and comparator finalization occur only after successful technical settlement; any later failure reverts the entire transaction (`EnsembleVault.sol:346-383`).
- Partial exits use `floor(B*L/T)` liquidity burns and full exits burn all residual position liquidity. Per-owner nonces and independent actual/synthetic supplies remained correct across repeated exits and multiple holders.
- The new multi-holder probe conserved aggregate token principal across Alice/Bob partial and terminal exits, preserved independent nonces, left zero terminal supply and zero Router balances, and demonstrated that floor residue remains for remaining holders rather than disappearing or being paid twice.

### Direct-core fee/principal attribution and settlement

- The exact pinned `PoolManager.modifyLiquidity -> Pool.modifyLiquidity -> Position.update` path was inspected. Position identity is `(PoolId, msg.sender owner, lower, upper, salt)`; zero-liquidity collection checkpoints attributable fees, and the immediately following burn returns principal with zero further fees absent intervening fee growth.
- `DirectExitExecution` independently recomputes fee growth and principal, requires exact core deltas, checks residual liquidity, aggregates signed deltas with checked addition, takes each token once, and reconciles taken atoms to fees plus reduction principal (`protocol/src/libraries/DirectExitExecution.sol:116-238`).
- PoolManager settlement uses checked `int128` casts and requires zero nonzero deltas when `unlock` returns. Router/Vault/Hook mutations and events therefore roll back with any unsettled delta or late failure.
- Exact manager/Router/recipient balance deltas reject underpayment, overpayment, fee-on-transfer substitution, and failed transfers (`DirectExitExecution.sol:466-492`).

### Residual inventory, claims, obligations, donations, and retries

- Inventory validation rejects omitted live positions, stale/wrong rows or salts, conflicting center/five-range state, wrong order, wrong pool identity, and `K>5` (`DirectExitExecution.sol:70-114`). A fresh probe proved omitted, stale, and wrong-salt residual rows all roll back atomically after a real partial exit, while refreshed residual rows and a subsequent full exit succeed.
- Claims and obligations are capped at two each, token IDs are unique per side, IDs cannot be reused after success, exact claim receipts are measured, obligations are funded before payout, and all late failures are atomic.
- A new claim-donation/min-out probe proved that excessive min-out rolls back the claim, donation, support consumption, nonce, supply, and balances; the exact retry succeeds once, reports the cross-token donation, caches it as residual backing, and a benign full exit pays it exactly once.
- Full exits require zero enumerated liquidity and zero supported Router token residuals. Partial donations remain backing and are included in the next exit's pre-exit cash.

### Comparator, scaled residues, reset, and history

- Comparator evaluation uses full-precision `mulDiv`/`mulmod`, independently values actual inventory and passive basket, and requires actual entitlement to cover the withdrawal (`protocol/src/libraries/DirectExitComparatorMath.sol:24-106`).
- Positive-flow partial transitions apply only with nonzero synthetic burn, zero scaled remainder, exact requoting, sufficient token legs, and positive residual supply/NAV-per-share. Zero-flow and positive zero-burn/nonzero-remainder cases fail closed as specified without reverting technical settlement.
- Deposit-only actual/synthetic remainder accumulators remain unchanged on partial exits. Quarantine is sticky and blocks later same-generation deposits. Full exit unconditionally clears active comparator state while retaining generation-keyed retirement and inception history; fresh inception starts a new generation.
- A newly derived real-public-flow vector (`1,1` inception; non-divisible deposits; exact partial; later deposit; rejected partial) produced `F=3`, `S=4`, `Q=7`, synthetic burn `1`, remainder `5`, preserved accumulators `3/4`, blocked later deposits, retired non-exactly on full exit, and permitted fresh generation 2. No test-only comparator state setter or storage injection was used.
- A separate zero-payout partial control remained exact, preserved comparator availability, and proved that a later deposit adds only its own scaled deposit residues.

### Canonical events

- Router emits `DirectExitEvidence`; Vault emits `DirectExit`, comparator evaluation/availability, quarantine/exact-withdrawal, and retirement events through linked library calls that preserve the production emitter (`protocol/src/libraries/DirectExitEvidence.sol`).
- The cross-flow probe asserted exact evaluated-event topics and payload, exactly one Vault evaluation event, exactly one Router evidence event, exactly one Vault exit event, and zero same-signature substitutions from the other contract.
- Retained canonical event paths for applied, rejected, unavailable, not-requested, exact-closure, and unconditional retirement were also read and exercised by the full suite.

### Bounds, arithmetic, gas, and size

- Position bound is `K<=5`; claim and obligation bounds are two each. Five-range rows require deterministic order and exact live-set identity. Native currency is outside this ERC20 path.
- Solidity checked arithmetic, `FullMath.mulDiv`, full-precision `mulmod`, explicit sign checks, and residual underflow guards cover the reviewed overflow/underflow boundaries. Extreme and forced-overflow retained tests passed.
- Normal and `--gas-report` runs each produced the same **33 unique operation labels**, with 10/10 selected tests passing in each mode. Values are listed in §5.
- Forced build and EIP-170 checks passed; sizes and margins are listed in §6.

## 4. Fresh adversarial probe evidence

Seven independent scratch-only tests were constructed through real Vault/Router/Hook/PoolManager public entrypoints. No production file was edited and no test-only comparator setter or storage injection was used. Token runtime substitution was limited to the explicitly adversarial payout fixture.

| Probe | Fresh behavior proved | Result |
| --- | --- | --- |
| 1. Reentrant payout | Nested Vault exit, forged Router exit, and nested manager unlock all revert with exact selectors; outer partial pays once; benign full control drains exactly | PASS |
| 2. Reentrant claim/callback identity | Claim callback cannot reenter exit, self-call comparator, self-call Router execution, or forge Hook residual callback; exact claim and full control succeed | PASS |
| 3. Wrong/omitted residual | Omitted, stale, and wrong-salt rows after a real partial all roll back; corrected residual retry and full exit succeed | PASS |
| 4. Donation/min-out atomicity | Claim plus cross-token donation rolls back on excessive min-out; exact retry preserves donation and terminal conservation | PASS |
| 5. Cross-flow comparator/event substitution | Real non-divisible flows cause nonzero-remainder quarantine, deposit block, non-exact retirement, fresh inception, and exact emitter/topic/payload checks | PASS |
| 6. Zero-flow benign control | Zero-payout partial remains exact; later deposit succeeds and only deposit-scaled residues increase; full/reinception succeed | PASS |
| 7. Multi-holder conservation | Independent owner nonces, repeated partials, terminal entitlements, zero final supply, and zero Router residuals | PASS |

- Probe source SHA-256 before deletion: `1d9db1f7f8f32a6ee2ed1bfabcb196e78cd690e4ab0de4eb725bd58307ac8b4a`.
- Passing log SHA-256: `4edb517628e6d3383e4da5981a6b0438712e1969bde63be69abdb0435e2d711e`.
- Final result: **7 passed, 0 failed, 0 skipped**.
- Probe source, probe build artifact, and temporary build-info output were removed. Final checks confirm both probe source and probe artifact are absent.

## 5. Executed verification gates

Toolchain: Foundry `1.5.0-stable`, Solc `0.8.26`, Python `3.12.6`. All Forge commands ran from `protocol/`; all commands were local/offline.

| Gate | Command | Final result | Evidence SHA-256 |
| --- | --- | --- | --- |
| Full Forge | `forge test -vvv --json --offline` | **255/255 Success**, 255 unique identities, 0 missing/unexpected vs manifest | `dc622554335a78a30f8d4ce491625b29f5a12a2c079907fb08cb4568b7ba27ee` |
| Python | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` | **77/77 OK** | `170cb1a0c171dc096a6e35b95654dc332b3b6cc55afd718359ddd5efa95a5c1d` |
| Demo regressions | `PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/test_local_demo.py -v` | **17/17 OK** | `8cfb30ea27a8cd779c2eb31e611297dc2b3c4891ae57330e76e2793937ce8046` |
| Demo verification | `PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/local_demo.py verify` | status `success`; **33 receipts, 55 readbacks** | `7b9a646d568cfdbf0b99a7edbf88ef333810bc35473394a676e18bde5e04aa75` |
| Formatting | `forge fmt --check` | PASS | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Forced build/sizes | `forge build --force --sizes --offline` | PASS; compiler warnings only | `447d00aa2d4cb369b5ac0fe16866864b121696b14f6ac1a93bbed47f1f4752ae` |
| Normal operation gas | `forge test --match-contract 'DirectExitGasTest\|DirectExitGasMatrixTest\|DirectExitMixedDecimalTest' -vv --offline` | 10/10 PASS; 33 labels | `d462dc7d56f77e31a492ed92e57951eed5cfd5070eb7b1771d131200621c6901` |
| Gas-report operation gas | Same selection with `-vv --gas-report --offline` | 10/10 PASS; same 33 labels | `f185c93dba1f1f7e9dd6f35d797051a5f4f74c0eb2187ea867a03db2525e6490` |

### Operation-level gas labels

These are `gasleft()` measurements around the actual external operation, not whole-test Forge gas. Normal and instrumented values are deliberately separated.

| Label | Normal | `--gas-report` |
| --- | ---: | ---: |
| `gas-adversarial-token-k0-partial` | 355304 | 460220 |
| `gas-adversarial-token-k0-full` | 573112 | 693940 |
| `gas-adversarial-token-k1-partial` | 455744 | 626520 |
| `gas-adversarial-token-k1-full` | 692972 | 835172 |
| `gas-k1-dust-claims-obligations` | 608209 | 779013 |
| `gas-k1-repeat-partial-1` | 495247 | 713159 |
| `gas-k1-repeat-partial-2` | 495429 | 713365 |
| `gas-k1-full-after-partials` | 833322 | 989270 |
| `gas-comparator-exact-proportional` | 339727 | 453283 |
| `gas-later-deposit-accumulator-continuation` | 51564 | 180280 |
| `gas-comparator-zero-flow` | 324925 | 409209 |
| `gas-comparator-zero-burn-quarantine` | 342046 | 445190 |
| `gas-comparator-nonzero-burn-remainder` | 342180 | 445324 |
| `gas-comparator-not-requested` | 308510 | 409426 |
| `gas-comparator-invalid-mark-unavailable` | 319640 | 422724 |
| `gas-comparator-forced-revert-overflow` | 328715 | 431727 |
| `gas-comparator-evaluated-leg-rejection` | 342212 | 445368 |
| `gas-comparator-exact-closure` | 861129 | 927485 |
| `gas-comparator-nonzero-deposit-history-closure-failure` | 980511 | 1042867 |
| `gas-center-removal-k0-remaining-sync` | 321259 | 453315 |
| `gas-center-removal-k0-last-holder-full` | 704883 | 789751 |
| `gas-owner-removal-fresh-inception-deposit` | 406752 | 536792 |
| `gas-five-removal-k0-remaining-sync` | 321612 | 453668 |
| `K5_crossed_partial_gas` | 879943 | 1119991 |
| `K5_crossed_full_gas` | 1159646 | 1315882 |
| `K0_partial_gas` | 308090 | 409006 |
| `K0_full_gas` | 569670 | 676898 |
| `K1_partial_gas` | 406619 | 573395 |
| `K1_full_gas` | 687630 | 816230 |
| `K5_partial_gas` | 817838 | 1033186 |
| `K5_full_gas` | 1098565 | 1250901 |
| `gas-mixed-6-18-k5-partial` | 817389 | 1032533 |
| `gas-mixed-6-18-k5-full` | 1178324 | 1322480 |

## 6. Forced-build runtime sizes

Link placeholders were normalized before measuring deployed bytecode.

| Contract/library | Runtime bytes | EIP-170 margin |
| --- | ---: | ---: |
| `EnsembleHook` | 24318 | 258 |
| `EnsembleRouter` | 24095 | 481 |
| `EnsembleVault` | 24064 | 512 |
| `DirectExitEvidenceLib` | 8940 | 15636 |
| `DirectExitExecution` | 15258 | 9318 |
| `DirectExitLegacy` | 15063 | 9513 |
| `DirectExitComparatorMath` | 2927 | 21649 |

All match the manifest exactly. Linked library runtime and deployed addresses remain deployment-time verification inputs.

## 7. Local static security tooling

- Installed and run: **Slither 0.11.3**.
- Final command: `slither . --foundry-ignore-compile --exclude-dependencies --filter-paths 'test/|lib/|script/' --disable-color --json <scratch>/slither.json` from `protocol/`, after a local offline `forge build --build-info --offline`.
- Coverage reported by Slither: **165 contracts analyzed with 100 detectors**; dependency results excluded and test/lib/script paths filtered. JSON reports `success: true`, `error: null`.
- JSON SHA-256: `fd39e6e700d29cc448cb7425bbd636348cd115cdeabf02c24a7818702de1f925`.
- Reports: 141 total (80 Medium, 43 Low, 16 Informational, 2 Optimization by Slither's generic labels). Manual triage found no CRITICAL/IMPORTANT reviewed-scope issue. Exit-related reentrancy reports are covered by Vault's lock, Router pending-digest/self-call/manager controls, Hook caller checks, atomic rollback, and fresh exact-selector probes. Arithmetic reports are intentional tick alignment/full-precision decomposition or checked/zero-initialized code; ignored tuple elements are not ignored call success; loops are bounded. Timestamp/lifecycle reports are outside the changed exit trust boundary and were not treated as proof of safety by themselves.
- Semgrep is installed, but no local Solidity ruleset was present; it was not run with a network/registry ruleset. `slitherin`, Mythril, and Aderyn were unavailable. No tool was installed and no network/RPC was used.

## 8. Final scope statement

**APPROVED** means zero CRITICAL/IMPORTANT quality/security findings in the exact reviewed local HOOK-5B scope, with all required gates and fresh probes passing on unchanged frozen files.

It does **not** approve production use, authenticated oracle/marks, target-chain or real-token behavior, an integrated vault/exit demo, deployment, economic performance, publication, or submission. Those require their own explicit evidence and approvals.
