# HOOK-5B Independent Production Exit Specification Review 02

## Verdict: FAIL

**Findings: 0 CRITICAL, 1 IMPORTANT, 0 MINOR.** Prior **S01 is closed**: the Router and Vault now emit the accepted canonical evidence with the required comparator statuses, reasons, payloads, and emitter identities. The repaired suite also executes nearly all of the previously missing behavioral, recovery, residual, numeric, fuzz, and gas coverage. **S02 is not fully closed**, because the binding stateful deposit/withdrawal cross-flow required by design §11.2 and §14 gate 3 is still absent from the repaired retained test matrix.

This is a local specification review only. It is not quality/security approval, production user-funds availability, authenticated-oracle approval, target-chain/token runtime approval, integrated Vault/exit demo evidence, deployment approval, economic approval, publication, or submission approval. The repair receipt was treated as evidence to audit, not as approval.

## Frozen basis and integrity

Reviewed the exact manifest:

```text
verification/HOOK-5B-REVIEW-MANIFEST-02.json
SHA-256 d938e01a1cd81ff55a87b1620dcfca11f478e90b6680e913ebc72485d7cbe7a3
```

- All **45/45** manifest file hashes matched before review and again after probe removal/final verification.
- Binding design SHA-256 remained `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4`; `HOOK-5B-DESIGN-REVIEW-04.md` remains a design-only PASS.
- Accepted HOOK-5A acceptance and manifest SHA-256 values remained `7b53c98406d7ef839ed012225229d538e6bb3feacfcbd083c7e210f603124614` and `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525`.
- All **14/14** accepted HOOK-5 preflight files remained byte-exact; preflight manifest SHA-256 remained `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`.
- **23/26** accepted HOOK-4C2 files remained byte-exact. The only differences are the authorized HOOK-5B `EnsembleHook.sol`, `EnsembleRouter.sol`, and `V4HarnessBase.t.sol`, each matching the 5B manifest. The 4C2 manifest SHA-256 remained `e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097`.
- **11/16** accepted HOOK-5A files remained byte-exact. The only differences are the authorized integration changes to `EnsembleVault.sol`, `Inventory.sol`, `VaultTypes.sol`, `TwoAssetDeposit.t.sol`, and `Inventory.t.sol`, each matching the 5B manifest.
- Prior 5B manifest and failed-review SHA-256 values remained `0c09d25e5449d17415305c167c0b096bd34ae4585fbd4fefc0c665f91ad7bb6e` and `d7d649d67845461f2c3301e7da1f944e12f698f4cbf2e3761ab1a54ff81c8d92`.
- No root Git operation, external network/RPC, deployment, credential use, publication, submission, production/retained-test/docs/demo edit, or self-repair occurred. Demo regressions used their owned loopback Anvil fixtures only. This report is the sole retained repository addition.

## Finding

### HOOK5B-S02 — IMPORTANT — The binding stateful cross-flow is still absent from the repaired retained matrix

The repaired tests cover the individual comparator operations, but not the required stateful sequence. Binding design §11.2, `test_crossFlowDepositAccumulatorsIgnoreWithdrawalResidues`, and §14 gate 3 require one continuous flow proving:

1. a non-divisible deposit creates the scaled actual/synthetic deposit residues;
2. an exact-proportional partial exit has **nonzero per-exit actual withdrawal residue**, zero synthetic withdrawal remainder, and leaves both deposit accumulators unchanged;
3. a later valid deposit alone adds its independently computed scaled residues;
4. a later evaluated rejection carries a **nonzero synthetic withdrawal remainder** and leaves the continued accumulators unchanged; and
5. full retirement preserves the historical accumulators, records non-exact closure, clears active state, and permits fresh inception.

No retained test executes that sequence:

- `DirectExitComparator.t.sol:83-113` performs an exact partial and later deposit, but its partial has `actualWithdrawalResidue == 0`, its later deposit is exactly divisible, and it has no subsequent evaluated rejection or retirement.
- `DirectExitComparator.t.sol:303-348` proves nonzero actual residues at two marks, but performs no intervening later deposit, rejected-nonzero-synthetic-remainder exit, or full retirement.
- `DirectExitComparator.t.sol:350-411` covers zero flow, zero denominator, and quotient overflow, not the required cross-flow.
- `DirectExitComparator.t.sol:160-270` covers exact closure and independent failure predicates, but starts from test-set residue state rather than the required deposit → exit → deposit → rejection → retirement sequence.
- The recovery tests and `DirectExitRepairBase._depositAndAssertExact` independently check later-deposit arithmetic, but do not chain the required nonzero-residue exact partial and subsequent evaluated rejection.

