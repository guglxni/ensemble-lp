# Uniswap v4 stack decision for EnsembleLP

**Research cut-off:** 19 November 2026 (IST). **Status:** architectural research only. EnsembleLP has no source code; this report proposes neither a deployment nor a submission. Repository sources were pinned to the exact commits recorded below; current official documentation pages and matching local notes are retained under `notes/`.

## Decision

> **Coordinator precedence — integrated specification.** This report preserves an earlier worker decision tree as evidence, not the final selected design. The canonical selection is an open/standard static-fee v4 pool, a minimal `afterSwap` occupancy hook, and direct-router-owned actual core positions: raw PoolManager position calls are made by the router, so the core owner is `msg.sender` (the router) with the exact tick bounds and salt. A separate router unlock/`unlockCallback` performs the actual position changes and settles/takes currency deltas. Do not describe PositionManager/NFT ownership, permissioned-pool gating, or an exclusive-liquidity sponsor feature as the critical path; they remain evaluated alternatives whose concerns below are retained. PositionManager and SDK/API surfaces may be considered later for compatible ordinary user-owned positions or view/build conveniences, only after ownership, exact-version, license, and compatibility checks. They are not authority for custom hook-owned position or vault accounting. No API callback/proof/vault flow is tested here, and chain history or callback evidence alone is not an LP-profit receipt.

The intended core is an open/standard static-fee v4 pool with a minimal `afterSwap` observer and no liquidity-gating sponsor feature.[3][6]

The router makes the actual PoolManager position calls and is the owner identified with explicit tick bounds and salt.[5][36]

A separate router unlock/`unlockCallback` operation resolves actual settle/take deltas.[5][9] PositionManager/NFT ownership remains an evaluated alternative, not the selected critical path.

**Do not choose a private/hook-exclusive pool by default.** A `beforeAddLiquidity` / `beforeRemoveLiquidity` hook can restrict modifications to an authorized position manager, but any such pool is deliberately non-permissionless for LP actions and may be unusable through general routing, third-party liquidity UIs, or existing automation. This is an explicit market-access/security trade: test ordinary swaps and independent route discovery on target chain. If no real user benefit requires exclusive position control, leave position management open and enforce curator-only *vault* actions outside the pool.

## Product-family scan: relevant Uniswap surface

The official protocol overview identifies AMM families (v2, v3, v4) and supporting infrastructure (Universal Router, Permit2, protocol fees, The Compact, Calibur smart wallet); the official liquidity overview separately organizes LP provisioning, UniswapX filling, and Liquidity Launchpad CCA. This is enough to avoid treating “hooks” as the entire Uniswap product surface.[1][22]

