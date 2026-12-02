# HOOK-5 Independent Preflight Quality and Security Review

## Verdict: APPROVED — preflight evidence only

Zero **CRITICAL** and zero **IMPORTANT** findings. The retained test-only fixture, integration tests, receipt, and manifest provide sound evidence for the pinned direct-core decomposition and bounded `K<=5` exit sequence. Two new adversarial real-PoolManager probes passed with benign retry controls and were removed.

This approval is limited to preflight evidence quality. Production vault/exit remains **`NOT_IMPLEMENTED`**. This is not production vault approval, user-funds availability, deployment approval, economic security, worst-case gas, publication, submission, or submission eligibility.

## Findings

- **CRITICAL:** none.
- **IMPORTANT:** none.
- **MINOR:** no undisclosed preflight-blocking defect. The numeric, token, authorization, share, inventory, claim, and residual-ledger limits below remain mandatory production constraints rather than implemented safety claims.

## Frozen surface and drift check

Prerequisite: `verification/HOOK-5-PREFLIGHT-SPEC-REVIEW.md` verdict **PASS**, SHA-256 `d4a7fbd696ceb3f12343866e105ef40a892a257909479e6975bec1c9970f928b`.

Reviewed the exact `verification/HOOK-5-PREFLIGHT-MANIFEST.json`, SHA-256 `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`, including:

```text
4337b70a6e1ae068af28f30c5bf7ff007dec573b1a201da63c948711ac548af1  protocol/test/fixtures/ExitPreflightRouter.sol
35ba8abcca58eea0bad312acd1f4d119e7c8a76875f964cc8644f01d8a5b2da1  protocol/test/integration/ExitPreflight.t.sol
2ba2ab4099b6c2dd5834b314bc36612c3dc70cd3afddb160797701e68dd30a9c  verification/HOOK-5-PREFLIGHT.md
```

- Recomputed **14/14 HOOK-5 manifest hashes** before review and after probe removal/final verification: exact matches, zero missing files.
- Recomputed all **26/26 accepted HOOK-4C2 manifest hashes** after final verification: exact matches. This covers the accepted production source, existing tests, configuration, dependencies, documentation, and prior review artifacts.
- The manifest hash itself remained unchanged. No production file drift was detected.
- No root Git operation, production edit, network/RPC call, deployment, credential use, publication, or submission operation occurred.

## 1. Test-oracle independence and accounting — PASS

The tests do not merely compare the fixture's receipt with itself. Before mutation they independently read position liquidity, position fee checkpoints, current fee-growth-inside, and slot0; calculate fees and reduction principal; then compare those expectations with actual core return values, subsequent position state, and token-atomic manager/probe/recipient/source/obligation balances (`ExitPreflight.t.sol:229-330,332-433`).

The oracle uses the same pinned `StateLibrary`, `FullMath`, `TickMath`, and `SqrtPriceMath` primitives as core. It therefore validates integration wiring, branch orientation, decomposition, and accounting against independent pre-state reads, not a second independent implementation of pinned-core mathematics. That limitation is appropriate to this preflight and is not presented as formal verification of v4-core.

The accounting matches `docs/CONTRACTS.md` §7.1:

- `LiqBurn=L` for `B=T`, otherwise `floor(B*L/T)` with a nonzero partial burn required.
- Zero-liquidity collection is required to return exactly the independently calculated attributable fees and no principal; the immediate burn must return zero further fees and exact reduction principal.
- One core take per token equals collected fees plus reduction principal.
- Pre-exit free cash excludes in-flight fees/principal. Claims are measured by actual balance deltas, named obligations are paid separately, and combined per-token minima apply to the actual payout.
- Partial-exit backing equals unredeemed fees plus cash/fee floor residues without another transfer leg. Full exit requires zero enumerated liquidity and zero supported probe token balances.

K=1/K=5 partial/full, mixed 6/18-decimal atoms, both-token fees, floor residues, and exact balance reconciliation all passed. No double count, sign reversal, unsupported residual-zero claim, or cash/principal conflation was found.

## 2. Overflow, sign, and cast behavior — PASS within declared bounds

