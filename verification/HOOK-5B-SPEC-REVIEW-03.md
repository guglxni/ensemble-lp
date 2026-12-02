# HOOK-5B Independent Production Exit Specification Review 03

## Verdict: PASS

**Findings: 0 CRITICAL, 0 IMPORTANT, 0 MINOR specification gaps.** Prior **S01 remains closed with no regression**, and prior **S02 is now closed**: the retained real public Vault/Router flow executes the complete required deposit → exact partial → later deposit → evaluated rejection → non-exact retirement → fresh-generation inception sequence with exact state and evidence assertions.

This is local specification acceptance of the exact manifest bytes only. It is not quality/security approval, production user-funds availability, authenticated-oracle approval, target-chain/token runtime approval, integrated Vault/exit demo evidence, deployment approval, economic approval, publication, or submission approval. The repair receipt was audited as evidence, not treated as independent acceptance.

## Frozen basis and integrity

Reviewed the exact manifest:

```text
verification/HOOK-5B-REVIEW-MANIFEST-03.json
SHA-256 3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be
```

- All **47/47** manifest file hashes matched before review and again after probe removal/final verification. No manifest file changed during review.
- Binding design SHA-256 remained `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4`; `HOOK-5B-DESIGN-REVIEW-04.md` remained `8be8d6e14c0518031742289e180e72e9d538f1c5417b7132a7843e80238bd01c`.
- Accepted HOOK-5A acceptance and manifest SHA-256 values remained `7b53c98406d7ef839ed012225229d538e6bb3feacfcbd083c7e210f603124614` and `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525`.
- All **14/14** accepted HOOK-5 preflight files remained byte-exact; preflight manifest SHA-256 remained `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`.
- **23/26** accepted HOOK-4C2 files remained byte-exact. The only differences are the authorized HOOK-5B `EnsembleHook.sol`, `EnsembleRouter.sol`, and `V4HarnessBase.t.sol`, each matching the 5B manifest. The 4C2 manifest SHA-256 remained `e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097`.
- **11/16** accepted HOOK-5A files remained byte-exact. The only differences are the authorized integration changes to `EnsembleVault.sol`, `Inventory.sol`, `VaultTypes.sol`, `TwoAssetDeposit.t.sol`, and `Inventory.t.sol`, each matching the 5B manifest.
- Prior 5B manifest, failed review, manifest-02, and review-02 SHA-256 values remained `0c09d25e5449d17415305c167c0b096bd34ae4585fbd4fefc0c665f91ad7bb6e`, `d7d649d67845461f2c3301e7da1f944e12f698f4cbf2e3761ab1a54ff81c8d92`, `d938e01a1cd81ff55a87b1620dcfca11f478e90b6680e913ebc72485d7cbe7a3`, and `5d3480109863601a19a2138d1c8d767015fbf269f96292160ff85fe8d2880742` respectively.
- No root Git operation, external network/RPC, deployment, credential use, publication, submission, production/retained-test/docs/demo edit, or self-repair occurred. Demo regressions used their owned loopback Anvil fixtures only. This report is the sole retained repository addition.

## Prior-finding closure

### S01 — Canonical event evidence: CLOSED; no regression

The accepted schema and actual settlement wiring remain present:

- `EnsembleRouter.executeDirectExit` calls `DirectExitEvidenceLib.emitRouterExit` only after execution and residual-inventory commit. The public linked-library call preserves the Router as emitter and includes the complete operation and technical receipt.
- `DirectExitEvidenceLib.finalizeExit` performs the isolated comparator attempt, writes retirement history before unconditional full-exit clearing, and emits Vault `DirectExit`, availability, quarantine/retirement, and exact-withdrawal evidence as applicable.
- Every evaluated attempt emits `ComparatorWithdrawalEvaluated` with the complete mark, entitlement `E`, withdrawal `F`, actual residue, synthetic burn/remainder, and application bit. Exact partials additionally emit explicit zero synthetic remainder and unchanged scaled deposit accumulators.
- `_reason` still distinguishes not-requested, unavailable, positive-flow zero burn, nonzero synthetic withdrawal remainder, other evaluated rejection, exact application, and exact closure.
- Retained event tests independently derive ABI-equivalent signatures and assert topics, payloads, and emitter identities. New probe 2 below additionally required exactly one canonical Router/Vault/retirement event per path and rejected any matching signature from the wrong emitter on both non-exact retirement and exact-closure control paths.

### S02 — Behavioral and gas matrix: CLOSED

The new retained `DirectExitCrossFlowTest` inherits the production Vault base without a test-only comparator setter, storage write, or state injection. Its public Vault/Router/token sequence was read assertion-by-assertion and executed successfully. The exact continuous evidence is:

