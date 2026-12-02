# HOOK-5 Independent Preflight Specification and Methodology Review

## Verdict: PASS — preflight only

The retained HOOK-5 preflight is a valid test-only basis to **begin production vault/exit design**. No blocking specification, attribution, accounting, rollback, gas-methodology, or evidence-integrity finding was reproduced or derived from the reviewed source.

This PASS does **not** approve a production vault or exit, user-funds availability, deployment, economic security, worst-case gas, publication, submission, or submission eligibility. Production vault/exit remains `NOT_IMPLEMENTED`.

## Findings

- **CRITICAL:** none.
- **IMPORTANT:** none.
- **MINOR:** no new preflight-blocking issue. The explicitly declared support limits and unresolved production design questions remain mandatory gates, not optional follow-up polish.

## Frozen review surface and hash integrity

Reviewed `verification/HOOK-5-PREFLIGHT-MANIFEST.json` (14 files), `verification/HOOK-5-PREFLIGHT.md`, `protocol/test/fixtures/ExitPreflightRouter.sol`, and `protocol/test/integration/ExitPreflight.t.sol` against `docs/CONTRACTS.md` §7.1 and `PLAN.md` §6.

```text
HOOK-5 manifest SHA-256:
8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912
```

- Recomputed all **14/14 HOOK-5 manifest hashes before review**: exact matches.
- Recomputed all **14/14 after scratch-probe removal and final verification**: exact matches; zero changed or missing files.
- Recomputed the accepted **26/26 HOOK-4C2 manifest hashes** after final verification: exact matches, including accepted production source, tests, configuration, documentation, and accepted review artifacts.
- No root Git operation, production edit, network/RPC call, deployment, credential use, publication, or submission operation occurred.
- The temporary independent probe was deleted. This report is the only retained repository addition from this review.

## 1. Exact pinned-core attribution and decomposition — PASS

The reviewed source is the locked `Uniswap/v4-core` revision `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`, compiled with Solc 0.8.26, Cancun, via-IR, optimizer 200.

The receipt correctly names the actual path; there is no separate `_modifyLiquidity` function in this pin:

```text
PoolManager.modifyLiquidity
  -> Pool.modifyLiquidity
     -> Position.update
```

Source review confirmed:

1. **Owner and position identity.** `PoolManager.sol:151-168` derives `PoolId` from the complete supplied `PoolKey`, sets `owner: msg.sender`, and forwards lower, upper, and salt. `Position.sol:34-67` and `StateLibrary.sol:230-242` use the same `keccak256(abi.encodePacked(owner,lower,upper,salt))` identity. The fixture's owner is the probe/router, not the external requester.
2. **Signed decomposition.** `PoolManager.sol:158-183` computes `callerDelta = principalDelta + feesAccrued` and accounts it to the caller. `Pool.sol:183-237` separates fee calculation from principal calculation.
3. **Zero-liquidity collection.** `Pool.sol:159-181` skips tick/liquidity updates for zero delta, while `183-193` still reads fee growth and calls `Position.update`. Principal is computed only under `liquidityDelta != 0` at `206-237`. Thus a nonempty zero-delta call is fee-only with unchanged liquidity.
4. **Empty-position and checkpoint behavior.** `Position.sol:82-101` rejects a zero-delta poke when stored liquidity is zero, calculates fees from pre-update liquidity and the fee-growth difference, then checkpoints both current fee-growth fields. An immediate burn in the same unlock therefore has zero further fees absent intervening fee growth.
5. **Independent read orientation.** `StateLibrary.sol:298-322` has the same three orientations as `Pool.sol:488-510`: `current < lower`, `current >= upper`, and in-range. The tests calculate `mulDiv(currentInside-lastInside,L,Q128)` before mutation and compare it with the real core call, rather than accepting a self-reported receipt alone.
6. **Principal orientation and rounding.** The test oracle uses actual slot0 and the same lower/current/upper branches as core. `SqrtPriceMath.sol:261-287` confirms that negative liquidity uses the unsigned amount functions with `roundUp=false`; the test's `false` argument is correctly oriented for reduction principal.

The methodology is not circular merely because the expectation uses pinned `StateLibrary`/`SqrtPriceMath`: the expectation is anchored to independent state reads and checked against actual `PoolManager` mutation results and token balances. Source review also checked the read/oracle branches directly against the mutation path.

## 2. B/T arithmetic, cash separation, residues, and full exit — PASS

The fixture implements the CONTRACTS §7.1 formulas in raw token-atomic units:

