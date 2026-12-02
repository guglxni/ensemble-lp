# HOOK-5B Independent Production Exit Specification Review

## Verdict: FAIL

**Findings: 0 CRITICAL, 2 IMPORTANT, 0 MINOR.** The reviewed state-transition and token-accounting implementation is coherent in the exercised paths, and all declared suites pass. HOOK-5B is not specification-accepted because required canonical exit-event evidence is incomplete and the accepted behavioral/gas verification matrix is incomplete.

This is a local specification review only. It is not quality/security approval, production user-funds availability, authenticated-oracle approval, target-chain/token runtime approval, integrated Vault/exit demo evidence, deployment approval, economic approval, publication, or submission approval. The implementation receipt was treated as evidence to audit, not as approval.

## Frozen basis and integrity

Reviewed the exact manifest:

```text
verification/HOOK-5B-REVIEW-MANIFEST.json
SHA-256 0c09d25e5449d17415305c167c0b096bd34ae4585fbd4fefc0c665f91ad7bb6e
```

- All **34/34** manifest file hashes matched before review and again after probe removal/final verification.
- Binding design SHA-256 remained `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4`; `HOOK-5B-DESIGN-REVIEW-04.md` is a design-only PASS.
- All **14/14** accepted HOOK-5 preflight files remained byte-exact; preflight manifest SHA-256 remained `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`.
- **23/26** accepted HOOK-4C2 files remained byte-exact. The only differences are the authorized HOOK-5B `EnsembleHook.sol`, `EnsembleRouter.sol`, and `V4HarnessBase.t.sol`, each matching the 5B manifest. The 4C2 manifest SHA-256 remained `e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097`.
- **11/16** accepted HOOK-5A files remained byte-exact. The only differences are the authorized integration changes to `EnsembleVault.sol`, `Inventory.sol`, `VaultTypes.sol`, `TwoAssetDeposit.t.sol`, and `Inventory.t.sol`, each matching the 5B manifest. Frozen `MATH.md` and `ReturnAccounting.sol` are unchanged. The 5A manifest SHA-256 remained `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525`.
- No root Git operation, external network/RPC, deployment, credential use, publication, submission, production/retained-test/docs/demo edit, or self-repair occurred. The demo regressions used their owned loopback Anvil fixtures only. This report is the sole retained repository addition.

## Findings

### HOOK5B-S01 — IMPORTANT — Required canonical exit-event evidence is missing or incomplete

The accepted design makes event evidence part of the implementation contract, not optional telemetry:

- §6 step 10 requires Router exit evidence.
- §6 step 15 requires the Vault exit event to carry operation identity, payouts, residuals, supply, inventory hashes, support hash/version, generation/inception identity, typed comparator evidence, closure, and availability.
- §6 step 15 and §9 require distinct zero-burn and nonzero-synthetic-remainder quarantine reasons, evaluated-rejection evidence, exact-withdrawal zero-remainder evidence, and retirement evidence.

The implementation does not emit that schema:

1. `EnsembleRouter.executeDirectExit` (`EnsembleRouter.sol:201-257`) commits residual state but emits no direct-exit event.
2. `EnsembleVault.DirectExit` (`EnsembleVault.sol:84-92,475-483`) contains only digest, owner, recipient, burned shares, two payouts, and actual supply. It omits residuals, inventory hashes, support hash/version, generation/inception, comparator evidence, closure, and availability.
3. `ComparatorAvailabilityChanged` (`EnsembleVault.sol:93-99,468-474`) carries only `ComparatorEvaluationStatus`. Both zero-burn and nonzero-burn/nonzero-remainder rejections are `EVALUATED`, so the required distinct reason is absent.
4. `ComparatorRetired` (`EnsembleVault.sol:100-102,453`) omits the typed per-exit withdrawal evidence and before/after-attempt snapshots.
5. `ComparatorExactWithdrawal` (`EnsembleVault.sol:115-124,514-524`) has pre/post quote/supply and deposit accumulators but no explicit zero synthetic withdrawal remainder field.

The returned `VaultExitReceipt` is rich and the state transitions reviewed below are present, but return data does not satisfy the accepted event-level evidence requirement. No retained test asserts these event schemas or payloads.

**Required repair:** implement the accepted Router/Vault event schemas and reasons without weakening the runtime-size gates, and add exact event assertions for applied, evaluated-rejected, unavailable, not-requested, exact-closure, and unconditional-retirement paths.

### HOOK5B-S02 — IMPORTANT — The accepted behavioral and production-gas verification matrix is incomplete

The 233 green identities do not complete design §§11-14 gates 2, 3, 4, and 6.

Concrete gaps include:

