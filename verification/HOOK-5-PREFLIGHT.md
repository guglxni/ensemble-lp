# HOOK-5 Preflight: direct-core exit attribution and K<=5 gas/stack

## Status and scope

**PREFLIGHT PASS for the retained test-only fixtures. Production vault/exit: `NOT_IMPLEMENTED`.**

This receipt establishes the exact pinned-v4 direct-core primitives and a bounded test-only call sequence for the proposed exit in `docs/CONTRACTS.md` section 7.1. It does not implement or approve a vault, share token, production exit, production router change, deployment, or user-funds availability. No production vault/router/hook/controller source was edited.

Retained additions are uncommitted and limited to:

- `protocol/test/fixtures/ExitPreflightRouter.sol` — explicitly TEST-ONLY, non-production direct-core probe; no shares or production ledger.
- `protocol/test/integration/ExitPreflight.t.sol` — real PoolManager/token/swap integration probes.
- `verification/HOOK-5-PREFLIGHT.md` — this receipt.

No Git, network/RPC, deployment, credential, publication, or submission operation was used. Generated logs and baseline/final identity data are in owned scratch at `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook5-preflight/`.

## Frozen source and exact attribution proof

The selected dependency is `Uniswap/v4-core` commit `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` (`protocol/dependencies.lock.json:13-25`). Toolchain is Forge `1.5.0-stable` (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Solc `0.8.26`, Cancun, optimizer 200, via-IR (`protocol/foundry.toml:1-14`).

There is no separately named `_modifyLiquidity` function in this pinned path. The complete equivalent call path is:

```text
PoolManager.modifyLiquidity
  -> Pool.modifyLiquidity (internal library function)
     -> Position.update
```

The complete relevant paths were read, not inferred from an ABI:

1. **Caller, PoolId, owner, and signed decomposition.** `protocol/lib/v4-core/src/PoolManager.sol:145-184` derives `PoolId` from the supplied `PoolKey` (151), passes `owner: msg.sender` with lower/upper/salt to the pool (158-168), computes `callerDelta = principalDelta + feesAccrued` (170-171), and accounts that caller delta to `msg.sender` (183). `PoolManager.unlock` rejects nested unlock and requires zero outstanding deltas before relocking (104-114).
2. **Zero-liquidity behavior.** `protocol/lib/v4-core/src/libraries/Pool.sol:146-238` skips tick/liquidity updates when `liquidityDelta == 0` (159-181), but still reads fee growth and calls `Position.update` (183-193). Principal amounts are computed only inside `if (liquidityDelta != 0)` (206-237). Thus a zero-liquidity call has zero principal and returns the fee delta.
3. **Exact position identity and fee checkpoint.** `protocol/lib/v4-core/src/libraries/Position.sol:34-41,48-67` keys state by `keccak256(abi.encodePacked(owner,tickLower,tickUpper,salt))`. `Position.update` at lines 76-102 rejects a zero-liquidity poke on an empty position (84-86), leaves liquidity unchanged for a zero delta (84-89), computes fees from the pre-update liquidity and fee-growth difference (82,91-97), then checkpoints both fee-growth fields (99-101).
4. **Independent read path.** `protocol/lib/v4-core/src/libraries/StateLibrary.sol:230-242` reads the same owner/lower/upper/salt position key. Lines 298-322 calculate current fee growth inside from global and per-tick state. The tests independently compute `mulDiv(currentInside-lastInside,L,Q128)` before exit and compare it to the actual zero-liquidity call result.
5. **Subsequent burn.** After the zero-liquidity call checkpoints current fee growth, the immediately following negative burn sees no further fee-growth difference. The probe requires `burnFees.amount0() == burnFees.amount1() == 0` and treats the nonnegative burn caller delta as reduction-only principal (`ExitPreflightRouter.sol:308-337`). Independent `SqrtPriceMath` calculations at the actual current tick must equal those principal atoms exactly.

**Real-call conclusion:** for every retained nonempty position, the zero-liquidity `modifyLiquidity` call collected all independently computed currently attributable fees with zero principal and unchanged liquidity. The immediately subsequent negative burn returned the independently computed reduction principal with zero further fees. No decomposition failure occurred, so no STOP blocker applies to this fixture envelope.

## Bounded test-only sequence

`ExitPreflightRouter.sol:174-193,253-395` implements the following sequence inside one real `PoolManager.unlock`:

1. Validate the configured exact `PoolKey`/`PoolId`, authoritative ordered rows, `K<=5`, `0<B<=T`, recipients, and snapshot pre-exit free ERC20 cash before unlock. Position rows are bound in `(lower,upper,salt)` order for the single configured PoolId; owner is always `address(probe)` (`418-432`). B/T are test evidence only.
2. For each authoritative position, read `(L,feeGrowthLast)` and current fee growth, independently calculate attributable fees, then call `modifyLiquidity(...,liquidityDelta=0,salt)` (`267-306`). Require actual `feesAccrued` to equal the independent amount, `callerDelta == feesAccrued`, and unchanged liquidity.
3. Compute `LiqBurn=L` for `B=T`, otherwise `floor(B*L/T)` with `FullMath.mulDiv`. Call negative `modifyLiquidity` (`308-337`). Require zero burn fees, exact remaining liquidity, and record actual reduction-only principal.
4. Compute each `PositionFeePay=floor(B*AttributableFeeBefore/T)` and aggregate signed caller deltas with checked `int256` addition (`339-351,434-439`).
5. Take the aggregate core output exactly once per token to the probe and require `coreTaken == collectedFees + reductionPrincipal` (`354-360,459-471`).
6. Collect the declared test non-position claims after the core mutations and measure actual token balance deltas (`362-366,473-488`). A missing, reverting, or short claim therefore tests rollback of the preceding core mutations, not merely pre-validation.
7. Compute `NetCash=preExitFreeCash+actualClaim-namedObligation`, `PositionExitPay=principal+feePay`, `CashClaimPay=floor(B*NetCash/T)`, and combined per-token payout (`368-377`). In-flight fees and principal are not included in pre-exit free cash.
8. Enforce each min-out against the combined actual payout, transfer that payout to the recipient, and pay named obligations to their separate recipient (`378-385,496-507`). Excess collected fees and cash rounding residues remain probe backing for partial exits.
9. For `B=T`, require every enumerated position to have zero remaining liquidity and both supported probe token balances to be zero (`389-394`).

Any failure reverts the complete manager unlock. The fixture has no share burn/supply deduction and no production authorization or residual ledger.

## Behavioral evidence

All behavioral cases use a real `PoolManager`, real router-owned positions, real `MockERC20` transfers, and real swaps through the existing narrow `TestSwapRouter`. Ordinary fixtures use a no-hook pool with fee 3000, tick spacing 60, opening tick 0, nested ranges from +/-600 through +/-3000, and liquidity `1e18 + i*1e15 + 3`. Two actual exact-input swaps of `2e18` atoms in opposite directions generate nonzero token0 and token1 fees for every measured position.

- **K=1, B=25/T=100:** independent fee attribution, zero-principal collection, principal-only burn, exact combined min-out on both tokens, exact manager/probe/recipient/claim-source/obligation reconciliation, and retained backing all pass. Liquidity burn is `250000000000000000`; remaining liquidity is `750000000000000003`.
- **K=1, B=T=100:** full liquidity burn, all fees paid, all supported cash/claims resolved, named obligations paid, zero enumerated position liquidity, and zero probe token residuals pass.
- **K=5, B=25/T=100:** all five legs have nonzero fees in both tokens and exact principal/fee separation. Free cash `(1001,2003)` plus claims `(107,211)` less obligations `(7,11)` gives net cash `(1101,2203)` and partial cash payments `(275,550)`. Cash floor residues are `(1,3)` atoms; liquidity rows have remainder 3 modulo 4, and at least one actual fee division also has a floor residue. Unredeemed fees and residues remain probe backing.
- **K=5, B=T=100:** every position is zero afterward and supported residual probe cash is zero in both tokens.
- **Mixed 6/18 decimals:** the K=1 partial case passes using raw token-atomic units without decimal normalization (`1001` and `2003` pre-exit cash atoms).
- **Min-out:** excessive token0 and token1 minima each revert after core work and claim collection; position liquidity, fee-growth checkpoints, manager/probe/recipient/source/obligation balances are unchanged, and an exact retry succeeds (`ExitPreflight.t.sol:518-541`).
- **Position/set binding:** omitted rows, altered salt, and wrong PoolKey/PoolId revert without mutation; the valid retry succeeds (`543-575`).
- **K>5:** six-row setup and six-row exit revert before mutation; a valid K=5 retry succeeds (`577-602`).
- **Claims:** both a reverting claim and a short-paid claim roll back all core and token state, including fee-growth checkpoints; a valid retry succeeds (`604-626`).
- **High work:** K=5 uses `1e20`-atom swaps in both directions. The first swap crosses every lower initialized tick (actual tick asserted `<-3000`), and the opposite swap crosses back through the initialized ranges. Every position still has nonzero fees in both tokens and exact reconciliation passes (`183-197,651-663`).

## Gas and stack measurements

Primary values below are direct `gasleft()` deltas around the actual external `probe.exit(request)` call in the normal focused Forge run. The separate `--gas-report` mode produced different instrumentation-context values; those are shown separately, not averaged or substituted. All fixtures touch every position, generate nonzero fees in both tokens, collect claims, pay obligations, and transfer combined payouts.

| Fixture | Normal `gasleft()` partial B=25/T=100 | Normal `gasleft()` full B=T | `--gas-report` partial | `--gas-report` full |
|---|---:|---:|---:|---:|
| K=1 ordinary | 265,410 | 267,268 | 380,746 | 354,592 |
| K=2 ordinary | 358,244 | 361,796 | 504,808 | 457,960 |
| K=3 ordinary | 451,207 | 456,453 | 628,999 | 561,433 |
| K=4 ordinary | 546,408 | 553,745 | 755,428 | 667,565 |
| K=5 ordinary | 642,033 | 651,365 | 882,281 | 774,013 |
| K=5 crossed-tick high-work | 638,884 | 648,216 | 879,132 | 770,852 |

The normal-run K=5 full probe value **651,365** is **363,644 gas above** the accepted HOOK-4C2 router full-removal fixture **287,721** (about 2.264x). This is not a like-for-like regression comparison: the accepted router performs one negative modification per position, while this probe performs a zero-liquidity collection plus a burn per position, generates fees in both tokens, collects non-position claims, pays named obligations, and transfers combined user payouts. Implementations and fixtures differ.

The focused `--gas-report` table also passed and reported `exit` min/average/median/max of **32,559 / 477,286 / 373,124 / 866,662** over **29 calls**, including expected reverts and non-measurement cases. Those function aggregates are not the per-fixture `gasleft()` table.

Final K=1..5 code compiles and runs with via-IR; there is no final stack-too-deep failure. An intermediate optional test-only expectation/logging variant did hit Yul `var_sharesBurned is 1 too deep in the stack`; that extra instrumentation was removed. The final fixture retains core's wrapping fee-growth subtraction, while the ordinary independent expectation helper does not rely on fee-growth wraparound. This is not a claim that arbitrary deeper test or production nesting is stack-safe.

These are fixture measurements, not universal worst-case bounds. High-work values can be slightly lower than ordinary values because tick/storage state differs; no monotonic or adversarial-token guarantee is inferred.

## Supported envelope and core limits

This preflight supports only the measured envelope:

- one configured no-hook PoolId with zero hook delta, ordinary ERC20 semantics, K=1..5 ordered nonempty positions, and a positive burn for every partial position;
- 18/18 and mixed 6/18 decimal `MockERC20` fixtures, fee 3000, spacing 60, the declared nested ticks and swap sizes above;
- one measured claim source and explicitly paid named obligations in a single test exit; B/T supplied as evidence rather than an actual share supply;
- exact standard-token balance deltas. Native currency, ERC6909-claim settlement, rebasing, fee-on-transfer, underpaying, arbitrary callback/reentrant tokens, and arbitrary non-position claims are not supported by this proof.

A zero-liquidity poke on an empty position reverts `CannotUpdateEmptyPosition` (`Position.sol:84-86`). This probe also rejects a partial computed `LiqBurn == 0` (`ExitPreflightRouter.sol:308-312`); production policy for dust liquidity remains unresolved.

HOOK-4C2 Q02 remains applicable: the probe's checked `int256` aggregation does not remove pinned-core `int128` bounds. `PoolManager.sol:164` casts liquidity delta, `Pool.sol:192` casts fees, and `PoolManager.sol:291-295,349-365` casts take/settle amounts. Extreme aggregate/token/core-liquidity values can revert. HOOK-4C2 Q05 also remains applicable: token behavior, tick crossings, storage state, fees, and linked runtime affect gas. The accepted Hook has only 596 runtime bytes of EIP-170 margin.

## Executed verification and actual outputs

Commands ran separately from the indicated working directories, offline.

1. `protocol/`: `forge test --match-path test/integration/ExitPreflight.t.sol -vv --offline` — exit 0; **11 passed, 0 failed, 0 skipped**. Normal gas logs are the primary table above.
2. `protocol/`: `forge test --match-path test/integration/ExitPreflight.t.sol --gas-report -vv --offline` — exit 0; **11 passed, 0 failed, 0 skipped**; gas-report values and function summary above.
3. `protocol/`: `forge test -vvv --json --offline` — exit 0; **165 unique Success identities, 0 failed, 0 skipped, 0 duplicates**. Final JSON SHA-256: `9038dca47d308d254973901f403c68f69b8682395386e76c0f38b813c1bd7033`.
4. Programmatic baseline/final comparison — **154/154 pre-existing identities preserved**, 11 added, zero missing/unexpected identities.
5. Repository root: `python -m unittest tools.tests.test_math_fixture -v` — exit 0; **18/18 passed**, `OK` in 0.067s.
6. `protocol/`: `forge fmt --check` — exit 0, no output.
7. `protocol/`: `forge build --force --sizes --offline` — exit 0; **92 files** compiled with Solc 0.8.26 in 63.77s. The build is not warning-free: the nine retained `AllocationMath.t.sol` mutability warnings and existing lint notes remain.
8. Forced-build sizes are unchanged for accepted production contracts: Controller **11,351** runtime bytes, Hook **23,980** (596 margin), Router **21,116** (3,460 margin), FiveRangeAllocationExecution **14,172**. The test-only probe artifact is **14,329** runtime bytes; test contracts are not deployment candidates.
9. Protected-tree hash comparison — **7,733 baseline files, 0 changed, 0 missing**; only the two authorized Solidity probe files were added before this receipt. No existing source/test/config/docs/dependency/manifest file changed.

### Exact added test identities (11)

1. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_gasK1ThroughK5PartialAndFull()`
2. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_highWorkK5CrossedTickPartialAndFullGas()`
3. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_k1FullExitLeavesNoEnumeratedPositionOrSupportedCashResidual()`
4. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_k5FullExitLeavesNoEnumeratedPositionOrSupportedCashResidual()`
5. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_k5PartialExitReconcilesEveryLegAndRetainsFloorResidues()`
6. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_kAboveFiveRejectedBeforeMutationAndValidRetrySucceeds()`
7. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_minOutFailureRollsBackCoreClaimsAndAllowsExactRetry()`
8. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_omittedWrongPositionAndWrongPoolAreAtomicWithValidRetry()`
9. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_uncollectableAndShortClaimsRollBackCoreAndAllowValidRetry()`
10. `test/integration/ExitPreflight.t.sol:ExitPreflightTest::test_zeroLiquidityCollectionThenNegativeBurnK1Partial()`
11. `test/integration/ExitPreflight.t.sol:MixedDecimalExitPreflightTest::test_mixedSixEighteenDecimalPartialExitUsesAtomicUnits()`

**Total after additions: 165/165 Success.**

### Retained source hashes

```text
35ba8abcca58eea0bad312acd1f4d119e7c8a76875f964cc8644f01d8a5b2da1  protocol/test/integration/ExitPreflight.t.sol
4337b70a6e1ae068af28f30c5bf7ff007dec573b1a201da63c948711ac548af1  protocol/test/fixtures/ExitPreflightRouter.sol
3b6ab111dadf613e3cfd617e4b1c6ab75b5445cd15cbe52d7c6207fc02449717  protocol/lib/v4-core/src/PoolManager.sol
59c493035ad25d56f24a457e8b40d9d1e3784504b8ff13d171db1eb25c6f128e  protocol/lib/v4-core/src/libraries/Pool.sol
3dc4e2ad1564fa94eddf3ff06ce9ac592c9d578ea64ca194050382da454c8fcb  protocol/lib/v4-core/src/libraries/Position.sol
eebdbc1b6e431072ce5521b9e1b603d43831e3b6e062743e6665e070d5cf8a1a  protocol/lib/v4-core/src/libraries/StateLibrary.sol
```

## Unresolved production design questions

1. **Active-phase residual ledger:** repeated partial exits, remaining-holder entitlements, fee/cash floor residues, one-time obligation settlement, and active-phase ledger updates are not designed or implemented by this probe.
2. **Vault authorization:** the production caller/vault/router pending-operation digest, reentrancy boundary, recipient binding, and exact unlock authorization remain to be specified and reviewed.
3. **Share supply:** no share token exists here. Real `B`, authenticated `T`, burn/supply deduction, replay prevention, and success-only ledger mutation remain unimplemented.
4. **Authoritative inventory:** production must bind the actual ordered position ledger across phases/epochs, prevent omitted or unidentifiable inventory, and define behavior for dust burns and K>5.
5. **Claims and obligations:** the test claim source is not a production adapter. Supported claim enumeration/attribution/collection, liability funding/payment, unsupported-claim handling, and full-last-holder settlement remain open.
6. **Deployment/profile gates:** production needs its actual token/pool/tick/hook-delta configuration, adversarial gas profile, extreme `int128`/core-limit policy, linked runtime verification, and fresh specification plus quality/security reviews.

The coordinator must independently rerun these fixtures and obtain fresh review before any production vault/exit work. This receipt is test support only; **real vault/exit remains `NOT_IMPLEMENTED`**.