```text
LiqBurn_i = L_i                                      when B=T
LiqBurn_i = floor(B*L_i/T)                           otherwise
PositionFeePay_{i,j} = floor(B*AttributableFee_{i,j}/T)
NetCash_j = preExitFreeCash_j + actualClaim_j - namedObligation_j
CashClaimPay_j = floor(B*NetCash_j/T)
Payout_j = sum_i(reductionPrincipal_{i,j} + PositionFeePay_{i,j}) + CashClaimPay_j
```

The accounting is internally closed:

- Pre-exit cash is snapshotted before core fee/principal collection, so in-flight fees and principal cannot enter the cash leg.
- Exactly one core take per token equals `collectedFees + reductionPrincipal`.
- Previously collected fees already in free cash are not collected again by the current-position fee leg.
- Partial-exit probe backing equals `(collectedFees-positionFeePay) + (netCash-cashClaimPay)`, covering unredeemed fees and floor residues without another transfer leg.
- Named obligations are paid separately, not added to user payout.
- At `B=T`, full liquidity is burned, all attributable fees and supported net cash are paid, every enumerated position is zero, and both supported probe token balances must be zero.

The K=1/K=5 partial and full tests independently recompute every leg, actual manager/probe/recipient/source/obligation balance, fee and liquidity floor residue, mixed 6/18-decimal atomic behavior, and full residual rule. No double count or unsupported residual-zero claim was found.

Repeated-exit holder accounting is deliberately **not** approved: real share supply updates, remaining-holder entitlements, one-time obligation handling, and residual-ledger mutation remain open production design questions.

## 3. Atomic failure and retry methodology — PASS

The retained tests exercise real PoolManager state and token movements, not mock-only revert assertions:

- token0 and token1 min-out failures occur after core work and claim collection, restore position liquidity and fee-growth checkpoints plus all measured balances, and allow exact valid retry;
- omitted rows, altered salt, and wrong PoolKey/PoolId fail without mutation, followed by valid retry;
- six-row setup and six-row exit reject before mutation, followed by valid K=5 retry;
- reverting and short-paying claims roll back preceding core mutations and checkpoints, followed by valid retry.

`PoolManager.unlock` also requires zero outstanding deltas before relocking. The fixture's exact settle/take and standard-token balance checks fail closed for the declared envelope.

## 4. Gas and stack methodology — PASS, fixture-bounded

The primary measurements are direct `gasleft()` deltas around the external `probe.exit(request)` call. The separate `--gas-report` context is reported separately and is not averaged with or substituted for normal-run values.

Fresh runs reproduced every retained value:

| Fixture | Normal partial | Normal full | Gas-report partial | Gas-report full |
|---|---:|---:|---:|---:|
| K=1 ordinary | 265,410 | 267,268 | 380,746 | 354,592 |
| K=2 ordinary | 358,244 | 361,796 | 504,808 | 457,960 |
| K=3 ordinary | 451,207 | 456,453 | 628,999 | 561,433 |
| K=4 ordinary | 546,408 | 553,745 | 755,428 | 667,565 |
| K=5 ordinary | 642,033 | 651,365 | 882,281 | 774,013 |
| K=5 crossed-tick high-work | 638,884 | 648,216 | 879,132 | 770,852 |

The high-work control uses real opposite-direction swaps, asserts the first tick is below -3000 and the second moves back, and still requires nonzero token0/token1 fees and exact reconciliation on all five positions. The gas-report function summary also reproduced `exit` min/average/median/max **32,559 / 477,286 / 373,124 / 866,662 over 29 calls**.

These are not universal worst-case bounds. The receipt correctly warns that token behavior, tick/storage state, fees, hook deltas, linked runtime, and extreme core `int128` limits can change availability and gas. It also avoids a like-for-like regression claim against HOOK-4C2 removal. Final via-IR compilation and execution found no retained stack-too-deep failure.

## 5. New independent real-PoolManager probes

Three scratch-only tests used a separate raw-core operator, real `PoolManager`, real ERC20 tokens, and real swaps. They did not merely duplicate the builder's receipt assertions.

