---
document: ensemble-lp-integration-decisions
version: 0.1.0
state: proposed integration decision record; source facts are bounded reads, no product integration
---

# Why use—or intentionally not use—each technology

**Coordinator selection:** use an open/standard static-fee v4 pool, a minimal `afterSwap` occupancy hook (no liquidity gate), and direct-router-owned core positions. The router itself calls PoolManager position methods, so the core owner is the router with explicit bounds and salt; a separate router unlock/`unlockCallback` handles position changes and settle/take. PositionManager/NFT custody, reactive/API wrappers, and sponsor-specific integrations are not the critical path. This file is a proposed integration decision record; evidence below is source/metadata reading only, and no project integration was run. It does not claim that sponsor use, product execution, prize eligibility, or end-to-end compatibility has been verified.

## 1. Core stack: actual technical responsibility

The coordinator selection above is the current integration disposition. The table below is a bounded interface/technology inventory; candidate descriptions are not adoption or execution claims.

| Capability | Actual utility in the mechanism | Decision and essential gate |
|---|---|---|
| **Uniswap v4 router/positions** | Direct router-owned core positions keyed by router address, explicit bounds and salt; separate unlock/settle/take. | Selected architecture only; no router, positions, hook or transaction exists in the product. |
| **`afterSwap` observation** | An O(1) callback would accrue elapsed time to the old tick bin, then record the new tick. | Selected hook surface is `AFTER_SWAP_FLAG` only; no hook code or execution exists.[16][228] |
| **`beforeSwap`** | Could change fees, react to an attested input or invoke other actions; no prediction comes in before the actual first swap retroactively. | **Not selected** first core. Forecasts commit before epoch; tick occupancy has a previous-tick seam in after-Swap already; defer dynamic fees/insider whitelist swap decisions. Target rather than trade flow remains primary mechanism. |
| **Static fee tier** | Standard pool's fee is fixed at pool creation; no custom fee policy needed for occupancy measurement. | **Selected static-fee mode.** Dynamic-fee capability is not selected and must not be read into the core design.[64][229] |
| **PoolManager unlock/settlement** | One narrow router would modify its owned positions and settle/take deltas in a separate unlock callback. | This is selected architecture, not a product callback implementation, build or test.[66][226] |
| **State and event views** | PoolManager events and read views can provide candidate evidence once a real deployment exists. | No project PoolKey, position, StateView call or receipt is selected; a zero-PoolId smoke result is not product evidence.[76][231] |
| **Range allocation** | A deterministic adapter maps accepted forecasts into target ranges; it may need to be infeasible and preserve the input without applying. | Selected as a proposed surface only, not a proven liquidity-ratio mapping; use the math/allocation specification and later feasibility tests. |
| **Two-token vault interface** | A custom two-token redemption is a proposed product boundary. | It is not labeled ERC-4626; no shares, vault, inventory ledger or exit code exists, and any single-asset adapter would require separate specification/tests.[320] |
| **SDK/view helpers** | Optional calculations or lookups for supported ordinary user-owned positions may be evaluated. | The root `Uniswap/sdks` API metadata was null; retained v4-sdk license/version/Node findings are package-specific. No app dependency or code execution; not authoritative for custom router/hook positions.[218] |
| **Uniswap LP API** | Key-gated transaction builder documented by Uniswap for supported v3/v4 position flows. | Optional only for a compatible, authorized ordinary user-owned position; not core execution or authority for the custom hook/router-owned position or vault. Exact `.md` docs were checked in the repo audit; no API key/call or compatible EnsembleLP transaction was tested.[58][45] |
| **User token-conversion API** | A swap API could help a future, separately approved deposit conversion. | No API key/call, supported-chain response, signer, token route or receipt is present. It is not a position manager, oracle or custom accounting authority.[88][89] |
| **PositionManager alternative** | NFT positions and subscriber semantics can serve certain ordinary user-owned routes. | Not selected for core. Its owner/salt/recipient flow is different from direct router-owned core positions, and the exact periphery license conflict remains unresolved.[239][237][238] |

## 2. Selectively use open-source machinery only with a named payoff