| Family / component | EnsembleLP disposition | Why / what it does not solve |
|---|---|---|
| **v4 AMM / concentrated liquidity** | **Core** | Single PoolManager hosts pool; tick ranges are the allocatable object. The proposal needs range allocation and actual swap-driven occupancy. Standard v3-like curve retained.[1][2] |
| v3 | Reference only | Provides the CL model lineage; not the target integration. v4 docs call the underlying concentrated liquidity same as v3 while adding different architecture.[2] |
| v2 | Cut | Full-range constant-product liquidity does not expose the desired tick surface. No need to migrate or route across versions. |
| **PoolManager, hooks, flash accounting** | **Core source/evidence base** | Position mods and swaps happen inside manager unlock/settlement; the selected minimal hook observes swaps only. No liquidity gate, PositionManager custody, custom curve or dynamic fee is selected. Architecture remains unbuilt.[3][5][9] |
| **v4-periphery PositionManager** | Alternative review | Narrow PositionManager action and fee evidence; no selected product integration. | The pinned README/LICENSE conflict remains unresolved; source/API compatibility and end-to-end exit behavior need separate authorized verification. |
| **PoolInitializer_v4** | Pinned periphery worker source note only; not a selected dependency. | A worker recorded an initialization sentinel behavior. Do not treat the behavior/path as verified for product use until the source/license is resolved and its exact pin is independently reviewed.[33] |
| **LiquidityAmounts / TickMath / SqrtPriceMath / FullMath** | CL math references from the retained core/periphery source analysis. | A formula/helper mention is not a verified q-to-liquidity mapping; q is probability mass, not liquidity units. Use authoritative allocation/math docs and test only with a coherent legal/versioned source set.[14] |
| **StateLibrary / TransientStateLibrary** | Per-file core source references describe persistent and transient reads at their inspected pin. | Library use is not adopted or compiled; verify exact pin/import/licensing and avoid treating transient unlock data as durable product accounting.[15][16] |
| **StateView** | Off-chain/RPC reader surface described by the worker research. | Optional only; it is not canonical product state evidence unless a compatible deployment, block and readback are separately verified.[16] |
| **LPFeeLibrary / dynamic fees** | **Cut v1** | Static fee removes a price/fee policy variable and extra callback path. Dynamic fee is a pool-creation immutable feature (`0x800000` sentinel), then updates by hook/per-swap override; it will not improve occupancy measurement and creates manipulation/fee regime risks. If later tested, choose `DYNAMIC_FEE_FLAG` at initialize, constrain to safe bounds, and reason separately from protocol/hook fees.[7][8] |
| **Return deltas / custom accounting / custom curve** | **Cut** | No need to alter swap outcomes to allocate LP ranges. AsyncSwap hooks and `beforeSwap` return delta can replace or delay core swap logic.[19] Return deltas let hooks rewrite participant deltas and can bypass native concentrated liquidity; they add accounting invariants and risk for zero causality gain.[18][20] |
| **ERC-6909 claims** | **Optional later optimization; not an accounting substitute** | Internal claims can reduce token transfer overhead when kept in PoolManager and then burned/minted to resolve net deltas. A claim is an additional tokenized claim on actual manager-held currency, not NAV-free cash. First ship with ERC-20 settle/take; add claims only when gas profiling and inventory reconciliation prove benefit. Claims must be attributable by currency and owner in the vault book.[10] |
| **Universal Router / V4Router** | General swap surfaces are separate from managed position changes. | Not selected for vault rebalances; direct router/PoolManager behavior must be implemented separately. Do not vendor Universal Router without resolving its GPLv3 terms.[21][29] |
| **v4-template** | Retained starter checkout and README/license comparison only. | Not a product source dependency or selected template. Its old nested gitlinks remain distinct from separately selected library pins; see the retained checkout/pin audit, and do not imply that all licenses/transitives were cleared.[27][28][31] |
| **Permit2** | Optional periphery allowance/signature tool, not inherently required for a pre-funded router. | No product signature, API permission, spender, address or route is configured.[11][30] |
| **Subscribers / subscription notifications** | A PositionManager-specific notification pattern described in the worker source inventory. | Not needed for direct core positions and not selected for the product. No NFT subscriber flow is integrated or required.[17] |
These legacy lines are worker-proposed technical details retained as alternative source analysis, not selected product features. Use the coordinator decision above; do not promote Universal Router/Permit2/other sponsors as core merely because they appear in the evidence inventory.

The direct core-position model uses router address, explicit bounds and salt; its ownership details are bounded source evidence, not product execution.[36]

## Exact contracts and execution surfaces inspected

Pinned primary source trees live under `notes/v4-core`, `notes/v4-periphery`, `notes/v4-template`, and `notes/universal-router`; commit names and locally inspected license text are in `sources.json`. Do not silently float `main` dependencies or borrow APIs from an older implementation.

### `v4-core` — selected source base, not integrated

The following exact-source notes from the worker are retained as bounded evidence. They do not establish product imports, compiler/build compatibility or deployment. The selected coordinator path uses the router as caller/position owner, only `AFTER_SWAP_FLAG` for occupancy and a separate unlock/settle/take transaction; no liquidity gate or dynamic-fee feature is selected.

- **PoolManager unlock note:** the pinned source records callback and delta semantics. The selected architecture has a separate router unlock operation, but no router, callback, settle/take implementation or test exists in the product.
- **Pool position identity:** the selected model uses router address + explicit bounds + salt, based on the pinned core source's caller-keyed position model. The product has no stored positions or StateView readback yet; fee-growth and ownership reconciliation remain implementation/test gates.[36]
- **Hook permission-bit inventory:** the exact `Hooks.sol` bit mapping is worker source evidence only. The selected candidate is `AFTER_SWAP_FLAG = 1 << 6` with no before-add/remove gate or return-delta bits; permission mask, address mining and deployment are unbuilt, not verified for an application.[3][6]
- **Deployment:** hook address mining/permissions are future implementation work, not deployment evidence. No product hook address or manifest is asserted.[4][32]
- **`LPFeeLibrary`**: source notes record dynamic fee constants and update rules; the selected product mode is standard static-fee and has no dynamic-fee override.[7][8]
- **StateLibrary notes:** source and StateView references are version-specific and optional; no product deployment/readback or compatible compiler/import has been established.[15][16]
- **CL math note:** the worker references TickMath/amount helper families, but no pinned compatible helper dependency or tested q-to-position algorithm exists in the product. Consult MATH/ALLOCATION for authoritative transforms; probability mass is not token amount or liquidity.[2][14]