`ExitPreflightRouter.sol:267-360,434-471` checks collection/burn signs before unsigned conversion, uses `FullMath.mulDiv` for B/T calculations, checks `int256` aggregate addition, and reconciles exact core takes. The burn conversion is bounded by `0<LiqBurn<=L<=uint128.max`; the negative `int256` passed to core is therefore exact. Pinned core subsequently performs checked `int128` casts for liquidity, fees, take, and settle (`PoolManager.sol:145-183,291-295,349-365`; `SafeCast.sol:37-58`).

No accepted overflow, underflow, truncation, or negative-to-unsigned wrap was found. Extreme per-call or aggregate values at/above core `int128` limits remain fail-closed availability boundaries, not supported evidence. The fixture's wrapping fee-growth subtraction matches `Position.sol:91-101`, but the retained ordinary test oracle does not establish an organic fee-growth-wraparound case. The receipt expressly preserves this limit at `HOOK-5-PREFLIGHT.md:87,100-102`.

## 3. Claims, callbacks, rollback, and retry validity — PASS

The retained tests exercise late token0/token1 min-out failures, reverting claims, and short-paying claims after real core work. They snapshot position liquidity/checkpoints and all relevant token balances, assert restoration, and then succeed with an exact valid retry. Omitted/wrong positions, wrong pool, and `K>5` fail before mutation and also have valid retry controls.

These are not bare `expectRevert` assertions. The new probes below additionally snapshot global fee growth, active liquidity, lower/upper tick liquidity and fee-growth-outside, tick bitmaps, callback storage, and all relevant balances, reducing the risk of a selected-state false positive. Expected payouts are computed from pre-retry state rather than from already-mutated post-exit state.

Pinned `PoolManager.unlock` rejects nested unlock and requires zero outstanding deltas before relocking. Exact token balance checks reject lying or underpaying callbacks rather than trusting returned amounts. Arbitrary token behavior and arbitrary production claim adapters remain outside the supported envelope.

## 4. Gas instrumentation — PASS, fixture-bounded

The primary values are direct `gasleft()` deltas immediately around the external `probe.exit(request)` call (`ExitPreflight.t.sol:628-667`). Normal and `--gas-report` contexts remain separate. Fresh runs reproduced every retained value exactly:

| Fixture | Normal partial | Normal full | Gas-report partial | Gas-report full |
|---|---:|---:|---:|---:|
| K=1 ordinary | 265,410 | 267,268 | 380,746 | 354,592 |
| K=2 ordinary | 358,244 | 361,796 | 504,808 | 457,960 |
| K=3 ordinary | 451,207 | 456,453 | 628,999 | 561,433 |
| K=4 ordinary | 546,408 | 553,745 | 755,428 | 667,565 |
| K=5 ordinary | 642,033 | 651,365 | 882,281 | 774,013 |
| K=5 crossed-tick high-work | 638,884 | 648,216 | 879,132 | 770,852 |

The gas-report `exit` summary also reproduced min/average/median/max **32,559 / 477,286 / 373,124 / 866,662 over 29 calls**. These include expected reverts and are not substituted for the per-fixture measurements. Whole-test Forge gas is not used as product-call gas. No universal worst-case or like-for-like HOOK-4C2 regression claim is supported.

## 5. New independent adversarial real-PoolManager probes

Two scratch-only tests used the real pinned PoolManager, real router-owned liquidity, real ERC20 transfers, and real opposite-direction swaps. Both included exact state snapshots and successful benign retries.

1. **Reentrant, lying, underpaying claim callback.** During token0 claim collection, the callback attempted a second `probe.exit` with the same request. Real core rejected the nested unlock with `AlreadyUnlocked`. The callback then returned the expected amount while transferring one atom less, causing `ClaimMismatch`. Position state/checkpoints, global fee growth, active liquidity, tick state/bitmaps, callback storage, and all measured balances rolled back. A retry with the same reentrant attempt but exact payment succeeded; exactly one nested attempt was recorded, core again rejected it, and the outer exit reconciled exact payouts with no immediate fee double collection.
2. **Cross-token donation and full-exit residual detection.** During token0 claim collection, the callback paid the exact token0 claim but donated one token1 atom outside token0's balance-delta measurement. The later token1 claim still measured its exact expected delta, so the donated atom was not included in net cash. `B=T` reverted `FullExitResidual`; all core, tick, callback, claim, and token state was restored. Disabling the donation allowed the identical full exit to succeed with zero position liquidity and zero supported probe residuals.