| Ecosystem candidate | Named, useful behavior | Status in v0.1 / alternative | Evidence state |
|---|---|---|---|
| **Chainlink Data Feeds** | A price feed may be considered later for an actual accounting need, after selecting a current compatible release, exact feed/sequencer, identity and freshness policy. | No incumbent occupancy oracle or adapter selected; this is future option only and any fail-open/withdrawal behavior remains a specification gate.[104][105] |
| **Scheduler alternatives** | A scheduler could request a later close/finalization only if a real lifecycle need emerges. | Reactive's pinned source remains `UNLICENSED` with no repository license; no library copy/use without written authorization. Chainlink Automation is a separate, untested alternative. No callback, proof, API/vault or manual fallback was implemented.[37][38][100][195][196][200] |
| **OZR / Uniswap hook libraries** | BaseHook/CurrencySettler source can be inspected for bounded patterns. | Reference only until exact core compatibility, file-level rights and dependency closure are reviewed. No code is imported or tested; the periphery repository-level license conflict remains open. |
| **Data/API and SDK tools** | Standard-position data/build conveniences may be explored only for compatible ordinary user-owned positions or read-only views. | No custom hook-position/vault accounting authority, API credential, call or compatible transaction was tested. Root SDK repo license metadata was null; separate v4 SDK package findings are scoped to that package only.[45][58][218] |
| **Fhenix / private computation** | Could be evaluated only if a specific user threat requires additional privacy beyond commit/reveal. | No v1 requirement; prior-source evidence does not prove this chain's service support, user need, rights or privacy guarantees. Separate future evaluation only. |
| **Brevis proof systems** | Possible historical-data proof only if an otherwise unavailable bounded input becomes necessary. | Not selected for occupancy, which is proposed from on-chain swap events. No target network, gateway, schema or prover has been tested.[258][259][260][261] |
| **Other sponsor systems** | Privacy, AVS, bridging, alternate VM or token-launch tooling may exist in prior/historical catalogs. | No current partner support, user need, rights or integration is established; excluded from the selected single-pool hypothesis unless a separate case is approved.[3][40][96][97][98][99][108][109] |

## 3. Explicitly excluded combinations

These headings name capabilities; they are not stripped from source categories by pattern-matching. Each capability is assessed individually before removing or admitting a tool.

1. **Interactive aggregated API vs hook execution:** Uniswap LP/Trading APIs do not spontaneously update my forecast state or enforce a chosen period allocation. The only authority is validated returned calldata + actual owner/signer + actual v4 receipt/readback. A backend 200/`requestId` cannot be recorded as `ALLOCATION_APPLIED`.
2. **Oracle pricing versus occupancy:** Chainlink can price a pair externally; even if a market outcome is available, that alone cannot restore the five-bin inter-epoch time table. Never replace future time in price with terminal close price.
3. **ZK/FHE versus truth:** proof of computation or concealed x is not proof input forecast was correct or economically safe. FHE expiration and arbitrary model-inference API cannot supply custody rights.
4. **ERC-4626-style vault as platform buzzword:** one ERC20 `asset()` is standard scope. Ensemble's two actual tokens/native currency fee legs and owned range LP are a separate redemption claim. Breaking/synthesizing this label breaks real withdrawals.[320]
5. **Return-delta/custom-accounting as a fee trick:** aspired fee override or hook delta returns are not part of D0. Reintroducing this affects `afterSwap` hook return data and vault inventory/evidence requirements; can't be promised by a UX flag.
6. **No LVR-solved claim:** target strategic allocation can remain exposed to arbitrage/inventory risk and no natural price/behavior can cancel incurred matching microstructure losses. The paper/evidence maps discuss why; static/v4 LVR benchmark optional performance context, not theorem proof[12][22].

## 4. Proposed demonstration scope (not implemented)

**Selected conceptual demo:** one open/standard static-fee v4 pool, minimal `afterSwap` occupancy hook, direct router-owned core positions, two named curators, one user modification, a successfully applied position update, post-apply occupancy observation, distinct score/economics records, actual token inventory, and explicit automation/manual states. This remains a proposed demo: there is no working router/hook, test result, testnet receipt or live economic observation. Do not promise that a manual/reactive fallback exists until implemented and tested.


## 5. Deferred technical responsibilities (not integration claims)

Any future implementation decision must pin a concrete benefit and test boundary. The following questions remain open; they are not selected product features or completed acceptance tests.

