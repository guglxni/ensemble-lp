# UHI sponsor ecosystem and overlap audit — EnsembleLP

**Snapshot:** 19 Nov 2026 (IST).[unverified]
Public-source research only; not an implementation, security audit, performance validation, award prediction, legal clearance, or prior-art clearance.[unverified]

## Executive read

The defensible EnsembleLP distinction is narrow: curators submit probability distributions **before** outcomes; forecasts aggregate into **one shared tick allocation**; pool tick/time occupancy resolves them; forecast scoring remains separate from realized LP accounting.[17][18]
“Managed liquidity,” curator reputation, a vault, generic scores, HODL/HWM fees and automation are not novel claims.[2][3]
Darwin and CuratorVault are current UHI11 near-neighbors.[17][18]

Use Uniswap v4 as execution substrate; one chain (Unichain only after pool/feed/callback checks).[24][26]
Reactive only if its current RSC callback works end-to-end.[27][28]
Chainlink Data Feeds are for explicit NAV/mark valuation, not tick occupancy.[29][30]
**Do not use Chainlink Functions**: current docs say sunset was 1 Sep 2026 (testnet 2 Jun 2026), already past at this snapshot; CRE is the current workflow alternative if needed.[32][33]
Cut integrations that do not change the decision or evidence.[2][3]

Atrium’s public Request for Hooks defines UHI11 as Active Management & Curation: vault/token-gated modules, curated LP networks, off-chain/oracle-triggered rebalancing and curator performance/backtesting/strategy migration.[1]
Public sources here did not establish UHI11-specific prize tracks, amounts, judging weights or required integration.[3]
Do not infer those from logos or historical awards.[2][3]

## Prior projects: organizer evidence vs builder claims

| Project | Evidence and status | Portfolio lesson |
|---|---|---|
| **Liquidity Oracle (UHI4)** | Atrium describes a Unichain data layer tracking liquidity and feeding hooks as an oracle, and lists EigenLayer prize recognition. Repo describes spread/depth/concentration, transitions/volatility and an AVS/operator/simulator/dashboard; repo metrics remain builder descriptions.[2][8][9] | Borrow explicit metrics/replay visualization only if needed; an AVS is unnecessary for a bounded on-chain score. Repo MIT verified.[20] |
| **YOLO Protocol (UHI5)** | Atrium describes a v4 hook combining CDP stablecoins, synthetic assets and yield looping and lists Across, Circle, Ink, Uniswap prizes.[2][10] | Historical sponsor-linked work is not a reason to add a bridge, synthetic asset or leveraged treasury to this design. No reusable repo/license verified.[10] |
| **AlphaEngineHook (UHI6)** | Atrium lists EigenLayer and Fhenix prizes and describes encrypted strategy competition.[2][6] Repo README claims FHE/AVS privacy, while its roadmap notes unfinished operator/integration/UI components.[7] | “Competing strategies” and privacy already appear in UHI. Avoid broad marketplace novelty. No root license grant; do not reuse code.[7] |
| **Lambda (UHI9)** | Atrium result posts list Lambda among Uniswap-theme and Reactive winners. Its repo claims testnet cross-chain hedge, Reactive automation, tests and runbooks; live/performance details are builder claims unless independently reproduced.[11][12][13] | Copy engineering practice: reproducible runbooks, fork tests, per-chain callback traces, explicit limitations. MIT verified; check nested deps.[22] |
| **Hindsight (UHI10)** | README describes post-swap bond settlement, 55,822-swap replay, and public nulls/retractions.[14] Atrium lists it as a Demo Day presenter; no Hindsight prize result verified.[15] | Publish nulls and failures. Ex-post markout settlement is not ex-ante curator forecasting; fixed-tape replay is not causal counterfactual. MIT verified.[14][21] |
| **QUEUE (UHI10)** | Atrium directory describes ranked LP fills instead of pro-rata, with first-position adverse exposure; no prize status verified.[16] | Queue/seniority is its own mechanism family; don’t add decoratively.[16] |
| **UHI8 prize examples** | Atrium's official result posts list Uniswap Specialized Markets and Reactive recipients.[12][13] | Historical awards only, not current UHI11 eligibility.[12][13] |

Organizer-listed prize ≠ builder claim ≠ presenter.[2][3]
Sponsor history, RFH suggestion, exported Prize field and live entry are separate states.[2][3][4]

## Live/current UHI11 overlap