### `v4-periphery` — retained alternative analysis, not selected core

The worker inspection below is preserved to record PositionManager action shapes and risks. It is not an instruction to use PositionManager for EnsembleLP core positions. The selected path remains direct router-owned core positions and a separate unlock/settle/take operation.
The exact periphery pin's README says GPL-2.0.[37]

Its root LICENSE contains MIT license text.[26]

Representative source headers do not establish blanket reuse clearance; the repository-level conflict remains unresolved.

- **`PositionManager.modifyLiquidities(unlockData, deadline)`** is a periphery alternative. Its action/salt/recipient details are retained here as bounded source evidence, not as a selected or licensed EnsembleLP integration; review the exact file path/license before any optional use.[11][12][34]
- **PositionManager comparison:** its NFT/tokenId-salt/caller semantics differ from direct core position identity. Keep this alternative off the core path; it cannot establish custom hook-owner or vault accounting facts.[11]

- **`PoolInitializer_v4` and `HookMiner` notes:** these refer to the pinned periphery worker analysis only. Do not treat their paths or initialization/helper behavior as selected dependencies until exact source terms and build compatibility are resolved.[33][32]
- **Batch/gas notes:** the worker analysis below records possible PositionManager action-loop cost considerations; they do not set EnsembleLP gas limits or establish measured transaction costs. Any router/bin cap requires a build-time gas test.[13]

## Atomicity, inventory, and hook-exclusive tradeoffs — retained alternatives

The following worker analysis of atomicity and permissioned-pool behavior is retained to preserve its evidence and risks. The selected EnsembleLP core does **not** use a hook-exclusive/permissioned liquidity gate; this section is not a current critical-path instruction. Any future change requires a separately approved decision and tests.

### What is atomic—and what is not

A single `PoolManager.unlock` / `unlockCallback` transaction can modify old positions, mint new positions, resolve all token deltas, and revert everything if any currency delta is nonzero at lock return. That is the key use of flash accounting—not a reason to call async. When using PositionManager, one `modifyLiquidities` plan is similarly one atomic unlock; multiple independent calls/epochs are not atomic with each other.[5][9][11]

Reactive or other offchain/remote scheduler sends an ordinary later transaction/callback. It is not atomic with forecast submission, the target epoch boundary, and pool work; it can be late, duplicated, missing, reordered or fail. Store epoch and nonce, authenticate the expected callback sender/network, make close/rebalance idempotent, and expose missed-epoch state. Fallback must be explicit: keep previous distribution/positions or passive anchor; permissionless/manual trigger may close current epoch but must not impersonate automation. Do not run a Chainlink external call from every swap hook; reentrancy/state can shift across external callbacks. Read fresh valuation only in a separately guarded rebalance or fee path; stale mark must halt valuation-dependent fee/rebalance but never block exits.[20]

### Inventory reconciliation invariant (must be explicit)

For each vault and currency, reconcile **one conserved inventory equation** before/after every transaction:

`owned ERC20 balance + PM/ERC721 position principal at current `sqrtPriceX96` + collectible LP fees + ERC-6909 claims + other specifically recorded receivables - liabilities - known accrued costs = total assets in token units.`

Do not add uncollected fees twice to position/fee-growth assets; account protocol fees only where actual settlement is known. Then value the two currencies using fresh, decimal-normalized reference prices for NAV; this does not make pool spot the reference oracle. Since tick occupancy is pool execution state, it must not be conflated with external oracle truth. No future Chainlink value is available when swap occurred: record event/block context now and use a later observation only as *delayed diagnostic*, not retrospective swap-path repair. For markouts, persist the actual observed mark or enough immutable data to recreate the same historical observation; a live feed read later does not prove the price at prior horizon.