Focused result: **2 passed, 0 failed, 0 skipped**.

```text
Scratch probe source SHA-256 before deletion:
7a6d2818c42613e4894ca49ba825d32af377b46beb9478e4d1bcf34d7711aed3
Focused probe JSON SHA-256:
0e271df109cb30c00029e326b82626a51a75a193ead07a676e4654e4bfb52163
```

The probe source, generated probe artifact, JSON, and owned scratch directory were removed. No probe identity appears in the final full-suite report.

The prerequisite specification review separately reported deleted scratch probes for empty-position rejection, zero-fee collection, repeated checkpoints/partial reductions, and exact dust `LiqBurn=0`. Those are not retained test identities and were not counted as newly reproduced by this review. Organic fee-growth wraparound and extreme `int128` boundaries remain unproved.

## 6. Executed final verification

Commands ran separately from their indicated working directories, offline where applicable.

- `protocol/`: `forge test --match-path test/integration/ExitPreflight.t.sol -vv --offline` — exit 0; **11 passed, 0 failed, 0 skipped**; normal gas values above.
- `protocol/`: `forge test --match-path test/integration/ExitPreflight.t.sol --gas-report -vv --offline` — exit 0; **11 passed, 0 failed, 0 skipped**; separate gas-report values above.
- `protocol/`: `forge test -vvv --json --offline` — exit 0; **165 unique Success identities, 0 failed, 0 skipped, 0 duplicates**. Fresh JSON SHA-256: `de7c3b47a53ce094ec2ce0d0b4352417d8fa1a6874e51a48e24eefaa8a010a4e`.
- Programmatic comparison — **165/165 exact manifest identities**, **154/154 prior identities preserved**, exactly **11/11 declared additions**, zero missing/unexpected identities, and no scratch-probe identity.
- Repository root: `python3 -m unittest tools.tests.test_math_fixture -v` — exit 0; **18/18 passed**, `OK`.
- `protocol/`: `forge fmt --check` — exit 0, no output.
- `protocol/`: `forge build --force --sizes --offline` — exit 0; **92 files** compiled with Solc 0.8.26 in 63.17s. The nine retained `AllocationMath.t.sol` mutability warnings and existing lint notes remain; this is not a warning-free build.
- Artifact readback — Controller **11,351** runtime bytes, Hook **23,980** (596 margin), Router **21,116** (3,460 margin), FiveRangeAllocationExecution **14,172**, and test-only ExitPreflightRouter **14,329**. Accepted production sizes are unchanged.

## 7. Production constraints that remain open

The receipt keeps the test-only boundary clear at `HOOK-5-PREFLIGHT.md:5-15,53,91-102,145-154`: supplied B/T are evidence, not authenticated shares; there is no production authorization, share burn, residual ledger, or production claims adapter. The fixture's comments and interface names reinforce that boundary. Nothing in the passing probes converts those simplifications into production safety.

Before production vault/exit approval, the exact production bytes still need:

1. authenticated vault/router caller, pending-operation and recipient/request binding, replay prevention, and reentrancy controls;
2. real share supply, authenticated `T`, success-only burn/supply deduction, and remaining-holder entitlements;
3. authoritative cross-phase/epoch inventory, omitted/unidentifiable inventory handling, dust policy, and K>5 policy;
4. repeated-partial-exit residual accounting, floor residues, and one-time obligation settlement;
5. production claim enumeration/attribution/collection, liability funding, unsupported-claim behavior, and last-holder residual settlement;
6. actual token/pool/hook-delta configuration, adversarial token/callback tests, organic fee-growth wraparound and extreme core numeric policy, adversarial gas profile, linked runtime/address verification, and fresh specification plus quality/security review.

Native currency, ERC6909 claims, rebasing/fee-on-transfer/underpaying/reentrant tokens, arbitrary callbacks/claims, and unprofiled gas remain unsupported by this evidence.

## Acceptance boundary

**APPROVED for the exact test-only HOOK-5 preflight evidence.** No CRITICAL or IMPORTANT evidence-quality or security defect was reproduced or derived. Production vault/exit is not implemented or approved; no deployment, economic, publication, submission, or submission-eligibility claim is made.