| Project | Public builder description | Overlap and response |
|---|---|---|
| **Darwin** — main updated 17 Nov; says under active UHI11 development.[17] | Curator hook sleeves, epoch marks against Chainlink/HODL, allocator shifts capital toward proven curators, Reactive epoch automation, claims-only reallocation.[17] | **Very high overlap**: curator skill → pooled capital allocation with Chainlink/Reactive. Differentiate on mandatory pre-outcome distributions, time-weighted occupancy, proper-score influence, and one shared target tick surface rather than return-ranked sleeves. “No-regret” is README language, not a guarantee established here.[17] |
| **CuratorVault** — main updated 19 Nov; says built for UHI11.[18] | Share vault with one verified concentrated-position curator, on-chain guards, HODL+HWM and a Brevis rebalance-activity proof. README discloses local mock and pending live Brevis approval after legacy gateway HTTP 502.[18] | **High overlap** in vault/manager/guardrails/benchmarks/Brevis. Do not claim novelty in these. Its described proof is activity, not outperformance. No root license found; do not copy.[18] |

Atrium’s public export covers UHI1–UHI10 (759 projects; manually updated; last repo commit 2 Nov 2026), not a live UHI11 roster.[4][5]
Nearby UHI9–10 entries include CHEFT (weighted basket) and Strata (reputation-weighted commit/reveal signal), so “weights,” “reputation,” “signal,” “commit-reveal,” or “LP scoring” alone are weak novelty claims.[4][5]

Bounded search found no third live UHI11 repo explicitly describing probability vectors/log scoring/shared tick-occupancy allocation.[4][5]
This is a limited search result, not evidence of absence or clearance.[4][5][17]

## Sponsor technology matrix

| Capability / current state | Actual role | No-force cut / defer | Primary sources |
|---|---|---|---|
| **Uniswap v4 hook + PoolManager** | Gate liquidity actions; accrue time in previous tick bin on swap; execute bounded ranges. Flash accounting helps batching, not asset reconciliation.[24][25] | Standard CL + minimal permissions; no custom curve/dynamic fee absent need.[24][25] | Uniswap v4 hooks/architecture.[24][25] |
| **Unichain** (official docs list Mainnet and Sepolia) | Single-chain pool/hook/demo.[26] | Mainnet docs do not prove testnet feed/pool/callback support or prize eligibility.[26] | [26] |
| **Reactive current RSC** | Subscribe to events, process in `react()`, request destination callback for epoch close; authenticate origin/sender/nonce and replay.[27] | Use only after live current callback works; else state manual/permissionless fallback. Don’t assume older RVM paths.[28] | Current RSC model; origin/destination docs.[27][28] |
| **Chainlink Data Feeds** (Unichain Mainnet ETH/USD and USDC/USD pages found) | Value inventory/fees in disclosed numeraire; optional stored delayed marks. Tick occupancy remains pool-local.[29] | Verify exact testnet address, round/decimals/freshness and sequencer. Mainnet page isn’t testnet proof.[30] | Data Feeds docs/address catalogue.[29][30] |
| **Chainlink Automation** | Optional bounded expiry/finalization, instead of Reactive/permissionless calls.[31] | One scheduler only; verify network/cost, keep permissionless recovery.[31] | [31] |
| **Chainlink Functions** (**sunset passed**) | None for new design.[32] | Docs say 1 Sep 2026 sunset (testnet 2 Jun). Use CRE only if external workflow necessary.[32][33] | [32][33] |
| **Chainlink CRE** (Go/TS; network support version/tenant-specific) | Optional evidence ingestion/scheduling, not needed for deterministic on-chain score.[33] | Keep off correctness-critical path pending supported-chain/tenant check.[33][34] | [33][34] |
| **Brevis zkCoprocessor** | Optional bounded historical proof; requires data-access, compute/circuit, app contract.[35] | Cut MVP if inputs/results are on-chain; rebalance proof isn’t proof of skill/returns. Validate network/gateway/cost.[35] | [35] |
| **EigenLayer / AVS** | No role for fixed-size deterministic on-chain score; only consider a specific off-chain validation service with dispute model.[36] | Cut v1; operator/stake/liveness/slashing don’t make forecasts true.[36] | [36] |
| **Fhenix CoFHE** (docs show SDK 0.8.0 / contracts 1.0.0; 0.6→0.7 breaking) | Could hide unrevealed forecasts if copying is a demonstrated threat; commit/reveal is simpler.[37] | Defer unless privacy is core; preserve scoring/exit; avoid old 0.6 guides.[37] | [37] |
| **Across** (V4 concepts, chain list separate) | No role in one-chain forecast/allocation.[38][39] | Cut bridges/multichain treasury from MVP.[38][39] | [38][39] |
| **Circle / CCTP** (new integrations to V2, V1 legacy exceptions) | No role in local pair vault; possible later treasury transfer.[40][41] | Cut token/bridge/paymaster features; RFH idea isn’t requirement.[40][41] | [40][41] |
| **Ink** (OP Stack L2) | No essential role in Unichain pool.[42] | Cut second chain; multiplies state/interface checks.[42] | [42] |
| **Arbitrum Stylus** (Rust→WASM; new activations paused on Arbitrum One/Nova) | Later compute optimization only if profiling proves need.[43][44] | Cut v1; pause notice affects new/expired activation there.[43][44] | [43][44] |
| **Flaunch** (Token Managers) | No role for established-pool forecast curation.[45] | Cut launch/NFT manager paths.[45] | [45] |