- `DirectExitGas.t.sol` has only four ordinary/crossed-tick tests for K0/K1/K5. The required production-path gas variants for claims plus obligations, mixed decimals, dust, repeated partials, full-after-partials, comparator outcomes, owner-removal/K0 recovery, and separately labelled adversarial tokens are absent (design §12.2).
- No retained test exercises defensive zero-liquidity rows within canonical five-range exit inventory or residual-aware legacy removal, although the implementation contains the required skip branches.
- The required sequence of at least three partial exits with intervening swaps, refreshed supply/residuals, and one-time/new support is absent.
- Required center recovery with exact-proportional K0 synchronization and later same-generation deposit, including no-prior-partial and increase/reduce sequences, is absent. Five-range partial-then-legacy-removal K0 synchronization followed by later deposit is also absent.
- Full-residual injection does not cover every supported cash/claim/obligation/donation/residual-liquidity leg, and the required extreme-core numeric and fuzz matrices are absent.
- Several test names overstate their actual controls: `test_crossFlowOverflowZeroFlowAndZeroResidueControls` exercises zero flow but not quotient overflow/zero denominator; `test_exactFullComparatorClosureAndFailureControls` exercises exact success only; `test_revertingShortOverpayingAndWrongTokenClaimsRollback` retained only short-payment and benign controls.

The eight independent probes below close selected authorization, claim, reentrancy, residual-inventory, comparator, and center last-holder checks for this review, but they do not supply the remaining required matrix or any missing gas measurements. They were removed as required and are not represented as retained regression coverage.

**Required repair:** add and execute the complete accepted behavioral, rollback/retry, recovery, fuzz/boundary, and operation-level gas matrix on the exact production bytes, with explicit identities and normal versus `--gas-report` separation.

## Requirement trace

| Accepted requirement | Review result |
|---|---|
| Owner/operator authorization; actual supply, balance, allowance, nonce, epoch, support, inventory, recipient, and combined minOut | **PASS in implementation.** Vault authenticates before Router entry; Router/library revalidate asset boundaries. Success-only allowance/nonce/support/share transitions follow Router success. Probe 1 independently checked allowance, nonce, replay, and benign full exit. |
| K0/K1/K5 only; live-inventory omission and wrong residual rows fail closed | **PASS in implementation.** `DirectExitExecution.validateInventory` binds kind, count/order, Hook/Router current state, PoolId, Router owner, and actual core liquidity. Probe 5 checked omitted and stale residual rows followed by corrected full exit. |
| One-time Vault wiring, complete pending digest, manager unlock, Router self-call, linked delegatecall identity | **PASS in implementation.** `EnsembleRouter.sol:137-269` and `DirectExitExecution.sol:116-121` preserve the accepted authorization boundary. Direct library execution requires `address(this)==operation.router`; no library storage layout is declared. |
| Real pinned fee-growth collection, then burn; principal/fee attribution; dust; full residual zero | **PASS in implementation.** `DirectExitExecution.sol:138-238,303-316` independently computes fees/principal, checks real core deltas and residual liquidity, skips zero burn on dust, takes once per token, and enforces full residual zero. Probe 2 checked late-failure rollback of liquidity, checkpoints, global fee growth, balances, and Vault state. |
| Typed claims/obligations, actual token deltas, donations, exactly-once support consumption | **PASS in implementation.** Claims require returned and measured equality; transfers check sender/recipient deltas; consumed IDs persist. Probes 3 and 4 checked revert/short/lying/overpay/wrong-token claims, late donation rollback, and exact benign retries. |
| Actual-cash authority, exit-mediated K0 recovery, residual-aware legacy removal/reset | **PASS in implementation for reviewed paths.** Cached cash never gates exit and is assigned actual residuals after success. Legacy five-range removal uses current rows while preserving original evidence; center operations use residual liquidity. Probe 7 checked center owner-removal/reset followed by last-holder K0 full recovery and fresh inception. |
| Exact-proportional comparator, typed per-exit receipt evidence, deposit-accumulator preservation, sticky quarantine, full clear/reinception | **PASS in implementation for reviewed paths.** `DirectExitComparatorMath.sol` uses full-width `mulDiv`/`mulmod`, token-leg bounds, zero-burn/nonzero-remainder rejection, post-requote, and independent closure predicates. Probe 6 chained exact success, nonzero-residue rejection, sticky quarantine, full clear, and generation+1 inception with unchanged deposit accumulators until full clearing. |
| Canonical Router/Vault event evidence | **FAIL — HOOK5B-S01.** |
| Complete accepted test and production-gas matrix | **FAIL — HOOK5B-S02.** |
| Scope/policy preservation | **PASS apart from the findings.** No production K2-K4 admission, direct owner-operation callback, cumulative withdrawal-residue ledger, fee mint, HWM mutation, oracle gate, phase gate, or silent comparator-policy change was found. |

## Executed verification

### Full suites and formatting

- Final `protocol/`: `forge test -vvv --json --offline` — **233 unique Success identities, 0 failed, 0 skipped, 0 duplicates**.
- Exact manifest comparison: **0 missing, 0 unexpected**; all **190** accepted prior identities preserved and exactly **43** declared additions present. No probe identity remained.
- Final Forge JSON SHA-256: `d682f8bd628a818e3127409608cbde62b0c650883d10aab25a7b03008cc21a5e`.
- Repository root: `python3 -m unittest discover -s tools/tests -v` — **77/77 OK**, including the 18 math-fixture tests.
- `python3 tools/demo/test_local_demo.py -v` — **14/14 OK**, including benign fresh replay and exit-library evidence controls.
- `python3 tools/demo/local_demo.py verify` — success, **32 receipts and 55 readbacks**. Evidence SHA-256 remained `7749938c8fdaae6e9dbe1678bebbb6a63ca91f1855a8648ae8aaaf7fd29cda92`.
- Final `forge fmt --check` — exit 0, empty diff.