**ERC-6909 split**: in same transaction, negative delta can be settled by transfer+`sync`+`settle` or existing claims burned; positive delta can be taken as ERC20 or minted as a new claim. Claims remain redeemable against PoolManager currency, belong in inventory ledger, and must be attributable to actual hook/vault. No persistent PositionManager delta may be left open at unlock close. Begin with ERC20 take/settle to reduce claims reconciliation attack surface.[9][10]

### Positioning and market-access decision

The selected pool is open/standard: omit `beforeAddLiquidity` and `beforeRemoveLiquidity` permissioning; the selected hook only observes `afterSwap`. Direct router ownership constrains the product's own positions and vault operations, not market access for ordinary LPs. The worker's earlier hook-exclusive analysis below remains as an alternative risk study, not a current feature requirement. If later reconsidered, make a new decision and separately test ordinary route discovery and user exits.

## Oracle and delayed observation boundaries

- **Use pool `tick`/`sqrtPriceX96` for execution and occupancy**, fixed-price bucket edges mapped to ticks. This is the exact v4 state; do not call it a market-mid oracle. A swap changes current state atomically, but a price tick at each swap alone does not make time occupancy: accumulate `timestamp delta` in the *previous* bucket, update on swaps, close final interval at epoch close.
- **Use external Chainlink reference for NAV and markouts only** with feed-specific pair/decimals, freshness (`updatedAt`), round-completeness, positive answer and configured bounds; verify target chain feed addresses and sequencer status (Unichain L2) at implementation time. Do not assume a feed exists for every arbitrary token; no external price => do not crystallize fee, and safe user exit cannot depend on one unchecked stale oracle.
- **No reactive synchronous causality**: the hook cannot block until a delayed markout or remote callback. A matured markout can inform next accounting/analytics, not rewrite historic swap state or move same-epoch capital retrospectively.

## Risks and failure topology (Mermaid-ready)

```mermaid
flowchart LR
  C[Curators: signed q vectors] -->|epoch, nonce, reveal| R[Registry / epoch state]
  R -->|valid normalized q; else fallback| A[Deterministic blend + bounded weights]
  A -->|target bins + cooldown / no-trade / gas cap| V[EnsembleVault / authorized rebalance executor]
  V -->|unlock| PM[PoolManager]
  PM -->|unlockCallback| V
  V -->|old position decreases; new position mint; settle/take| PM
  PM -->|all currency deltas zero or revert entire transaction| V
  H[EnsembleHook] -->|before add/remove gate, optional| PM
  PM -->|afterSwap tick/time accrue, no oracle call| H
  U[Users / routers] -->|swap| PM
  PM -->|PoolManager events + swap tick changes| E[Event/occupancy indexer]
  E -->|at boundary: close previous-bin duration| R
  R -->|y occupancy; score q; bounded influence update| S[Forecast score ledger]
  V -->|balances + position amounts + fees + claims| N[NAV / HODL / HWM ledger]
  O[Chainlink reference feeds] -->|fresh guarded valuation / later marks only| N
  N -->|fee only if solvent, fresh, hurdle/HWM satisfied| F[Fee crystallization]
  X[Reactive scheduler/callback] -.->|delayed/duplicate/missing; authenticated idempotent task| R
  N -->|oracle failure: freeze fee/rebalance; withdrawals remain available| W[Safe withdrawal path]
```

```mermaid
flowchart TD
  Start[Epoch close / rebalance requested] --> Auth{authorized trigger and epoch nonce?}
  Auth -->|no / replay / wrong sender| Reject[Reject; no state mutation]
  Auth -->|yes| Forecast{valid timely forecast set?}
  Forecast -->|no reveal / malformed / missed callback| Fallback[Previous or passive bounded allocation; record missed epoch]
  Forecast -->|yes| Blend[Compute bounded blend off swap path]
  Fallback --> Cost
  Blend --> Cost{cooldown, max bins, min movement, gas cap and token caps pass?}
  Cost -->|no| Skip[Keep prior positions; log reason]
  Cost -->|yes| Oracle{fresh valid valuation required for this action?}
  Oracle -->|needed but stale/invalid| Hold[No oracle-dependent fee/rebalance; preserve withdrawal]
  Oracle -->|not needed or fresh| Unlock[Single PM unlock transaction]
  Unlock --> Changes[Decrease old + mint target positions]
  Changes --> Resolve{All currency deltas reconciled?}
  Resolve -->|no| Revert[Whole transaction reverts; old state retained]
  Resolve -->|yes| Verify[Check actual balances, fees, NFT/core position IDs, claims]
  Verify -->|mismatch| Pause[Pause future allocation/fee; keep safe exit]
  Verify -->|match| Commit[Record tx-bound allocation and epoch close]
```