| Topic | Future gate | Current status |
|---|---|---|
| Privacy | Name the threat and user benefit before considering extra privacy technology. | No privacy integration selected. |
| PositionManager | If ever used for a standard user-owned position, validate exact owner, tokenId salt, recipient, exit and fee semantics. | Not core; same-pin periphery README/LICENSE conflict remains unresolved.[237][238][239] |
| Token conversion | Require user need, exact route, slippage, signature and cost/benchmark treatment. | No conversion flow selected. |
| External history proof | Define exact external input and what its proof would establish. | No proof/gateway/schema/prover integration. |
| Scheduler/manual close | Select deadline, auth, replay and idempotency semantics; implement and test before promising fallback. | No scheduler or fallback implementation. |
| Allocation-grid changes | Freeze grid versions before outcomes and justify via measurement. | No adaptive or optimized grid adopted. |


The generated Sources block remains untouched; visible [320] still carries the old malformed ERC URL. Parent renderer must regenerate it from the corrected master record before delivery.

[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[12] https://arxiv.org/abs/2208.06046
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[22] https://arxiv.org/abs/2607.06166
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[45] https://developers.uniswap.org/docs/api-reference/create_position
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[103] https://docs.chain.link/cre/supported-networks-ts
[104] https://docs.chain.link/data-feeds/api-reference
    > ": Timestamp of when the round was updated"
[105] https://docs.chain.link/data-feeds/l2-sequencer-feeds
    > "Implement a grace period to prevent mass liquidations or unexpected disruptions."
[163] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/README.md
[218] https://github.com/Uniswap/sdks — Uniswap SDK monorepo
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aec0af98ad061ab8928dc15d/ERCS/erc-4626.md
    > "Tokenized Vaults with a single underlying EIP-20 token."

## Sources

[3] https://atrium.academy/sponsors — UHI Sponsor Information
[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[12] https://arxiv.org/abs/2208.06046
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[22] https://arxiv.org/abs/2607.06166
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[37] https://dev.reactive.network/origins-and-destinations
[38] https://dev.reactive.network/reactive-contracts
[40] https://developers.circle.com/cctp
[45] https://developers.uniswap.org/docs/api-reference/create_position
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[64] https://developers.uniswap.org/docs/protocols/v4/concepts/dynamic-fees
    > "In Uniswap v4, the dynamic fee capability of a pool is determined at pool creation and is immutable."
[66] https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting
    > "After returning execution context back to `PoolManager`, the core contract checks that balances are resolved - nothing is owed to or from the `PoolManager`."
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[88] https://developers.uniswap.org/docs/trading/swapping-api/getting-started
[89] https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide
[96] https://docs.across.to/chains-and-contracts
[97] https://docs.across.to/guides/concepts/across-v4
[98] https://docs.arbitrum.io/notices/stylus-activation-pause-notice
[99] https://docs.arbitrum.io/stylus/quickstart
[100] https://docs.chain.link/chainlink-automation/guides/compatible-contracts
[103] https://docs.chain.link/cre/supported-networks-ts
[104] https://docs.chain.link/data-feeds/api-reference
    > ": Timestamp of when the round was updated"
[105] https://docs.chain.link/data-feeds/l2-sequencer-feeds
    > "Implement a grace period to prevent mass liquidations or unexpected disruptions."
[108] https://docs.eigenlayer.xyz/developers/Concepts/avs-developer-guide
[109] https://docs.flaunch.gg/for-builders/manager-types
[163] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/README.md
[195] https://github.com/Reactive-Network/reactive-lib-omni
[196] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractCallback.sol
[200] https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8
[218] https://github.com/Uniswap/sdks — Uniswap SDK monorepo
[226] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/PoolManager.sol
    > "result = IUnlockCallback(msg.sender).unlockCallback(data);"
[228] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Hooks.sol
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
[229] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/LPFeeLibrary.sol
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
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[231] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
[237] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/LICENSE
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[238] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/README.md
[239] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/PositionManager.sol
    > "function modifyLiquidities(bytes calldata unlockData, uint256 deadline)"
    > ") internal virtual onlyIfApproved(msgSender(), tokenId) {"
[258] https://github.com/brevis-network/brevis-contracts/tree/62c7a0ece6b7d6723c87b4731f01976ca9ed39ec
[259] https://github.com/brevis-network/brevis-sdk
[260] https://github.com/brevis-network/brevis-sdk/blob/ab144820672d16962c0c4a7c6e074fa4e5ae68c2/README.md
[261] https://github.com/brevis-network/brevis-sdk/tree/ab144820672d16962c0c4a7c6e074fa4e5ae68c2
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