### Forced build, runtime sizes, and links

Final `forge build --force --sizes --offline` compiled **115 files with Solc 0.8.26** successfully with warnings. The retained mutability warnings and lint notes mean this was not a warning-free build.

| Artifact | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleHook | 24,318 | 258 |
| EnsembleRouter | 23,236 | 1,340 |
| EnsembleVault | 24,197 | 379 |
| DirectExitExecution | 15,258 | 9,318 |
| DirectExitLegacy | 15,063 | 9,513 |
| DirectExitComparatorMath | 2,927 | 21,649 |

Programmatic artifact readback reproduced every size. Link references show Router linked to `DirectExitExecution`, `DirectExitLegacy`, and `FiveRangeAllocationExecution`; Vault linked to `DirectExitComparatorMath`; `DirectExitLegacy` linked to `FiveRangeAllocationExecution`. Exact deployed library addresses and deployed runtime bytes remain a deployment gate.

### Product-call gas methodology and values

`DirectExitGas.t.sol:10-18` measures `gasleft()` immediately around the external `vault.exit` call. Normal values exactly reproduced the manifest; the separate `--gas-report` run produced different values and was not substituted for product-call normal evidence. Both runs passed **4/4**.

| Fixture | Normal partial | Normal full | Gas-report partial | Gas-report full |
|---|---:|---:|---:|---:|
| K0 | 252,049 | 506,557 | 352,965 | 611,285 |
| K1 | 338,230 | 612,186 | 505,018 | 738,286 |
| K5 | 699,642 | 973,377 | 914,978 | 1,123,201 |
| K5 crossed tick | 761,749 | 1,034,462 | 1,001,785 | 1,188,186 |

The methodology is sound for these fixtures. The required broader matrix is missing as finding S02 describes; no universal worst-case or target-chain availability claim is made.

## Independent adversarial probes

Eight scratch-only tests used the real public Vault/Router and pinned PoolManager/token state. Every probe included a successful benign control or exact retry.

| Probe | Adversarial behavior and control |
|---|---|
| 1. Allowance/nonce/success-only burn | Unauthorized and under-approved operator, stale nonce, and replay failed without mutation; exact allowance succeeded once and owner full exit succeeded. |
| 2. Reentrant claim plus late failure | Nested Vault exit was rejected; excessive minOut rolled back core liquidity, fee checkpoints/global growth, balances, support, nonce, and shares. Exact retry succeeded once. |
| 3. Claim mismatch matrix | Reverting, short, lying, overpaying, and wrong-token claims each reverted with complete cash/support/share restoration; exact claim and later full exit succeeded. |
| 4. Full-exit donation residual | Cross-token donation during a claim caused full-exit rollback; disabling donation allowed exact full settlement with zero residuals. |
| 5. Wrong residual inventory | K0 omission and stale post-partial rows failed; corrected residual rows allowed full exit and zero inventory/cash. |
| 6. Exact versus nonzero-residue comparator | Exact proportional transition preserved availability and deposit accumulators; subsequent nonzero-burn/nonzero-remainder attempt quarantined without comparator mutation; later attempt stayed unavailable; full exit cleared and fresh inception succeeded. |
| 7. Last-holder K0 recovery | After center owner removal/reset and actual/cache desynchronization, `B=T` K0 exit paid actual residuals, cleared supply/cash/comparator, and permitted generation+1 deposit. |
| 8. Reentrant payout token | Token-initiated nested Vault exit was blocked while the outer exact payout succeeded once; disarmed full exit completed with zero residuals. |

Final focused result: **8 Success, 0 failed, 0 skipped**.

```text
Probe source SHA-256 before deletion:
dfe71068484e0cf79ee9f7cde79d8e12e6153da7350be2bb3e4c9bd64f9c47e1

Focused JSON SHA-256:
d6ac0a523351f01fc85762202ad2a27cd5d5223213622a405674cc3f9a76277f
```

The probe source, generated probe artifact directory, and probe-containing build-info were deleted. Final forced build/cache checks contain no probe reference, and the final 233-identity report contains no probe identity.

## Acceptance boundary and open gates

HOOK-5B remains **IMPLEMENTED LOCALLY BUT NOT SPECIFICATION-ACCEPTED**. S01 and S02 must be repaired and freshly reviewed before quality/security review.

The following remain explicitly open regardless of the passing local execution evidence:

- authenticated production marks/oracle and economic meaning of owner/test-supplied marks;
- actual target chain, selected token runtimes, PoolId/tick layout, block-gas limit and safety reserve;
- integrated Vault deposit/exit demo evidence (the current 14-test demo is the core hook/allocation lifecycle only);
- exact linked deployment addresses/runtime verification and deployment review;
- economic performance, production security, publication, and submission approval.