These periphery lines are retained worker notes, not a verified test matrix for the selected product. No protocol mock or end-to-end flow has been executed; any such tests remain later acceptance criteria once the exact legal/version profile exists.
| Surface / feature | Worker-suggested future check (not run) | Current evidence status |
|---|---|---|

These retained worker cost notes are not measured EnsembleLP results or selected position-manager policy. Any concrete bin count, gas ceiling or reallocation trigger is a pre-build/test gate, not an inferred configured value.

1. **K-bin churn dominates**: every old decrease/new mint touches the PM and PoolManager, ticks, position state and transfer/delta resolution. Do not assume flash accounting makes N positions “cheap”; it mostly nets intermediate transfers within one unlock. Establish measured max bins and calldata/gas cap; only touch changed bins; no rebalance for insignificant total variation/cooldown.
2. **Swap callback overhead compounds by volume**: `afterSwap` is hot path. Store only compact previous/current bucket and accumulator; no log/exp, oracle calls, loops over curators/bins, external calls, or writes per bucket per swap. `afterSwap` accrues elapsed seconds to previous bin O(1); score math and aggregation at close.
3. **Repeated positions/cross-tick effects**: tight tick spacing crosses more initialized ticks and increases swap cost; many distinct bin endpoints initialize ticks and bloat path/gas. Prefer small K and coarse tick grid. Measure over-range behavior and realistic volume.
4. **Settlement and ERC20 edge cases**: each settle/take may call arbitrary token code; fee-on-transfer, rebasing, callback-capable or paused tokens break naïve accounting/reentrancy assumptions. Use known standard test assets or explicitly reject unsupported token behavior, protect reentrancy and test failures.
5. **Storage + signature payload**: onchain vector of C fixed-point bins and per-curator epoch scores/commit state can be expensive. Bound K, curator count and epoch retention; emit commitments/results for offchain UI but keep enough data onchain for verifiability. No per-swap forecast loops.
6. **Multicall failure controls**: exact action/parameter count/order and `amount0Max`/`amount1Max` or `amount0Min`/`amount1Min`; use explicit slippage bounds, deadline, and no “allow revert” partial execution for safety-critical rebalance. Resolve deltas last where possible. A single unlock revert is preferable to partly-applied target weights.
7. **Oracle and async calls add more work than simple CL**: ensure fresh bounded reads are isolated to non-hot path. A required oracle/callback must not become a condition for withdrawal or ordinary swap execution.
8. **Observation event cost/availability**: pool indexer/event data gives users audit trail; hook updates tick-time accumulator only on actual swap. If blocks do not reflect actual timestamp granularity or epoch calls are delayed, close at actual boundary timestamp and handle gap/late closure without assigning time incorrectly.

The following worker component-inventory, license, exact-pin and raw evidence remains preserved in full below. It is not an EnsembleLP dependency approval, source redistribution clearance, build record or product integration; use the coordinator decision above for all reader-facing conclusions.

Inspected full root LICENSE files and files containing the PoolManager, Position and `LiquidityAmounts` SPDX header from pinned full Git commits (not just search snippets). This is not legal advice and licenses may need later verification against code actually imported/distributed.

