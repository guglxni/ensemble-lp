---
document: ensemble-lp-proposal
version: 0.1.0
date: 2026-11-19
state: proposed; unbuilt; not submitted
---

# EnsembleLP — curated uncertainty into shared v4 liquidity

## The recommendation in one paragraph

Build **a probabilistic curator coordination mechanism for Uniswap v4**, not a branded collection of every sponsor feature. Curators commit distributions over where a pool's price will spend time; valid, previously calibrated distributions jointly choose a bounded shared allocation. An `afterSwap` hook measures the actual tick-time histogram, while a separate vault ledger records actual inventory, fees, gas, slippage, reference returns and withdrawals. The innovation hypothesis is the **pre-outcome distribution → calibration → jointly shaped standard liquidity → independently auditable outcome** loop, not a generic curator leaderboard.[11][12]

This is a **proposal for evaluation and later local implementation**, not a winning claim, working implementation, audited contract or accepted contest entry. The originally supplied initial idea deadline of November 16, 2026 at 11:59pm PST is past as of the November 19 research date. Do not operate the form without confirming a valid Project ID or live organizer path; see [docs/ENTRY-GATE.md](docs/ENTRY-GATE.md).

## One-pool hypothesis (proposal only)

The concept is an open/standard static-fee v4 pool and a time-occupancy forecast loop. Its only worked change is synthetic: Alice moves 5 percentage points from each adjacent bin into center, yielding an equal-weight reference target change from 30% to 35%. This is fixture arithmetic, not applied liquidity, transaction history, return, or measured product behavior. The artifact has no contract/router, event trace, testnet receipt, or confirmed prize registration.


## Why this wedge rather than a repeat of prior hooks

| Inspected direction | What it already does or claims | EnsembleLP's proposed, narrow difference | What remains falsifiable |
|---|---|---|---|
| Darwin | Curator-controlled strategy sleeves and range allocation, bounded to the selected README, vault source and tree | Pre-outcome categorical **occupancy**, not return or approval-ranked sleeve weights, drives one pooled position geometry | Whether future/time-occupancy distributions add economic value beyond a well-governed allocator, versus cost and manipulation[176][177][180] |
| **curator-vault** | The pinned README/source at `860618b7ac3b236c6884ff0e5f91c218c1ec9f5c`; no project-root license was found in bounded source review | Outcome object is pool tick time, not just portfolio value; no conflation of an HWM with truth | Whether actual token exit, fee collection and selector/interface compatibility work on the selected v4 pin[172][173][175] |
| UHI10 Strata | The exact captured `Mattboss10/Strata` head `f8ea84a72bebbff0a92239a86022bb9c89bdc757` README/LICENSE records describe a commit/reveal reputation-weighted signal and dynamic-fee hook[322][323]; the exact revision is explicitly recorded in the repository guide | A **histogram** shaping standard shared positions is the distinct hypothesis, while fees stay static; not a uniqueness finding | Generic “commit/reveal + scoring + weighting” is not novel by itself. Its tests, backtest and performance claims were not rerun or validated; a root MIT text is not blanket dependency/reuse clearance. Original unpinned repository reference [184] is retained. |
| **Substrate mandate hook** | Hosted project description only; a matching source revision was not verified in this bounded review. | This is only a descriptive comparator. Do not claim its unverified implementation or reuse rights; a liquidity gate is not in the selected EnsembleLP core. |
| **STRATUM**, the user's separate existing repo | Curated v4 allocator with volatility/HWM terminology; not to be silently equated with the third-party `Strata` project | EnsembleLP is a new bounded occupancy experiment, not a claim that the existing project already had full verified forecast vectors or shared accounting tests | Existing code fit, license and deployed/tested state must be independently established before any reuse. Do not inherit its conceptual crown as proof |
| Hindsight Hook | Forecasting/feedback themed hook mechanics and working scripts at a historical development stack | Forecaster-grade distributional input, deterministic occupancy, proportions and price/tick translation bind forecast, policy and economics | Hindsight's behavior and interfaces must be verified at the selected exact revision, not inferred from a general theme[188][190] |
| Pm-AMM-Hook | PM logic/mean-reverting-prediction economics rather than curator repeated capital governance | Observer is actual tick-time occupancy of an existing CL pool, not a new prediction-market price curve | Does the objectionable incentive complexity outweigh its educational/hackathon value?[165] |
| Aquarela | v4 hook/LP band/reference liquidity developments, relevant to selector and position mechanics | EnsembleLP adds precommitted full-vector history and resolution beyond a keeper-selected band | Some position mechanics overlap; new math does not itself imply protocol uniqueness or outperformance[284] |