## Reuse candidates and licenses

A license grant permits reuse subject to its terms.[unverified]
It does not establish security or portability; check submodules/assets independently.[unverified]

| Repo | License status | Practical leverage / boundary |
|---|---|---|
| [Darwin](https://github.com/Manuel-dev01/darwin) | MIT metadata + LICENSE verified.[17][19] | Current module/test structure and generic v4 valuation patterns. Closest overlap: do not copy its sleeve allocator as differentiation; inspect submodules.[17][19] |
| [Hindsight](https://github.com/OoJae/hindsight-hook) | MIT verified.[14][21] | Replay/null harness and candid evidence patterns; not its different fee mechanism.[14][21] |
| [Lambda](https://github.com/Hijanhv/lambda-protocol) | MIT verified.[11][22] | Runbooks/fork tests/callback traces; rebuild against current Reactive.[11][22] |
| [Liquidity Oracle](https://github.com/Suryansh-23/liquidity-oracle) | MIT verified.[9][20] | Metrics/simulator/dashboard patterns; don’t inherit AVS by default.[9][20] |
| [Uniswap v4 template](https://github.com/uniswapfoundation/v4-template) | MIT verified.[46] | Scaffold only; dependencies retain their own terms.[46] |
| [UHI export](https://github.com/AtriumAcademy/UHI-Hook-Data) | No repo license grant found.[4][5] | Discovery only; do not redistribute/modify/embed as product data without permission.[4][5] |
| [CuratorVault](https://github.com/KaushalGoud/curator-vault) | No root license found.[18] | Overlap evidence only; do not copy.[18] |
| [AlphaEngineHook](https://github.com/Nilay27/AlphaEngineHook) | No root license grant.[7] | Design context only; nested licenses don’t cover whole repo.[7] |
| Reactive demos / v4-core | No GitHub license metadata found in this check.[23][47] | Reference only pending file-level terms.[23][47] |

## Practical takeaways

1. Keep one mandatory object: pre-outcome occupancy forecasts determining one shared tick allocation; show `forecast → aggregate → ranges → occupancy → score/influence`.[unverified]
This is mechanism evidence, not return evidence.[unverified]
2. Keep separate forecast-score and cash-flow-matched NAV/hurdle ledgers; make settlement idempotent and user exit independent of stale oracle/curator settlement.[unverified]
3. Choose one scheduler. Reactive only after current callback works; otherwise disclose manual/permissionless execution.[27][28]
4. Feeds value inventory; they do not produce intra-epoch occupancy.[29][30]
5. Falsify against static/passive, equal-weight and forecast-weighted baselines, equal evidence windows, chronological holdout and permutation nulls; publish failures.[14][15]
6. Proper scoring truthfulness under a linear reward does not prove strategy-proofness when multi-period influence changes capital/fees.[unverified]
Don’t claim no-regret, optimality, alpha, yield improvement or autonomy without evidence.[unverified]

## Explicit unknowns

- No public UHI11 prize sheet, judge weights, required integration, prize amount or award result verified.[1][3]
- Export stops at UHI10; not a full current UHI11 roster.[4][5]
- Darwin/CuratorVault are builder claims; no independent audit/adoption/performance validation here.[unverified]
  CuratorVault reports live Brevis approval pending.[17][18][48]
- Hindsight presenter status verified, not a prize; replay metrics are builder-reported.[14][15]
- Unichain Sepolia feed, Reactive test callback, Brevis chain/gateway, CRE tenant support require implementation-time checks.[27][28][35]
- AlphaEngineHook, CuratorVault and UHI export have no verified repo-wide license grant; do not reuse those repos.[7][18][5]
  Reactive demo code and v4-core files need independent license checks.[23][47]
  Transitive dependencies also need review.[7][18]
- No EnsembleLP deployment, tests, performance evaluation, security review, customer research or submission occurred.[unverified]

## Retrieval notes

Public extraction backend was unavailable.[unverified]
First-party sources were checked via web search, direct `gh` contents/metadata, supplied RFH snapshot and browser navigation.[unverified]
Search was bounded and stopped after results plateaued; no prior-art clearance was attempted.[unverified]
Exact UHI/project URLs are recorded in the manifest.[1][2][4]
Current UHI repo URLs are included there too.[17][18]
Protocol and sponsor URLs are listed separately.[24][27][29]
Additional protocol sources are linked as well.[32][35][36]
Remaining sponsor docs are in that manifest.[38][40][42]
Arbitrum and Flaunch sources are included.[43][45]

## Sources

[1] https://atriumacademy.notion.site/atrium-academy-request-for-hooks — Request for Hooks
[2] https://blog.atrium.academy/uniswap-hook-incubator-2025-wrapped — Uniswap Hook Incubator: 2025 Wrapped
[3] https://atrium.academy/sponsors — UHI Sponsor Information
[4] https://raw.githubusercontent.com/AtriumAcademy/UHI-Hook-Data/main/hook_directory.csv
[5] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/README.md
[6] https://atriumacademy.notion.site/AlphaEngineHook-2735f0444abe81a78abde6a3f40efd99
[7] https://github.com/Nilay27/AlphaEngineHook
[8] https://atriumacademy.notion.site/Liquidity-Oracle-1c65f0444abe81e9a257c19f2c076515
[9] https://github.com/Suryansh-23/liquidity-oracle
[10] https://atriumacademy.notion.site/YOLO-Protocol-21f5f0444abe817eb7aac9e169b227ff
[11] https://github.com/Hijanhv/lambda-protocol
[12] https://x.com/AtriumAcademy/status/2068004764143751450
[13] https://x.com/AtriumAcademy/status/2068004606781862237
[14] https://github.com/OoJae/hindsight-hook
[15] https://x.com/AtriumAcademy/status/2098139300336640148
[16] https://atriumacademy.notion.site/QUEUE-Uniswap-LPs-fill-queue-3d15f0444abe8188bc5beb03c7d7449a
[17] https://github.com/Manuel-dev01/darwin
[18] https://github.com/KaushalGoud/curator-vault
[19] https://github.com/Manuel-dev01/darwin/blob/main/LICENSE
[20] https://github.com/Suryansh-23/liquidity-oracle/blob/main/LICENSE
[21] https://github.com/OoJae/hindsight-hook/blob/main/LICENSE
[22] https://github.com/Hijanhv/lambda-protocol/blob/main/LICENSE
[23] https://github.com/Reactive-Network/reactive-smart-contract-demos
[24] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[25] https://developers.uniswap.org/docs/protocols/v4/concepts/architecture
    > "Uniswap v4 inherits all of the capital efficiency gains of Uniswap v3, but provides flexibility via *hooks* and gas optimizations across the entire lifecycle."
[26] https://developers.uniswap.org/docs/unichain
[27] https://dev.reactive.network/reactive-contracts
[28] https://dev.reactive.network/origins-and-destinations
[29] https://docs.chain.link/data-feeds
[30] https://docs.chain.link/data-feeds/price-feeds/addresses
[31] https://docs.chain.link/chainlink-automation/guides/compatible-contracts
[32] https://docs.chain.link/chainlink-functions
[33] https://docs.chain.link/cre/overview
[34] https://docs.chain.link/cre/supported-networks-ts
[35] https://coprocessor-docs.brevis.network
[36] https://docs.eigenlayer.xyz/developers/Concepts/avs-developer-guide
[37] https://cofhe-docs.fhenix.zone/cofhe/get-started/introduction/compatibility
[38] https://docs.across.to/guides/concepts/across-v4
[39] https://docs.across.to/chains-and-contracts
[40] https://developers.circle.com/stablecoins/cctp-getting-started
[41] https://developers.circle.com/cctp
[42] https://docs.inkonchain.com/faq
[43] https://docs.arbitrum.io/stylus/quickstart
[44] https://docs.arbitrum.io/notices/stylus-activation-pause-notice
[45] https://docs.flaunch.gg/for-builders/manager-types
[46] https://github.com/uniswapfoundation/v4-template
[47] https://github.com/Uniswap/v4-core
[48] https://github.com/Manuel-dev01/darwin/blob/main/README.md