| Candidate | Exact inspected revision | Actual repository license finding | Recommendation |
|---|---|---|---|
| `Uniswap/v4-core` | `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` (2026-10-23) | Root has `licenses/BUSL_LICENSE` and `licenses/MIT_LICENSE`; README says each file labels applicable license.[35] `PoolManager.sol` and `Position.sol` are BUSL-1.1; sampled `Hooks.sol`, `LPFeeLibrary.sol`, `StateLibrary.sol`, `IPoolManager.sol`, `TickMath.sol`, `SqrtPriceMath.sol`, `FullMath.sol` are MIT.[36] BUSL text grants non-production use.[24][25] A dependency can mix licenses by file, so do not call all core “MIT.” | Core code dependency necessary; resolve BUSL scope/additional use for exact use (hackathon/nonproduction vs commercial/production), retain each notice and exact dependency commit. |
| `Uniswap/v4-periphery` | `c6e4754dab11bd38c6f08ac51c3c868569e93d64` (2026-10-26) | Root `LICENSE` is permissive MIT; inspected `PositionManager.sol`, `PoolInitializer_v4.sol`, `DeltaResolver.sol`, `Notifier.sol`, and `LiquidityAmounts.sol` each label MIT. Its `foundry.lock` pins core `59d3ecf53afa9264a16bba0e38f4c5d2231f80bc` and Permit2 `cc56ad0f3439c502c246fc5cfcc3db92bb8b7219`; that core pin itself also contains BUSL PoolManager/Position files.[26] | Use selectively and inventory submodules; license of PM does not erase core source license. |
| `uniswapfoundation/v4-template` | `1fbf95547791f0821a170b88c750cb2e04e6818b` (2025-10-28) | Root template MIT, but submodules exact revisions: OZ `uniswap-hooks` `e59fe72c110c3862eec9b332530dce49ca506bbb` MIT, whose own `lib/v4-core` pin is `a7cf038cd568801a79a9b4cf92cd5b52c95c8585` and still marks `PoolManager.sol` / `Position.sol` BUSL; its periphery pin `eeb3eff28dd5f5f17aa94180fa3610ff59b0e1c8` MIT; `hookmate` `33408fbc15e083eb0bc4205fa37cb6ba0a926f44` had no root license file found. | Template can accelerate tests but is not a blanket license grant for transitive dependencies. Avoid relying on unlicensed/unclear `hookmate`; preserve all submodule pins. |
| `Uniswap/universal-router` | `3be05ae044039af7610414da0ac36e4944eea566` (2026-11-09) | Root LICENSE is GNU GPL version 3. | Do not vendor as core protocol library; use deployed Router through interface or obtain license advice before distributing derived code. |
| `Uniswap/permit2` | `cc56ad0f3439c502c246fc5cfcc3db92bb8b7219` | MIT root license; transitive source use should still be pinned/noted. | Optional if vault funds and pays itself. |

Full relevant primary text remains under `notes/` and is referenced through exact commit URLs in `sources.json`. Newer core and periphery roots were both checked; the newer v4-core commit includes a LICENSE notice directory (two license texts) rather than a single root `LICENSE` file.

## Local evidence and citation integrity

- `notes/docs/` keeps first-party documentation `.md` retrievals; `notes/v4-core`, `notes/v4-periphery`, `notes/v4-template`, `notes/universal-router` are exact detached clones; `notes/MANIFEST.json` inventories retained files/hashes.
- `sources.json` lists citation ID, canonical URL, title, exact captured excerpt, local evidence relative path and repository pin where applicable. `citations.json` is the grounded-citations helper ledger; citations in this report are ledger IDs. Exact pages stored can contain current-documentation caveats; repository statements are pinned source findings.
- These quotes support only the adjacent technical point, not a full audit, economic performance or deployment claim. No arXiv manuscript was needed for this bounded protocol/API research.

## Summary recommendation

**Core:** ordinary open/standard static-fee v4 pool; minimal `afterSwap` occupancy hook; bounded forecast epochs; deterministic allocation with feasible standard CL positions; direct router-owned core positions keyed by router + exact tick bounds + salt; one router unlock/`unlockCallback` sequence resolving token deltas with settle/take; separate actual inventory and scoring ledgers.[5][6][9]

**Not core:** liquidity permissioning, dynamic fees, hook return deltas/custom curve, Universal Router position rebalances, or PositionManager/NFT custody.[11][14][15]

Optional SDK/API/view tools, user-owned positions, automation, oracles and subgraph remain subject to separate concrete-utility, exact-version, rights and compatibility review; none is selected for the core.[16]

If the build cannot implement and test withdrawals independent of oracle/automation and reconcile all value held both inside and outside the PoolManager, reduce the MVP to noncustodial management positions rather than accepting an accounting gap.

## Sources

[1] https://developers.uniswap.org/docs/protocols/overview — Official protocols overview
    > "Uniswap v4 is the current and recommended version for new integrations."
[2] https://developers.uniswap.org/docs/protocols/v4/concepts/architecture — Official v4 architecture
    > "Uniswap v4 inherits all of the capital efficiency gains of Uniswap v3, but provides flexibility via *hooks* and gas optimizations across the entire lifecycle."
[3] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks — Official hook concepts
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[4] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment — Official hook deployment
    > "when deploying hooks to an actual network, address mining is required"
[5] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/PoolManager.sol — v4-core PoolManager at pinned commit bea7f6d1
    > "result = IUnlockCallback(msg.sender).unlockCallback(data);"