This is not a test-name objection: the state transitions and ordering required by the accepted design are not executed by the retained suite. Independent probe 7 below executed such a sequence successfully on the real Vault/Router/token path, which supports implementation coherence but is review-only evidence and does not turn the missing retained repair into regression coverage.

**Required repair:** add a retained real-Vault cross-flow test with exact before/after entitlement, payout, residue, supply, basket, availability, retirement, and fresh-inception assertions for the complete sequence; then rerun the full regression and gas gates on the new exact bytes. No production defect was observed in probe 7, so this finding is a completion-gate failure rather than a claim that the current comparator arithmetic is incorrect.

## Prior-finding closure

### S01 — Canonical event evidence: CLOSED

The accepted event schema is present and wired into the actual settlement path:

- `DirectExitEvidenceLib.emitRouterExit` emits `DirectExitEvidence` from the Router with the complete `DirectExitOperation` and `DirectExitReceipt`; `EnsembleRouter.executeDirectExit` calls it only after execution and residual-inventory commit.
- `DirectExitEvidenceLib.finalizeExit` emits Vault `DirectExit` with operation/epoch/kind, burn and before-supply, both payouts and Router residuals, actual/benchmark supply after, inventory hashes before/after, support hashes and version after, generation/inception, typed comparator evidence, closure, and active availability.
- `ComparatorAvailabilityChanged` carries generation, inception, operation digest, availability, evaluation status, and reason. `_reason` distinguishes positive-flow zero burn from nonzero synthetic withdrawal remainder, as well as not-requested, unavailable, other evaluated rejection, exact application, and exact closure.
- Every evaluated attempt emits `ComparatorWithdrawalEvaluated` with the complete mark, `E`, `F`, actual residue, synthetic burn/remainder, and application bit. Applied partials additionally emit `ComparatorExactWithdrawal` with pre/post quote and supply, explicit zero synthetic remainder, and unchanged scaled deposit accumulators.
- Partial quarantine emits the before snapshot and typed evidence. Every full exit emits `ComparatorRetired` with the complete retirement record, including before/after-attempt snapshots and per-exit evidence. Full active clearing remains unconditional.
- Public linked-library calls preserve the Router or Vault as emitter. Retained event tests derive ABI-equivalent signatures and assert exact topics/data; independent probes 1 and 5 additionally checked exact emitter uniqueness and complete payloads on a supported K1 claim/obligation/fee path and on both distinct comparator rejection reasons.

### S02 — Behavioral and gas matrix: PARTIALLY CLOSED; finding above remains open

The following repaired coverage was read for actual assertions and executed successfully, not accepted from test names:

| Required area | Executed evidence |
|---|---|
| Defensive zero-liquidity K5 rows | `DirectExitRepairMatrixTest` retains zero rows in canonical hashes, skips their core calls, and completes partial/full exits; legacy removal also skips a zero row. Probe 4 used two zero rows and rejected omission, `NONE`, and stale liquidity before exact partial/full retries. |
| Three partials, swaps, refreshed residuals, and new support | `test_repeatedPartialExitsUseNewSupplyResidualsAndNoDoubleClaims` executes three K1 partials with opposite swaps after each, new two-token claims/obligations and versions, updated supply/nonces/residual rows, consumed-ID replay rejection, and a final full exit. |
| Center/five-range recovery and later deposits | Retained tests cover center with and without a prior partial, center increase/reduce from residual liquidity, five-range residual-aware removal, exact K0 synchronization, later same-generation deposits, no-update deposit blocking, and last-holder full recovery/fresh inception. Probe 6 independently reproduced exact center recovery followed by a non-divisible later deposit and fresh-generation control. |
| Every full-exit residual leg | `DirectExitResidualMatrixTest` independently injects token0/token1 payout underpayment, claim overpayment, obligation underpayment, cross-token donation, and post-burn residual liquidity; each checks typed failure, state/balance/core rollback, and a successful exact retry. |
| Extreme core numeric boundaries | `DirectExitNumericBoundaryTest` exercises `uint128` liquidity and aggregate `SafeCastOverflow` failures on center partial/full and five-range paths, followed by supported partial/full retries. |
| Real fuzz | Two production-path fuzz tests each ran 32 cases over K1 burn/dust/swaps/full boundaries and K0 claims/obligations/full boundaries, with actual token/core/state assertions. |
| Claim negatives and reentrancy | Retained tests execute reverting, short, lying, overpaying, and wrong-token claims with exact retries. Probes 2 and 3 used authorized reentrant payout-token and claim callers, observed `ReentrantCall`, and completed exact outer/full controls without double collection. |
| Quotient overflow and zero denominator | `test_crossFlowOverflowZeroFlowAndZeroResidueControls` executes both as `UNAVAILABLE` comparator-only failures while technical settlement and quarantined deposit accumulators remain intact. |
| Closure failures | Exact closure, nonzero actual/synthetic deposit history, actual withdrawal residue, synthetic withdrawal remainder, basket/supply mismatch, retirement, clearing, and reinception controls execute successfully. |
| Operation gas | Exactly **33** normal labels and the same **33** `--gas-report` labels executed, including separately labelled counted/adversarial token K0/K1 partial/full paths. Every value exactly reproduced Repair 01's table. |
| Binding stateful cross-flow | **FAIL — finding S02 above.** Probe 7 is review-only and is not counted as retained repair coverage. |