**Novelty conclusion:** the bounded inspection supports a specific hypothesis worth testing, not uniqueness proof, an invention certification or a patentability opinion. Reputation weighting, commit/reveal, standard LP ranges and performance accounting are all known patterns. The only defensible possible contribution is how the **full pre-outcome occupancy distribution couples calibration to shared, measurable position allocation while leaving economic return independently falsifiable**.

If an implementation preserves the curator tracks but allocation is discretionary, resolves y via a trusted poster instead of pool events, or markets LP alpha from scores, the distinguishing idea has failed. That is a stop criterion, not a documentation problem.

## What is deliberately powered by Uniswap

- Protocol truth and position changes use exact `PoolManager` types, callbacks, events, and the direct router owner/salt/bounds model; exact candidate pins are listed in [docs/REPO-INTEGRATIONS.md](docs/REPO-INTEGRATIONS.md).[226][230]
- The hook's permission mask is `AFTER_SWAP_FLAG` only by design, not by deployed address proof. Address mining, constructor/runtime bytecode and integration compatibility are future tests, not checked status.[228][72]
- Positions are direct, router-owned, ordinary static-fee concentrated liquidity. `msg.sender` is the core owner, identified with exact bounds and salt; a separate router unlock/settle/take resolves the currency deltas. PositionManager/NFT ownership is an optional alternative only, and the selected periphery pin has a material README/LICENSE conflict.[226][230][237]
- UI calculation, SDK ranges or raw position readbacks may be explored only after exact package/version, licensing, compatibility and authority gates. They are optional standard-position/view conveniences, not a required API or custom-position authority.[83]
- The official Uniswap Trading API may serve a separately approved token conversion, but no account, key, route, signature or chain transaction was tested. It cannot be used as the custom hook-position authority or the LP-economics oracle.[88][89]
- The LP Provisioning API is an optional, key-gated request builder for supported standard-position flows only. It does not update forecasts or prove owner/vault state; no API call or compatible EnsembleLP transaction exists.[58][45]

The ReHypothecation path guidance, oracles, custom risk/credit hooks, UniswapX, dynamic-fee umbrella, ERC-6909 transfers, subscriptions and custom return deltas are documented as perusal/optional/reject decisions in [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md). The project does not name checkbox coverage as proof of utility.

## Sponsor capability experiment boundaries

### Reactive — optional later automation experiment, not truth source

Reactive is not a required component of the core design. A separately justified future experiment could observe the application's finalized epoch/quote-ready signal and request a bounded later callback; that callback would prove receipt/application state only, not reconstruct past occupancy or LP profit.[37][38][196]

The pinned Omni source is `UNLICENSED` and no repository license file was found; do not copy or reuse it without written legal authorization.[195][200]

Any original-format reimplementation against official protocol documentation still requires concrete utility, legal authorization, exact compatibility and testing.[37][38][196]

No API callback/proof/vault compatibility, event delivery, target-chain behavior or funding was tested. If a future callback path is unavailable, a manual/permissionless fallback must be implemented and tested before it is promised; this proposal is not evidence that such a fallback exists.

### Chainlink — external value data, not tick occupancy truth

A current price feed and sequencer check could be evaluated for later NAV/markout use after selecting a compatible release, pair/feed identity and freshness policy. None is selected or integrated, and no account/feed/target address was tested.[18][105][106]

### Other past/UHI technologies

FHE privacy (Fhenix), verifiable historical/compute expansion (Brevis), bridging (Across/CCTP) and a new Stylus target are not demonstrated users' needs here. They remain optional if a real user/workflow test needs them. A general sponsor page is not proof of UHI11-specific eligibility or a prize track and is never used as a source for that.[3]

## Mathematical and traditional-finance transfer