[6] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Hooks.sol — v4-core Hooks.sol at pinned commit bea7f6d1
    > "uint160 internal constant BEFORE_ADD_LIQUIDITY_FLAG = 1 << 11;"
    > "uint160 internal constant BEFORE_INITIALIZE_FLAG = 1 << 13;
    uint160 internal constant AFTER_INITIALIZE_FLAG = 1 << 12;

    uint160 internal constant BEFORE_ADD_LIQUIDITY_FLAG = 1 << 11;
    uint160 internal constant AFTER_ADD_LIQUIDITY_FLAG = 1 << 10;

    uint160 internal constant BEFORE_REMOVE_LIQUIDITY_FLAG = 1 << 9;
    uint160 internal constant AFTER_REMOVE_LIQUIDITY_FLAG = 1 << 8;

    uint160 internal constant BEFORE_SWAP_FLAG = 1 << 7;
    uint160 internal constant AFTER_SWAP_FLAG = 1 << 6;

    uint160 internal constant BEFORE_DONATE_FLAG = 1 << 5;
    uint160 internal constant AFTER_DONATE_FLAG = 1 << 4;

    uint160 internal constant BEFORE_SWAP_RETURNS_DELTA_FLAG = 1 << 3;
    uint160 internal constant AFTER_SWAP_RETURNS_DELTA_FLAG = 1 << 2;
    uint160 internal constant AFTER_ADD_LIQUIDITY_RETURNS_DELTA_FLAG = 1 << 1;
    uint160 internal constant AFTER_REMOVE_LIQUIDITY_RETURNS_DELTA_FLAG = 1 << 0;"
[7] https://developers.uniswap.org/docs/protocols/v4/concepts/dynamic-fees — Official dynamic fee concepts
    > "In Uniswap v4, the dynamic fee capability of a pool is determined at pool creation and is immutable."
[8] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/LPFeeLibrary.sol — v4-core LPFeeLibrary at pinned commit bea7f6d1
    > "uint24 public constant DYNAMIC_FEE_FLAG = 0x800000;"
    > "/// @notice An lp fee of exactly 0b1000000... signals a dynamic fee pool. This isn't a valid static fee as it is > MAX_LP_FEE
    uint24 public constant DYNAMIC_FEE_FLAG = 0x800000;

    /// @notice the second bit of the fee returned by beforeSwap is used to signal if the stored LP fee should be overridden in this swap
    // only dynamic-fee pools can return a fee via the beforeSwap hook
    uint24 public constant OVERRIDE_FEE_FLAG = 0x400000;

    /// @notice mask to remove the override fee flag from a fee returned by the beforeSwaphook
    uint24 public constant REMOVE_OVERRIDE_MASK = 0xBFFFFF;

    /// @notice the lp fee is represented in hundredths of a bip, so the max is 100%
    uint24 public constant MAX_LP_FEE = 1000000;"
[9] https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting — Official flash accounting guide
    > "After returning execution context back to `PoolManager`, the core contract checks that balances are resolved - nothing is owed to or from the `PoolManager`."
[10] https://developers.uniswap.org/docs/protocols/v4/concepts/erc-6909 — Official ERC-6909 guide
    > "minting and burning ERC-6909 tokens are more gas-efficient"
[11] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/PositionManager.sol — v4-periphery PositionManager at pinned commit c6e4754
    > "function modifyLiquidities(bytes calldata unlockData, uint256 deadline)"
    > ") internal virtual onlyIfApproved(msgSender(), tokenId) {"
[12] https://developers.uniswap.org/docs/protocols/v4/guides/managing-liquidity/overview — Official liquidity management guide
    > "There is no dedicated `COLLECT` command. To collect fees, decrease liquidity by zero:"
[13] https://developers.uniswap.org/docs/protocols/v4/guides/managing-liquidity/batch-liquidity — Official batch liquidity guide
    > "the maximum is limited by block gas limit."
[14] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/libraries/LiquidityAmounts.sol — v4-periphery LiquidityAmounts at pinned commit c6e4754
    > "the maximum amount of liquidity received for a given amount of token0, token1"
[15] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol — v4-core StateLibrary at pinned commit bea7f6d1
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
[16] https://developers.uniswap.org/docs/protocols/v4/guides/state-view — Official StateView guide
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[17] https://developers.uniswap.org/docs/protocols/v4/concepts/subscribers — Official subscribers concepts
    > "allow for liquidity-position owners to opt-in to a contract that receives *notifications*."