## Executed verification

### Full suites and formatting

- Final `protocol/`: `forge test -vvv --json --offline` — **254 unique Success identities, 0 failed, 0 skipped, 0 duplicates**.
- Exact manifest comparison: **0 missing, 0 unexpected**; all **233** prior 5B identities and all **190** accepted HOOK-5A identities preserved; exactly **21** declared repair additions present and successful. No probe identity remained.
- Final Forge JSON SHA-256: `1eedbe3e4b5e4688b022d2299fdfe5062c08dd52708f932ef78699f6408929f5`.
- Repository root: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` — **77/77 OK**, including the 18 math-fixture tests.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/test_local_demo.py -v` — **17/17 OK**, including benign fresh replay and exit-library evidence controls.
- `python3 tools/demo/local_demo.py verify` — success, **33 receipts and 55 readbacks**. Evidence SHA-256 remained `0b548bb18e3d1bf2beefa75c4ace5319a5028b778b51b69677aef4c546baccbb`.
- Final `forge fmt --check` — exit 0, empty output.

### Forced build, runtime sizes, and links

Final `forge build --force --sizes --offline` compiled **123 files with Solc 0.8.26** successfully with warnings. Existing mutability warnings and Forge lint warnings/notes remain; this was not a warning-free build.

| Artifact | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleHook | 24,318 | 258 |
| EnsembleRouter | 24,095 | 481 |
| EnsembleVault | 24,064 | 512 |
| DirectExitEvidenceLib | 8,940 | 15,636 |
| DirectExitExecution | 15,258 | 9,318 |
| DirectExitLegacy | 15,063 | 9,513 |
| DirectExitComparatorMath | 2,927 | 21,649 |

Programmatic artifact readback reproduced every size. Runtime link references show Router linked to `DirectExitEvidenceLib`, `DirectExitExecution`, `DirectExitLegacy`, and `FiveRangeAllocationExecution`; Vault linked to `DirectExitEvidenceLib` and `DirectExitComparatorMath`; `DirectExitLegacy` linked to `FiveRangeAllocationExecution`. Exact deployed library addresses and deployed runtime bytes remain a deployment gate.

### Product-call gas methodology and values

`DirectExitGas.t.sol`, `DirectExitGasMatrix.t.sol`, and `DirectExitMixedDecimal.t.sol` measure `gasleft()` immediately around the external `vault.exit` call, apart from the two explicitly named deposit rows. Calldata encoding and `vm.prank` occur before measurement. Normal and `--gas-report` runs were separate, both passed, and every value below exactly matched Repair 01.

| Operation label | Normal | `--gas-report` |
|---|---:|---:|
| K0_partial_gas | 308090 | 409006 |
| K0_full_gas | 569670 | 676898 |
| K1_partial_gas | 406619 | 573395 |
| K1_full_gas | 687630 | 816230 |
| K5_partial_gas | 817838 | 1033186 |
| K5_full_gas | 1098565 | 1250901 |
| K5_crossed_partial_gas | 879943 | 1119991 |
| K5_crossed_full_gas | 1159646 | 1315882 |
| gas-k1-dust-claims-obligations | 608209 | 779013 |
| gas-k1-repeat-partial-1 | 495247 | 713159 |
| gas-k1-repeat-partial-2 | 495429 | 713365 |
| gas-k1-full-after-partials | 833322 | 989270 |
| gas-mixed-6-18-k5-partial | 817389 | 1032533 |
| gas-mixed-6-18-k5-full | 1178324 | 1322480 |
| gas-comparator-exact-proportional | 339727 | 453283 |
| gas-comparator-zero-flow | 324925 | 409209 |
| gas-comparator-zero-burn-quarantine | 342046 | 445190 |
| gas-comparator-nonzero-burn-remainder | 342180 | 445324 |
| gas-comparator-not-requested | 308510 | 409426 |
| gas-comparator-invalid-mark-unavailable | 319640 | 422724 |
| gas-comparator-forced-revert-overflow | 328715 | 431727 |
| gas-comparator-evaluated-leg-rejection | 342212 | 445368 |
| gas-comparator-exact-closure | 861129 | 927485 |
| gas-comparator-nonzero-deposit-history-closure-failure | 980511 | 1042867 |
| gas-later-deposit-accumulator-continuation | 51564 | 180280 |
| gas-center-removal-k0-remaining-sync | 321259 | 453315 |
| gas-center-removal-k0-last-holder-full | 704883 | 789751 |
| gas-five-removal-k0-remaining-sync | 321612 | 453668 |
| gas-owner-removal-fresh-inception-deposit | 406752 | 536792 |
| gas-adversarial-token-k0-partial | 355304 | 460220 |
| gas-adversarial-token-k0-full | 573112 | 693940 |
| gas-adversarial-token-k1-partial | 455744 | 626520 |
| gas-adversarial-token-k1-full | 692972 | 835172 |