- **Information theory:** a time-weighted logarithmic score rewards probability assigned to actual occupancy, with k-tail coverage and a uniform reference. This is distinct from terminal-bin scoring. The theory's proper-scoring premise does not automatically make AUM-driven nonlinear allocator influence strategy-proof.[120][119]
- **Online learning:** bounded Hedge-style updates reuse demonstrably specified scalar loss components, learning rate, clipping and an explicit return-to-prior term. The claim is intentionally limited; the missing proofs and fixed-point dust analysis are required work.[112][113]
- **Forecast combination:** start with transparent linear pooling. Discounted/logarithmic Bayesian-like combinations are conceptually relevant but not adopted as a time-series performance claim without a regime-valid, held-out experiment.[114]
- **AMMs/adverse selection:** the relevant LP economics literature motivates cost and inventory accounting; it does not prove “skilled forecasts” immunize deposited capital. Predictive calibration and actual passive/active return attribution remain different ledgers.[11][12]
- **Inventory and robust control:** inventory-aware centering, robust scenario sets, LP competing supply and incentive-effective costs are options for a *future* policy if evidence justifies them. Predicted center alignment is not sufficient because capital position and trade size/cost change with tick interval width.[121][122]
- **Institutional fund accounting:** time-weighted sub-period returns that respect external cash flows, explicitly a *pattern* rather than a certification, help prevent deposit timing from creating phantom active performance. Performance-fee high-water-mark logic is carried by those documents conceptually, but no GIPS or legal compliance is claimed.[316][315]
- **Tail risk:** multiscenario conditional-tail optimization is an offline research comparison route. None of the Gaussian/synthetic/number-of-day estimates is assumed to transfer to crypto market return bounds.

See [MATH.md](MATH.md) and [research/PAPERS.md](research/PAPERS.md) for equations, counters and boundaries rather than a formula collage.

## What I would deliberately decline

1. **LLM-managed positions:** no autonomous text output becomes arbitrary router calldata or replaces deterministic q normalization. Optional services may suggest candidate distributions; they require typed ability checks, signed data provenance and explicit user action outside the core.
2. **Numerical “ZK defi goodness”:** no ZK proof is used just to make an untrusted observation true or a return positive.
3. **A new dynamic fee controller:** Strata directly overlaps on signal/reputation/fee-building blocks; the pinned README supports that comparison and does not prove our distinct occupancy-to-allocation hypothesis or validate either product's economics.[184][322]
4. **Multichain additive complexity:** one deterministic v4 pool on one bounded testnet is closer to a convincing demo than many chains with non-atomic observability.
5. **Private-information as a substitute for authorization:** commit/reveal is a timing mechanism and cannot create a permissionless identity system.
6. **Prizewinner history as a success prediction:** projects are inspected for useful architecture trajectories and failure surfaces, not fantasy-judged using generated numeric scores.[21][23]
7. **False standards language:** dual-token accounting is not represented as automatically ERC-4626 compliant under the single-underlying-token specification; see [docs/DECISIONS.md](docs/DECISIONS.md).[320]

## 7. Future demonstration requirements (not deliverables completed here)

Any later demo would require exact reviewed source/toolchain pins, implemented contracts and UI, real receipts/readbacks, post-apply event occupancy, separate forecast/economic ledgers, and captured failure/exit behavior. No witness command or submission artifact exists. A demo could establish mechanism fidelity in its stated scope, not financial performance or judge approval.

## 8. Project status and next decision gate

At this handoff, this is a **research specification only**, not a ready-to-code approval, build plan, demo or submission. Parent-controlled source rerender/link and integrated design reviews remain pending, as do the separate foundation math/schema/security reviews. No product code, compiler/build compatibility, API call, deployment, user transaction or sponsor use was tested here.

The generated Sources block remains unedited. Its current [320] URL still shows the previous malformed commit even though master ID 320 has been corrected; parent citation renderer must regenerate it before delivery.