| Ordered transition | Exact entitlement, payout, residue, and arithmetic evidence | Exact post-state and historical evidence |
|---|---|---|
| Inception | `deposit(50,50,100)` at `1/1`; actual/synthetic mint `100/100` | Supply `100/100`; cash and passive basket `50/50`; generation 1; available; zero scaled accumulators |
| Non-divisible deposit | At `2/1`, flow `136`, pre-NAV/supply `150/100`; mint `90/90`; `136*100 = 90*150 + 100` | Supply `190/190`; cash/basket `80/126`; `R_A=R_S=100`; same generation/inception; Router balances `80/126` |
| Exact-proportional partial | Burn `96/190`; payout `40/63`; `E=104`, `F=103`, actual residue `1`; synthetic burn `95`, remainder `0`; `103*190 = 95*206` | Actual/synthetic supply `94/95`; cash/basket `40/63`; `R_A=R_S=100` unchanged; available; non-exact partial closure flag; exact ALICE/Router token deltas |
| Later independent residue-producing deposit | Flow `36`; actual `36*94 = 32*103 + 88`; synthetic `36*95 = 33*103 + 21` | Supply `126/128`; cash/basket `57/82`; accumulators exactly `100+88=188` and `100+21=121`; same generation/inception; available |
| Evaluated rejection | Burn `3/126`; technical payout `1/1`; `E=3`, `F=2`, actual residue `1`; synthetic burn `1`, remainder `117`; `2*128 = 1*139 + 117` | Technical supply/cash become `123` and `56/81`; synthetic basket/supply remain `57/82` and `128`; accumulators remain `188/121`; sticky unavailable; preview and deposit revert `ComparatorUnavailable` without supply/token mutation |
| Non-exact full retirement | Burn `123/123`; payout `56/81`; `E=F=137`, actual residue `0`; synthetic burn `126`, remainder `22`; `137*128 = 126*139 + 22` | Retirement binds operation/generation/inception and preserves before/after-attempt basket `57/82`, synthetic supply `128`, and historical `188/121`; `exactClosure=false`; active cash/basket/supply/accumulators/hash clear; ALICE recovers all generation 1 principal |
| Fresh generation inception | `deposit(1,1,2)` at `1/1`; mint `2/2`; zero residues | Generation 2 and new hash; supply `2/2`; cash/basket `1/1`; active accumulators zero; available; generation 1 inception history remains readable |

This closes the sole review-02 completion failure with retained regression coverage, rather than relying on the earlier review-only probe or on the test name.

The remainder of the repaired behavioral matrix was re-executed in the full 255-identity suite: defensive zero-liquidity rows, repeated partials with swaps/refreshed support, center/five-range recovery and later deposits, every supported residual-injection leg, extreme numeric boundaries, real fuzz, claim/reentrancy negatives, overflow/zero-denominator controls, closure predicates, and the complete operation-gas matrix. No missing, removed, skipped, duplicated, or unexpected identity was found.

## Mutation-sensitivity evidence classification

Repair 02's evidence is **test-strengthening evidence, not historical behavioral RED**. The first valid complete retained flow already passed. A later bounded mutation weakened only the positive-flow comparator guard from `syntheticBurn != 0 && syntheticRemainder == 0` to `syntheticBurn != 0`; the retained cross-flow then failed, demonstrating sensitivity to acceptance of a nonzero synthetic remainder. Restoration passed.

The receipt's three log digests were recomputed and matched:

- First valid PASS: `047d7b67b9dc4dd698b5142ec467552cc7f29efb8ce1f763a5c166c995fb7ad7`.
- Mutation RED: `c00fc25379a77b1ac8bf6c28eee3700f7c89aebcc0a0fc6e24d0b632648737b9`.
- Restored PASS: `d9f384142fbc44f92a01eba670b9750170947e78cb4e88c9429242ded90e046f`.

This reviewer did not mutate production code. The final production library hash remained `27c598b32f2ff36221494cd137526bb1168273c24f16877a8b72cc6c0523331b`.

## Executed verification

### Full suites and formatting

- Initial `protocol/`: `forge test -vvv --json --offline` — **255 unique Success identities, 0 failed, 0 skipped, 0 duplicates**. JSON SHA-256 `fa62a8bbd46bf7111bc17708f1e424199a5c52a8fca37ff61ab36a58990c7864`.
- Final post-probe-removal run — **255 unique Success identities, 0 failed, 0 skipped, 0 duplicates**, with no probe identity. JSON SHA-256 `1567a2bcbc5adfb6762cfbba9472c0a3912ae7b4887d2bbd8919ade797bf0c0c`.
- Exact manifest comparison on both runs: **0 missing, 0 unexpected**; all **254** prior 5B identities and all **190** accepted HOOK-5A identities preserved; exactly the one declared `DirectExitCrossFlowTest` addition present and successful.
- Repository root: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` — **77/77 OK**, including 18 math-fixture tests. Log SHA-256 `17197eb762608945e2f1342df4fabcd250c8f802be13ee2fdb0728697eb10681`.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/test_local_demo.py -v` — **17/17 OK**. Log SHA-256 `36fec8a2b4fdbae350806830eb7974c8fcec325924e53c47bc4b33f0a550f0cf`.
- `python3 tools/demo/local_demo.py verify` — success, **33 receipts and 55 readbacks**. Evidence SHA-256 remained `0b548bb18e3d1bf2beefa75c4ace5319a5028b778b51b69677aef4c546baccbb`.
- Final `forge fmt --check` — exit 0, empty output; SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