These are local fixture measurements, not a universal worst-case or target-chain availability claim. Normal log SHA-256: `8ee74f584cf9d0e86afbdd9c48cd68652001c1ba8994e76b2f55c59a2543e127`; gas-report log SHA-256: `e999b4b2f919fbf4397184b5440553f69fc14db2f90edcb2bbff41ea22ac56b3`.

## Independent adversarial probes

Seven scratch-only tests used the real public Vault/Router and pinned PoolManager/token state. Every probe included a successful benign control or exact retry.

| Probe | Adversarial behavior and control |
|---|---|
| 1. Exact canonical event payload/emitter | On a K1 exit with fees, a claim, and an obligation, independently reconstructed the complete Router operation/digest and Vault event data; asserted unique Router/Vault emitters, exact indexed topics and encoded payloads, NOT_REQUESTED availability/quarantine evidence, then exact full exit. |
| 2. Authorized reentrant payout token | The token was approved as an otherwise-authorized operator and attempted nested Vault exit during payout; nested call returned `ReentrantCall`, outer exact payout succeeded once, and disarmed full exit left zero residuals. |
| 3. Authorized reentrant claim | The claim source was approved as an otherwise-authorized operator and attempted nested exit; nested call returned `ReentrantCall`, the exact outer claim paid once, consumed ID persisted, and full exit did not collect again. |
| 4. Residual inventory | Two canonical K5 zero-liquidity rows were retained; omitted rows, `NONE`, and stale liquidity all failed without supply/nonce mutation; corrected partial and full exits succeeded with exact residual hashes/core liquidity. |
| 5. Comparator reason and recovery | Zero-burn and nonzero-burn/nonzero-remainder attempts emitted distinct exact reason/evaluated/quarantine payloads with unchanged `R_A/R_S`; full retirement and fresh available generation succeeded for both. |
| 6. Recovery/deposit | After center owner removal/reset, deposit was blocked, exact K0 synchronization preserved comparator ratio and accumulators, a non-divisible later deposit added only its own residues, and full exit permitted fresh inception. |
| 7. Stateful cross-flow | Executed non-divisible deposit `(mint,residue)=(93,120)/(95,50)`, exact partial with `E=53,F=52,actualResidue=1,syntheticBurn=33,syntheticRemainder=0`, later deposit additions to `230/234`, evaluated rejection with synthetic remainder `100`, full retirement preserving `230/234`, and fresh inception. This passed but is not counted as retained repair coverage. |

Final focused result: **7 Success, 0 failed, 0 skipped**.

```text
Probe source SHA-256 before deletion:
8ce7766b9bf851e7d00f66263e0c9747cba94c22b692acb3ae8786e7711da3a8
Focused JSON SHA-256:
4c84b656f4d647459391531bf66a31ce07f327fc99051c186f7b19ad055da33a
```

The probe source, generated probe artifact directory, and probe-containing build-info were deleted. Final source/artifact/cache checks contain no probe reference, and the final 254-identity report contains no probe identity.

## Acceptance boundary and open gates

HOOK-5B remains **IMPLEMENTED LOCALLY BUT NOT SPECIFICATION-ACCEPTED**. S01 is closed; S02 requires the retained stateful cross-flow repair and fresh review before quality/security review.

The following remain explicitly open regardless of the passing local execution evidence:

- integrated Vault deposit/exit demo evidence (the current demo authenticates the core hook/allocation lifecycle and runtime/link evidence, not Vault exits);
- authenticated production marks/oracle and economic meaning of owner/test-supplied marks;
- actual target chain, selected token runtimes, PoolId/tick layout, block-gas limit and safety reserve;
- exact linked deployment addresses/runtime verification and deployment review;
- economic performance, production quality/security approval, publication, and submission approval.