1. **Empty-position rejection plus zero-fee benign control.** A zero-delta poke on an empty position reverted `CannotUpdateEmptyPosition`. A newly minted nonempty position then performed zero-fee/zero-principal collection with unchanged liquidity and checkpoints; a subsequent burn returned independently calculated principal, zero fees, exact remaining liquidity, and exact manager/operator token changes.
2. **Repeated partial-exit checkpoints.** After real fees, the first collection matched the independent fee oracle. An immediate second collection returned zero in both tokens and did not change manager balances. After a 25% principal burn and new swaps, the next collection matched fees calculated using the **reduced** liquidity, and a second burn again returned principal only. This directly checked no fee double collection and correct repeated checkpoint behavior.
3. **Exact dust `LiqBurn=0` plus full-burn control.** With `B=1` and `T=2*L`, the floor formula produced exactly zero. Passing signed zero to core behaved as fee collection, not a principal reduction: fees were paid and liquidity stayed unchanged. A subsequent full burn returned principal with zero further fees and left zero liquidity. This confirms why the fixture rejects dust burns and why production must define an explicit policy.

Results: **3 passed, 0 failed, 0 skipped**.

```text
Scratch probe source SHA-256 before deletion:
35cd1e8ff6559ee39aafc7d3e21e3d816fa163996a27963ae1af2255d3842fa4

Focused probe JSON SHA-256:
1f04ef77710b89ab453c613ff6a0b57b877ed196ffa7193f1bdff29711f8e4ba
```

All probe source and owned scratch reports/configuration were removed after evidence capture.

## 6. Executed final verification

Commands ran separately from their indicated working directories, offline where applicable.

- `protocol/`: `forge test --match-path test/integration/ExitPreflight.t.sol -vv --offline` — exit 0; **11 passed, 0 failed, 0 skipped**; normal gas values above.
- `protocol/`: `forge test --match-path test/integration/ExitPreflight.t.sol --gas-report -vv --offline` — exit 0; **11 passed, 0 failed, 0 skipped**; separate gas-report values above.
- `protocol/`: `forge test -vvv --json --offline` — exit 0; **165 unique Success identities, 0 failed, 0 skipped, 0 duplicates**. Fresh JSON SHA-256: `bfc3dfa1f9a232ff6fbcf6d95145280f14f015423cd32fee3653bd39ed4c45cc`.
- Programmatic identity comparison — **154/154 prior identities preserved**, exactly the declared **11 additions**, **165 total**, zero missing/unexpected identities, and no scratch-probe identity retained.
- Repository root: `python3 -m unittest tools.tests.test_math_fixture -v` — exit 0; **18/18 passed**, `OK`.
- `protocol/`: `forge fmt --check` — exit 0, no output.
- `protocol/`: `forge build --force --sizes --offline` — exit 0; **92 files** compiled with Solc 0.8.26 in 63.49s. The nine retained `AllocationMath.t.sol` mutability warnings and existing lint notes remain; this is not a warning-free build.
- Artifact readback — Controller **11,351** runtime bytes, Hook **23,980** (596 margin), Router **21,116** (3,460 margin), FiveRangeAllocationExecution **14,172**, and test-only ExitPreflightRouter **14,329**. Accepted production sizes are unchanged.

## 7. Production gates that remain unresolved

The preflight is truthful and sufficiently explicit about its unsupported envelope: one configured no-hook PoolId, zero hook delta, ordinary ERC20 semantics, K=1..5 ordered nonempty positions, declared nested ticks/swaps, one measured claim source, and supplied B/T evidence. Native currency, ERC6909 claims, rebasing/fee-on-transfer/underpaying/reentrant tokens, arbitrary claims, dust burns, and K>5 are not approved by this evidence.

Before any production user-funds claim, the following still require design, implementation, real integration tests, and fresh specification plus quality/security review:

1. authenticated vault/router caller, pending-operation digest, recipient/request binding, replay prevention, and reentrancy boundary;
2. real share token/supply, authenticated `T`, actual burn/supply deduction, and success-only mutation;
3. authoritative cross-phase/epoch inventory, omitted/unidentifiable inventory handling, dust policy, and K>5 policy;
4. repeated-partial-exit residual ledger, remaining-holder entitlements, floor residues, and one-time obligation settlement;
5. production claim enumeration/attribution/collection and liability funding/payment, including last-holder residual settlement;
6. actual token/pool/hook-delta configuration, adversarial gas profile, extreme `int128`/core-liquidity policy, linked runtime/address verification, and deployment review.

## Acceptance boundary

**PASS for beginning production vault/exit design only.** The pinned-core decomposition, B/T accounting, rollback methodology, bounded K=1..5 gas evidence, unsupported envelope, and evidence manifest are sound for that purpose. Nothing in this review implements or approves a vault, production exit, deployment, economic security, user-funds availability, publication, or submission.