### Forced build, runtime sizes, and links

Final `forge build --force --sizes --offline` compiled **124 files with Solc 0.8.26** successfully with warnings. Existing mutability warnings and Forge lint warnings/notes remain; this was not a warning-free build. Size-log SHA-256 `02741c9b779b112e797046321d953bcf12259ece82f881bd41ea0acd3e649fc4`.

| Artifact | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleHook | 24,318 | 258 |
| EnsembleRouter | 24,095 | 481 |
| EnsembleVault | 24,064 | 512 |
| DirectExitEvidenceLib | 8,940 | 15,636 |
| DirectExitExecution | 15,258 | 9,318 |
| DirectExitLegacy | 15,063 | 9,513 |
| DirectExitComparatorMath | 2,927 | 21,649 |

Programmatic artifact readback reproduced every size after normalizing link placeholders. Runtime link references show Router linked to `DirectExitEvidenceLib`, `DirectExitExecution`, `DirectExitLegacy`, and `FiveRangeAllocationExecution`; Vault linked to `DirectExitEvidenceLib` and `DirectExitComparatorMath`; `DirectExitLegacy` linked to `FiveRangeAllocationExecution`. Exact deployed library addresses and deployed runtime bytes remain a deployment gate.

### Product-call gas methodology and unchanged labels

`DirectExitGas.t.sol`, `DirectExitGasMatrix.t.sol`, and `DirectExitMixedDecimal.t.sol` measure `gasleft()` immediately around the external `vault.exit` call, apart from the explicitly named deposit rows. Normal and `--gas-report` runs were separate, both passed, and programmatic comparison found exactly **33 labels in each**, identical label sets, and every value exactly equal to Repair 01.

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

These are local fixture measurements, not a universal worst-case or target-chain availability claim. Normal log SHA-256 `194ca753a4c5b0aa82b42fc6c3bd398d2b73ca10719fdc41859a8fb6f950eadf`; gas-report log SHA-256 `4662aec809cdee5cc2cea5eefc71135e15471b52011750f51a14a09fb6adf29a`.

## New independent adversarial probes

Two new scratch-only tests used the real public production Vault/Router/token path. Both included benign controls and exact arithmetic/event assertions; neither used a test-only Vault setter or storage injection.

1. **Cross-flow residue substitution with a distinct vector.** Executed inception `5/5`, non-divisible deposit `1/5` at `2/1` (`7*10 = 4*15 + 10`), exact partial burn `8/14` with payout `3/5`, `E=9,F=8`, actual residue `1`, synthetic burn `7`, remainder `0`, then later deposit `1/1` with independent residues `4/6`. The accumulators became exactly `14/16`, with no withdrawal term. A later burn `3/7` technically paid `1/2`, produced `E=4,F=3`, actual residue `1`, synthetic burn `2`, remainder `4` (`3*8 = 2*10 + 4`), and left basket/supply and `14/16` unchanged while blocking deposits. The canonical evaluated event was required exactly once from the Vault, never from the Router, with the complete mark and exact `4/3/1/2/4/false` payload. Non-exact retirement preserved `14/16`; fresh generation 2 inception started at zero and available.
2. **Retirement/reinception and canonical emitter substitution.** A full exit with zero per-exit and synthetic withdrawal residues but nonzero deposit history correctly recorded `exactClosure=false`, preserved historical `10/10`, cleared active state, and allowed fresh inception. The test required exactly one Router `DirectExitEvidence`, one Vault `DirectExit`, and one Vault `ComparatorRetired`, rejecting any matching event signature from the wrong emitter and comparing the full retirement payload. A benign generation 2 full exit then recorded `exactClosure=true`, zero residues/history, exact retirement payload, and reason `EXACT_CLOSURE`; generation 1 and 2 inception history remained distinct and readable.

Focused result: **2 Success, 0 failed, 0 skipped**.

```text
Probe source SHA-256 before deletion:
98e9a850579f72fbd6d137547ecd6fe794b1e9f018dcc5178c922f3fb654c96f
Focused JSON SHA-256:
f8d03f4ddcc5d0bad1f2d3bc339c0935d3b1989dd27d12a15078227cf01ad0ae
```

The probe source and its scratch-only output/cache directories were deleted. Final protocol source/artifact/cache searches contain no probe reference, and the final 255-identity report contains no probe identity.

## Acceptance boundary and open gates

HOOK-5B is **SPECIFICATION-ACCEPTED LOCALLY on the exact reviewed bytes**. Fresh quality/security review is the next required review gate; this PASS does not grant it.

The following remain explicitly open:

- integrated Vault deposit/exit demo evidence (the current demo authenticates the core hook/allocation lifecycle and runtime/link evidence, not Vault exits);
- authenticated production marks/oracle and economic meaning of owner/test-supplied marks;
- actual target chain, selected token runtimes, PoolId/tick layout, block-gas limit and safety reserve;
- exact linked deployment addresses/runtime verification and deployment review;
- economic performance, production quality/security approval, publication, and submission approval.