[18] https://developers.uniswap.org/docs/protocols/v4/guides/custom-accounting — Official custom accounting guide
    > "Return deltas are a fundamental mechanism in Uniswap v4's custom accounting system."
[19] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/async-swap — Official async swap guide
    > "Hooks with AsyncSwap behavior should be examined very closely by both developers and users."
[20] https://developers.uniswap.org/docs/protocols/v4/security — Official v4 security framework
    > "Any external call made during `beforeSwap`, `afterSwap`, or liquidity callbacks reopens the entire execution environment."
[21] https://developers.uniswap.org/docs/protocols/universal-router/overview — Official Universal Router overview
    > "The `UniversalRouter` is an ETH and ERC20 swap router that aggregates trades across Uniswap v2, v3, and v4. It is unowned and non-upgradeable."
[22] https://developers.uniswap.org/docs/liquidity/overview — Official liquidity overview
    > "Filling is a fundamentally different activity from LP provisioning."
[24] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/licenses/BUSL_LICENSE — v4-core BUSL license at pinned commit bea7f6d1
    > "The Licensor hereby grants you the right to copy, modify, create derivative works, redistribute, and make non-production use of the Licensed Work."
[25] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/licenses/MIT_LICENSE — v4-core MIT license at pinned commit bea7f6d1
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[26] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/LICENSE — v4-periphery MIT license at pinned commit c6e4754
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[27] https://github.com/uniswapfoundation/v4-template/blob/1fbf95547791f0821a170b88c750cb2e04e6818b/README.md — v4-template README at pinned commit 1fbf9554
    > "This template provides a starting point for writing Uniswap v4 Hooks, including a simple example and preconfigured test environment."
[28] https://github.com/uniswapfoundation/v4-template/blob/1fbf95547791f0821a170b88c750cb2e04e6818b/LICENSE — v4-template MIT license at pinned commit 1fbf9554
    > "Copyright (c) 2023 saucepoint"
[29] https://github.com/Uniswap/universal-router/blob/3be05ae044039af7610414da0ac36e4944eea566/LICENSE — Universal Router GPLv3 license at pinned commit 3be05ae0
    > "GNU GENERAL PUBLIC LICENSE"
[30] https://github.com/Uniswap/permit2/blob/cc56ad0f3439c502c246fc5cfcc3db92bb8b7219/LICENSE — Permit2 MIT license at periphery pinned submodule cc56ad0f
    > "Copyright (c) 2022 Uniswap Labs"
[31] https://github.com/OpenZeppelin/uniswap-hooks/blob/e59fe72c110c3862eec9b332530dce49ca506bbb/LICENSE — OpenZeppelin Uniswap hooks MIT license at template pinned submodule e59fe72c
    > "Copyright (c) 2016-2025 Zeppelin Group Ltd"
[32] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/test/shared/HookMiner.sol — v4-periphery HookMiner test utility at pinned commit c6e4754
    > "function find(address deployer, uint160 flags, bytes memory creationCode, bytes memory constructorArgs)"
[33] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/base/PoolInitializer_v4.sol — v4-periphery PoolInitializer_v4 at pinned commit c6e4754
    > "Enables create pool + mint liquidity in a single transaction with multicall"
[34] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/libraries/Actions.sol — v4-periphery Actions at pinned commit c6e4754
    > "DEPRECATED: Vulnerable to sandwich attacks - do not use."
[35] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/README.md — v4-core LICENSE summary at pinned commit bea7f6d1
    > "Uniswap V4 Core is licensed under the Business Source License 1.1 (`BUSL-1.1`), see [BUSL_LICENSE](https://github.com/Uniswap/v4-core/blob/main/licenses/BUSL_LICENSE), and the MIT License (`MIT`), see [MIT_LICENSE](https://github.com/Uniswap/v4-core/blob/main/licenses/MIT_LICENSE). Each file in Uniswap V4 Core states the applicable license type in the header."
[36] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol — v4-core Position.sol license at pinned commit bea7f6d1
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[37] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/README.md — v4-periphery README at pinned commit c6e4754
    > "The license for Uniswap V4 Periphery is the GNU General Public License (GPL 2.0), see [LICENSE](https://github.com/Uniswap/v4-periphery/blob/main/LICENSE)."