[3] https://atrium.academy/sponsors — UHI Sponsor Information
[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[9] https://sgurgul.dev/projects/substrate-mandate-hook
    > "Uniswap v4 hook that checks every LP rebalance against a mandate set by the token project"
[11] https://arxiv.org/abs/2609.37963
    > "A positive markout means the pool received more value than it delivered when both legs are valued at subsequent reference prices, and is favorable to the LP; a negative markout is a short-horizon adverse-selection loss."
[12] https://arxiv.org/abs/2208.06046
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[18] https://docs.chain.link/data-feeds
[21] https://dev.reactive.network
[23] https://github.com/guglxni/STRATUM
[24] https://github.com/OoJae/hindsight-hook
[37] https://dev.reactive.network/origins-and-destinations
[38] https://dev.reactive.network/reactive-contracts
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[73] https://developers.uniswap.org/docs/protocols/v4/guides/managing-liquidity/batch-liquidity
    > "the maximum is limited by block gas limit."
[83] https://developers.uniswap.org/docs/sdks/v4/overview
[88] https://developers.uniswap.org/docs/trading/swapping-api/getting-started
[89] https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide
[105] https://docs.chain.link/data-feeds/l2-sequencer-feeds
    > "Implement a grace period to prevent mass liquidations or unexpected disruptions."
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
[112] https://doi.org/10.1006/jcss.1997.1504
    > "Receive loss vector l t # [0, 1] N from environment."
[113] https://doi.org/10.1016/0169-2070(89)90012-5
    > "simple combination methods often work reasonably well relative to more complex combinations."
[114] https://doi.org/10.1016/j.ijforecast.2024.11.006
    > "simple combination methods often work reasonably well relative to more complex combinations."
[119] https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2
    > "A scoring rule with this property is said to be strictly proper."
[120] https://doi.org/10.1198/016214506000001437
    > "Strictly proper if the maximum is unique."
[121] https://doi.org/10.1287/moor.15.4.676
    > "It is shown that the optimal buying and selling policies are the local times of the two-dimensional process of bank and stock holdings at the boundaries of a wedge-shaped region"
[122] https://doi.org/10.21314/jor.2000.038
    > "the problem to be solved can even reduce to linear programming."
[164] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/hook_directory.md
    > "Strata's fee comes from a staked prediction market, not a data feed. Contributors put ETH behind hidden volatility forecasts, reveal them, and are scored against what actually happened"
[165] https://github.com/Gnome101/Pm-AMM-Hook/tree/9030ec5ac721b63ca527a7c299b4ae9f5c44d27b
    > "This hook modifies Uniswap v4’s pool mechanics to incorporate a static PM AMM, leveraging Solstat for statistical computations."
[174] https://github.com/KaushalGoud/curator-vault/tree/68e9f787759afc8ca38762c9886f1d7aa9fe810f
    > "The Brevis circuit proves rebalance activity from the hook, not that the curator beat the HODL benchmark; outperformance is measured by the vault benchmark and fee authorization path."
[180] https://github.com/Manuel-dev01/darwin/tree/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e
    > "/// @notice A curator strategy proposes ranges; the hook enforces every guardrail and places the liquidity."
[184] https://github.com/Mattboss10/Strata
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle"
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
[239] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/PositionManager.sol
    > "function modifyLiquidities(bytes calldata unlockData, uint256 deadline)"
    > ") internal virtual onlyIfApproved(msgSender(), tokenId) {"
[284] https://github.com/jtardioli/aquarela/tree/1bd581740be7919b89764b959350e2dddcfbce81
    > "LDFs — Shape liquidity distribution within a curve hook"
[315] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf
    > "High-Water Mark (HWM) the highest NAV per share or unit."
[316] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aec0af98ad061ab8928dc15d/ERCS/erc-4626.md
    > "Tokenized Vaults with a single underlying EIP-20 token."

## Sources

[3] https://atrium.academy/sponsors — UHI Sponsor Information
[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[9] https://sgurgul.dev/projects/substrate-mandate-hook
    > "Uniswap v4 hook that checks every LP rebalance against a mandate set by the token project"
[11] https://arxiv.org/abs/2609.37963
    > "A positive markout means the pool received more value than it delivered when both legs are valued at subsequent reference prices, and is favorable to the LP; a negative markout is a short-horizon adverse-selection loss."
[12] https://arxiv.org/abs/2208.06046
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[18] https://docs.chain.link/data-feeds
[21] https://dev.reactive.network
[23] https://github.com/guglxni/STRATUM
[24] https://github.com/OoJae/hindsight-hook
[37] https://dev.reactive.network/origins-and-destinations
[38] https://dev.reactive.network/reactive-contracts
[45] https://developers.uniswap.org/docs/api-reference/create_position
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[72] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment
    > "when deploying hooks to an actual network, address mining is required"
[73] https://developers.uniswap.org/docs/protocols/v4/guides/managing-liquidity/batch-liquidity
    > "the maximum is limited by block gas limit."
[83] https://developers.uniswap.org/docs/sdks/v4/overview
[88] https://developers.uniswap.org/docs/trading/swapping-api/getting-started
[89] https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide
[105] https://docs.chain.link/data-feeds/l2-sequencer-feeds
    > "Implement a grace period to prevent mass liquidations or unexpected disruptions."
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
[112] https://doi.org/10.1006/jcss.1997.1504
    > "Receive loss vector l t # [0, 1] N from environment."
[113] https://doi.org/10.1016/0169-2070(89)90012-5
    > "simple combination methods often work reasonably well relative to more complex combinations."
[114] https://doi.org/10.1016/j.ijforecast.2024.11.006
    > "simple combination methods often work reasonably well relative to more complex combinations."
[119] https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2
    > "A scoring rule with this property is said to be strictly proper."
[120] https://doi.org/10.1198/016214506000001437
    > "Strictly proper if the maximum is unique."
[121] https://doi.org/10.1287/moor.15.4.676
    > "It is shown that the optimal buying and selling policies are the local times of the two-dimensional process of bank and stock holdings at the boundaries of a wedge-shaped region"
[122] https://doi.org/10.21314/jor.2000.038
    > "the problem to be solved can even reduce to linear programming."
[164] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/hook_directory.md
    > "Strata's fee comes from a staked prediction market, not a data feed. Contributors put ETH behind hidden volatility forecasts, reveal them, and are scored against what actually happened"
[165] https://github.com/Gnome101/Pm-AMM-Hook/tree/9030ec5ac721b63ca527a7c299b4ae9f5c44d27b
    > "This hook modifies Uniswap v4’s pool mechanics to incorporate a static PM AMM, leveraging Solstat for statistical computations."
[172] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/README.md
[173] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/src/CuratorVault.sol
[174] https://github.com/KaushalGoud/curator-vault/tree/68e9f787759afc8ca38762c9886f1d7aa9fe810f
    > "The Brevis circuit proves rebalance activity from the hook, not that the curator beat the HODL benchmark; outperformance is measured by the vault benchmark and fee authorization path."
[175] https://github.com/KaushalGoud/curator-vault/tree/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c
[176] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/README.md
[177] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/src/modules/VaultModule.sol
[180] https://github.com/Manuel-dev01/darwin/tree/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e
    > "/// @notice A curator strategy proposes ranges; the hook enforces every guardrail and places the liquidity."
[184] https://github.com/Mattboss10/Strata
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle"
[188] https://github.com/OoJae/hindsight-hook/blob/63efd09c79f903c50ceefcb935501915d9b8261b/src/HindsightHook.sol
[190] https://github.com/OoJae/hindsight-hook/tree/63efd09c79f903c50ceefcb935501915d9b8261b
[195] https://github.com/Reactive-Network/reactive-lib-omni
[196] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractCallback.sol
[200] https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8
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
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[237] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/LICENSE
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[239] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/PositionManager.sol
    > "function modifyLiquidities(bytes calldata unlockData, uint256 deadline)"
    > ") internal virtual onlyIfApproved(msgSender(), tokenId) {"
[284] https://github.com/jtardioli/aquarela/tree/1bd581740be7919b89764b959350e2dddcfbce81
    > "LDFs — Shape liquidity distribution within a curve hook"
[315] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf
    > "High-Water Mark (HWM) the highest NAV per share or unit."
[316] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
[322] https://github.com/Mattboss10/Strata/blob/f8ea84a72bebbff0a92239a86022bb9c89bdc757/README.md — Mattboss10/Strata README at pinned revision f8ea84a72bebbff0a92239a86022bb9c89bdc757
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle — an attempt at mitigating loss-versus-rebalancing (LVR) without hardcoding a single static fee."
    > "- **`SignalOracle.sol`** — a round-based commit-reveal oracle. Participants stake ETH and commit to a hidden value, reveal it, and the contract aggregates revealed values into a reputation-weighted signal. A settler later posts the realized outcome; accurate reporters are rewarded from a slashed-stake pool, inaccurate and non-revealing reporters are slashed."
    > "- **`LvrFeeHook.sol`** — a `beforeSwap`-only Uniswap v4 hook that reads the oracle's current signal and computes `fee = clamp(BASE_FEE + signal, MIN_FEE, MAX_FEE)`, applied via `OVERRIDE_FEE_FLAG`. If the signal is older than `MAX_SIGNAL_AGE`, the hook falls back to `BASE_FEE` rather than acting on stale data."
[323] https://github.com/Mattboss10/Strata/blob/f8ea84a72bebbff0a92239a86022bb9c89bdc757/LICENSE — Mattboss10/Strata LICENSE at pinned revision f8ea84a72bebbff0a92239a86022bb9c89bdc757
    > "Permission is hereby granted, free of charge, to any person obtaining a copy"
