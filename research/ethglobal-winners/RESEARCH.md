# ETHGlobal Uniswap prize winners: technical lessons for EnsembleLP

**Research packet · accessed 19 November 2026 · English**[37][47]
**Scope:** a representative, cross-year sample of showcase submissions whose official ETHGlobal project page explicitly displays a Uniswap/Uniswap Foundation prize in its “Winner of” section.[1][21]
It is not an exhaustive winner list, a ranking of technical quality, or evidence of judge motivations.[1][21]
The ETHGlobal showcase is the controlling source for the award label below; the pinned repository is used to inspect what code is actually present, not to upgrade a project-page description into a verified implementation or performance result.[1][21][2]

## Executive takeaways

- The strongest transfer is **evidence architecture**, not a copied hook: commit the forecasting input before outcomes, record the exact pool state and epoch, make score updates reproducible, and keep skill, executable allocation, and realized LP accounting as separate objects.[22][24]
The closer winner patterns are Oniblock’s off-chain forecast → signed on-chain bounded action → later calibration, and TARE’s replayable measurement with explicit “not measurable” states.[21][24]
Neither is an occupancy-probability ensemble.[22][24][21]
- A common hook pattern is to make one narrow capability legible at the Uniswap lifecycle boundary: `beforeSwap` fee choice, `afterSwap` reaction, enforced LP entry/exit, or a position manager.[1][15][17]
Distinctive use cases recur, but the official pages do not say why judges selected them.[1][21]
The listed prize category and place are recorded, not reverse-engineered into judge criteria.[1][21]
- EnsembleLP’s central differentiator remains its **pre-outcome probability distribution over future tick occupancy**, deterministic aggregation onto one shared tick surface, and independent PnL ledger.[22][25]
This is materially different from reacting to realized prices, selecting an oracle price, returning one manager’s position, or optimizing a cross-chain yield score.[21][25][29]
It is not a claim that calibrated occupancy predicts LP profitability.[22][25][21]
- Do not copy the brittle edges: swap-path work that grows with user-supplied queues, unverifiable oracle freshness, hidden off-chain authority, rebalances without cost comparison, signed-call “whitelists” that allow all in code, or a reported result unsupported by the pinned repository.[2][16][28]
Several projects’ public code has no project-wide reuse license; a public GitHub repository is not permission to copy it.[6][20][28]
- UHI is a different curation programme, not another ETHGlobal event.[52][54]
Atrium’s 2025 retrospective reports different project-theme counts and names UHI hookathon prize examples; its 2026 UHI11 preview itself lists “reputation-weighted curation” as a possible direction.[52]
So “reputation weights capital” alone is not a novelty claim.[52]
EnsembleLP should keep the submitted forecast distribution and its proper-score update central, not borrow a generic reputation/vault design and relabel it.[52]

## Evidence and classification rules

1.
**Verified ETHGlobal Uniswap prize winner** means the official project showcase page itself displays a named Uniswap/Uniswap Foundation award under “Winner of.”[1][21] The table preserves its exact displayed category and any displayed place.[1]
A category award with no visible place is written as such; no place is inferred from position or a search snippet.[1][21][35]
2.
**Project source inspected** means GitHub’s API returned the pinned default-branch commit, tree and selected source files.[2][22]
The commit SHA and license evidence appear in `SOURCES.json`; that establishes what was inspected, not that the submission used precisely that later/default-branch state.[2][6]
The project page’s “How it’s Made” remains a project-authored description.[1][21]
No submitted demo, chain transaction, benchmark, security review, judge decision process, or deployed state was independently verified here.[2][22][6]
3.
**Reuse status** is a narrow code-license screen, not legal advice or a security endorsement.[16][18][28]
“Candidate—review attribution/dependencies” means a project-level license exists at that pin and permits considering reuse, subject to its conditions and each file/dependency’s terms.[4][12][22]
“No project-wide license found” is treated as no permission to reuse the project as a whole.[6][20][28]
Vendored dependency licenses do not license the submitter’s surrounding code.[20][28]
“Source-level SPDX only” is not upgraded to a repository-wide license grant.[16][18][28]
4.
Uniswap words in a README or a showcase description are insufficient for prize inclusion.[31][55]
Examples rejected below include projects from a different event or pages where only ETHGlobal finalist status was visible.[5][31]
Lack of a hit in this bounded search is not proof nobody ever won such a prize.[31][55][5]

## Representative verified winners

ETHGlobal prize categories vary by event: Buenos Aires lists separate stable-asset/volatile-pair hook tracks, Cannes an API-integration track and ETHOnline a broad stack-contribution track.[48][49][51]
The exact showcase URL and source repository are repeated here so each row can be checked without relying on search snippets.[48][49][51]
Lisbon 2023, London 2024 and Singapore 2024 are dated on their official event pages.[37][38][39]
San Francisco 2024, Bangkok 2024 and Taipei 2025 are dated on theirs.[40][41][42]
Buenos Aires 2025 and HackMoney 2026 are dated on theirs.[43][44]
Cannes 2026, Tokyo 2026 and ETHOnline 2026 are dated on theirs.[45][46][47]
The repository references identify inspected default-branch commits, not necessarily the event-submission commits.[37][38][39]

| ETHGlobal event / year | Project; exact official showcase/results URL | Exact displayed Uniswap category / place | Actual Uniswap technology evidenced | Differentiated mechanism / UX | Source repository; pinned commit; license at pin | EnsembleLP transfer / do not transfer |
|---|---|---|---|---|---|---|
| Lisbon · 2023 | proto — https://ethglobal.com/showcase/proto-e9ct5 | “🌍 Uniswap Foundation — Best Ecosystem Hack”; no place shown | ETHGlobal description says Uniswap v3 range orders, Aave idle yield, on-chain strategy registration and off-chain node runners. Not v4. | Separates strategist, depositor and node-runner roles; describes staking and private strategy execution. | https://github.com/MkuuWaUjinga/proto/tree/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1 · **No root/project LICENSE found; no blanket reuse.** | Transfer role separation as a design checklist only. Do not port the old v3/Aave architecture or trust the described stake-based accountability: in the pinned `Strategy.sol`, runner registration simply sets a flag and the signature check is commented as TODO. The source is also unlicensed at repo level. [9][56][10] |
| London · 2024 | Dynamic AMM Fees — https://ethglobal.com/showcase/dynamic-amm-fees-x3x1v | “Uniswap Foundation - Best Use of Hook Features” — **1st place** | Uniswap v4 dynamic-fee hook; `beforeSwap` reads Chainlink volatility and price, then calls `updateDynamicSwapFee`. | Fee changes with trade amount and an oracle volatility input; project also submitted PancakeSwap implementation. | https://github.com/jpw993/ethlondon_dynamicfeehook/tree/e4d75517e2cc3e0e4f474a14d4132d31e8c745c7 · MIT in `Uniswap/LICENSE` and `Pancakeswap/LICENSE` at pin; repository API license metadata is null. | Reuse only the clear separation of oracle read → fee law → hook callback, if later needed. Do not add dynamic fees to EnsembleLP v1: fees are a separate policy from forecast quality and capital placement. The inspected provider reads `latestRoundData` but ignores timestamps and the displayed fee law has no obvious cap; do not port without fresh-feed, bounds and fixed-point review. [1][57][59] |
| Singapore · 2024 | Unify Finance — https://ethglobal.com/showcase/unify-finance-9dipd | “Uniswap Foundation - Integrations & Periphery” — **1st place** | v4 `ISubscriber` / `PositionManager` notifications; the showcase also describes exploratory hooks for dynamic tick adjustment and stable pools. | Tracks LP position time/value for a reputation signal and presents multiple wallet positions in one interface. | https://github.com/RegisGraptin/ETHGlobalSingapore/tree/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0 · `contract/LICENSE` is MIT; no repo-level license metadata. | Subscriber callbacks are a useful place to observe position changes and transfers. The pin’s `notifyTransfer` deletes the former holder’s tracked position and starts a new record for the recipient, which is a reminder that transfer, withdrawal and age accounting must be specified. Do not equate time-in-position reputation with predictive skill or assume the showcase’s intended dynamic rebalance is complete in the repo. [25][60][61] |
| San Francisco · 2024 | UniV4Backtester — https://ethglobal.com/showcase/univ4backtester-ht1e6 | “Uniswap Foundation - Integrations, Research, and Experiments” — **1st place** | Project page describes replaying Uniswap v3 Swap/Mint/Burn events into a hypothetical v4 pool, optionally with a hook. | Attempts granular, event-based historical replay rather than an hourly/daily bar-only view. | https://github.com/Aperture-Finance/UniV4Backtester_ETHSF2024/tree/f1bebaa0ebf3d7ff60891d1633c1a00f790291cb · **No project LICENSE found; no reuse.** | Transfer the event-first data model and reproducible replay ambition. Crucial caveat: at this pin, `src/SUniV4Backtester.sol` is only event structs and the repo tree contains a collector but no evident backtest engine matching the page’s description. Treat the result as a proposal/award, not validated EnsembleLP backtest evidence; implement a fresh, properly licensed engine. [5][63][6] |
| San Francisco · 2024 | Curvy — https://ethglobal.com/showcase/curvy-vjk7e | “Uniswap Foundation - Integrations, Research, and Experiments” — **2nd place** | v4 hook custom-curve claim; page names constant-sum, v2 constant-product, v3 concentrated and other curves. | A parameter is intended to move between curve shapes / liquidity concentration profiles. | https://github.com/MarcusWentz/eth-sf-2024/tree/805f522d556776f43c0237094042560272b42d53 · Root `LICENSE`: MIT; reviewed `CurveTest.sol` declares SPDX `UNLICENSED`, so do not port that file without clarification.[8][65] | Useful as a contrast: change the AMM invariant and you change pricing/market structure, not just range weights. EnsembleLP should keep standard v4 concentrated liquidity in its MVP. The inspected pin’s `src/CurveTest.sol` contains test-named numeric emulation helpers, not an independently verifiable production hook implementing the full showcase claim; do not port a curve from the description.[7][64][65][8] |
| Bangkok · 2024 | Iceberg — https://ethglobal.com/showcase/iceberg-doqwp | “Uniswap Foundation - Hooks, Hooks, and Hooks” — **1st place** | Uniswap v4 `afterSwap` hook with Fhenix FHE; custom FHERC20/FHERC6909 standards are described for encrypted pool assets / receipts. | Hides order amount, direction and tick/range parameters for private iceberg-style limit orders; order receipts are encrypted. | https://github.com/marronjo/iceberg/tree/0aa11c2fb91fc5b65d731c575c57cfd71f2838dc · Root `LICENSE`: MIT. | Useful contrast and possible future confidentiality research: forecasts reveal strategy and could invite copying. The pin’s hook models encrypted values, epoch state and order crossing after swaps. Do not add FHE to v1: it changes the input and settlement trust model, adds runtime/chain dependencies, and obscures a mechanism EnsembleLP should initially make fully auditable. [3][66][67] |
| Bangkok · 2024 | LVR Minimizing Hook — https://ethglobal.com/showcase/lvr-minimizing-hook-wk95t | “Uniswap Foundation - Hooks, Hooks, and Hooks” — **2nd place** | v4 hook plus `PoolManager.unlock`, ERC-6909 claims and Brevis proof callback; it creates/updates a concentrated range. | Project describes an `open()` path that removes most liquidity so an arbitrageur can correct a stale pool price, then a per-swap rebalance. | https://github.com/jeffishjeff/LVR-Minimizing-Hook/tree/00d2677d458bfdd96d30d9352b804ecb529dcf4f · GPL-2.0-or-later at pin; reuse only if license compatibility is explicitly accepted. | Transfer the explicit centralized position ownership/share accounting and recognition that ranges need lifecycle management. Do not transfer the “pay an arbitrageur to refresh price” mechanism or re-add all liquidity after every swap: it is a different, oracle/MEV/cost-sensitive intervention, and this repo’s GPL terms need a deliberate compatibility decision. [17][68][69] |
| Taipei · 2025 | Watchtower — https://ethglobal.com/showcase/watchtower-d2c1o | “Uniswap Foundation - Uniswap v4 Hook Integrations” — **1st place** | v4 `afterSwap` hook tracks thresholds in per-pool up/down linked lists and calls one-time subscriber actions on crossings. | Swap callers trigger atomic, first-in-line price-condition actions (showcase examples include loan liquidation); no keeper needs to initiate the triggering swap. | https://github.com/jordan-public/watchtower-1timehooks4sale/tree/d98d6ce48a0e59a25f80a54db708c3319e248973 · BUSL-1.1 with named licensor/custom terms at pin; **not a permissive reuse candidate**. | Transfer only the high-level rule: use a pool callback for an event observable in that pool. Reject its user-sized crossing queue on EnsembleLP’s every-swap path: list traversal/callback work can grow with registered watches, and it is unrelated to occupancy scoring. Do not assume the demo’s incentives or callback safety are proven. [15][70][71] |
| Buenos Aires · 2025 | P.A.T — https://ethglobal.com/showcase/p-a-t-s0c42 | “Uniswap Foundation - Uniswap v4 Volatile-Pairs Hooks” — **1st place** | v4 hook / custom swap deltas, Pyth pull-price strategy adapter, and Oasis TEE-backed off-chain batching are described. | Curator/market maker plugs a strategy adapter; ordinary flow is queued and a privileged swap-handler executes batched swaps at a selected price. | https://github.com/Suryansh-23/p.a.t/tree/6e6126aeed7178f98c2ffb9b3179eae4c93e0281 · Root `LICENSE`: MIT. | Transfer modular adapters and a bounded separation between external price input and hook settlement. Do not copy the TEE trust assumption or turn EnsembleLP into a proprietary-price AMM: P.A.T optimizes a different order/pricing problem, not forecasts of time spent in future bins. [11][72][73] |
| Buenos Aires · 2025 | ALA — https://ethglobal.com/showcase/ala-nxpw2 | “Uniswap Foundation - Uniswap v4 Volatile-Pairs Hooks” — **3rd place** | Showcase describes a v4 hook layer for model-driven fees, deltas and liquidity/rehypothecation, plus The Graph data and a testing layer. | Open model-contributor/crowdsourced market-making concept with shared historical data and a default-behavior comparison. | https://github.com/ALA-eth-global/ala-protocol/tree/a6b30e0e621ee339bc4895343f44cea978403d67 · Root `LICENSE`: MIT. | This is the closest “crowd intelligence” analogy, and therefore a differentiation warning: public model submissions or model-based fee changes alone are not novel. Preserve the forecast artifact, prospective scoring and one aggregated CL tick surface. At the inspected pin, the visible hook centers on signed fee/parameter data and vault/fee plumbing; the showcase’s full data-science/model marketplace is not independently evidenced by this limited source set.[13][14][74][75] |
| Buenos Aires · 2025 | Private FHE Intents — https://ethglobal.com/showcase/private-fhe-intents-4hrso | “Uniswap Foundation - Uniswap v4 Volatile-Pairs Hooks” — **2nd place** | v4 hook with encrypted ERC-7984 token balances/intents, off-chain matching, internal hook transfers, and one net AMM swap for unmatched flow; Pyth and a lending shuttle are also described. | Hides trade amount/direction and batches opposite intents before net settlement. | https://github.com/tomi204/Private-v4-Hooks/tree/d538b5c85564ca5a96ff5984cd9b3d200c9b47bf · Contract source declares SPDX MIT, but no root project LICENSE; `hardhat/LICENSE` is a Zama BSD-3-Clause license. **No verified blanket license for the submission; no repo-wide reuse.** | Transfer the architectural distinction between on-chain settlement and off-chain coordination only if EnsembleLP later needs it. Do not conflate private trade-intent matching with curator forecast aggregation or import the FHE/lending stack; its source licensing boundary is not clear enough for repo-level reuse. [19][76][77] |
| Buenos Aires · 2025 | Antidote — https://ethglobal.com/showcase/antidote-i18um | “Uniswap Foundation - Uniswap v4 Stable-Asset Hooks” — **2nd place** | v4 stable-asset insurance hook; showcase describes Pyth pull feeds, permissioned access and tokenized risk shares. | Embeds margin-call protection / claims into pool activity, rather than managing LP ranges. | https://github.com/tatdz/antidote/tree/775aa777a800c1060db2e9ea02354a40f5690bbc · **No project LICENSE found; no reuse.** | Useful negative control: sponsor relevance does not imply mechanism relevance. Do not add insurance, KYC, risk tokens or a stable-asset market to the EnsembleLP MVP; at most, keep the general lesson that price-dependent settlement needs explicit freshness and trust boundaries. [33][34][78] |
| Cannes · 2026 | ALMA — https://ethglobal.com/showcase/alma-07pzd | “Uniswap Foundation - Best Uniswap API Integration” — **3rd place** | Showcase says v4 PositionManager/StateView, Universal Router, Permit2 and Trading API for a delegated, atomic burn→swap→mint rebalance. | Single signed agent delegation with expiry / selector restrictions; rebalances when the position leaves range. | https://github.com/yanisepfl/alma/tree/7bc32d00f4b4eb41ce29e465fe848841b6b85e16 · **No project-wide LICENSE found**; Calibur is vendored and has a separate license, not an ALMA license. | Transfer cost-aware no-trade decisions, transaction bundling and a narrow, revocable action envelope as review prompts. Important source caveat: at this pin `backend/src/lib/call-validator.ts` calls itself a hackathon stub and returns an empty whitelist / `valid: true`; the showcase-described restriction is therefore not verified by this path. Do not claim or copy this as a proven safety model; do not reuse unlicensed ALMA code. [27][79][28] |
| HackMoney · 2026 | CrossLiquid — https://ethglobal.com/showcase/crossliquid-mkd54 | “Uniswap Foundation - Uniswap v4 Agentic Finance” — **1st place** | v4 position manager/vault, dynamic-fee hook and off-chain agent across chains are described. | Scores chain opportunities using yield, volatility and gas; tracks in-flight tasks to avoid duplicate same-chain actions. | https://github.com/mathijs81/crossliquid/tree/7892a2d6393ba58d22e9a71a4a805d28e05e2954 · Root `LICENSE`: MIT. | Transfer one small operational idea: idempotent per-pool/epoch action state and explicit cost inputs. Do not follow its cross-chain funds movement, yield ranking or dynamic fees. They multiply trust, bridge and execution variables; EnsembleLP needs one pool and a forecast object, not an autonomous yield chaser. [29][80][81] |
| Tokyo · 2026 | OniBlock — https://ethglobal.com/showcase/oniblock-4hnma | “Uniswap Foundation - Best Uniswap Stack Contribution” — **3rd place** | v4 `beforeSwap` dynamic-fee hook; an off-chain keeper submits EIP-712 signed model attestations, while a settler grades predictions. | Bounded fee sensitivity applies only to a predicted arbitrage direction; on-chain receipts capture the input/fee, and a rolling Brier/calibration gate can demote a poor model to baseline. | https://github.com/oniblok/oniblock/tree/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72 · Root `LICENSE`: MIT. | **Strong lesson, not an implementation to clone.** Keep expensive inference off the swap path; sign bounded, epoch/block-specific output; emit a receipt; score against later observations and preserve fallback. For EnsembleLP, score categorical occupancy probabilities with a proper score against the declared occupancy histogram, not Oniblock’s binary Brier label for toxic flow. In either system predictive skill ≠ LP return. The large evolving repo is not a substitute for a threat model or independent audit. [21][82][83] |
| ETHOnline · 2026 | TARE — https://ethglobal.com/showcase/tare-ozced | “Uniswap Foundation - Best Uniswap Stack Contribution”; **no place shown** | v4/Base quoting and a fork-pinned hook-bytecode replacement experiment; no custom market-making policy. | Quotes an unchanged pool twice—original hook and inert hook stub—to isolate hook impact; returns “not measurable” rather than a false number when custom accounting or the stub makes the counterfactual invalid. | https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4 · Root `LICENSE`: Apache-2.0. | Transfer the evidence discipline: pin block and pool identity, hold state constant, retain raw inputs and command, test failure modes, and never turn missing/invalid outcomes into zero. Do not call TARE’s hook-fee measurement a PnL backtest or its altered-hook quote a valid counterfactual for every custom-accounting design. [23][84][85] |
| ETHOnline · 2026 | lpTOKEN.fun — https://ethglobal.com/showcase/lptoken-fun-o8dda | “Uniswap Foundation - Best Uniswap Stack Contribution” — **1st place** | v4 `PoolManager` position owned directly by an ERC-20 share vault; showcase describes full-range liquidity, zap deposits, redemption and permit. | Makes a pro-rata claim on a shared position transferable as a familiar token; the project page says the vault avoids an extra NFT/wrapper. | https://github.com/Steemhunt/lptoken-contracts/tree/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7 · Root `LICENSE`: BSD-3-Clause. | Transfer only share-vault accounting ideas: make the share claim and all owned inventory/fees explicit, and avoid hidden wrappers. The pinned vault describes itself as immutable/passive, a single pinned position that never swaps or marks in a foreign numeraire. It is not an active curator ensemble or evidence of relative strategy performance; do not replace EnsembleLP’s calibration mechanism with a share token. [35][86][87] |

### Additional repo/license notes

The Dynamic AMM Fees snapshot contains parallel Uniswap and PancakeSwap folders, each with its own MIT license file; the repository root has no license metadata.[58][59]
The Singapore Unify Finance snapshot has an MIT `contract/LICENSE` and a separately licensed GPL `v4-periphery-example-contracts` directory, so inspect the component before copying it.[61][62]
P.A.T, ALA, CrossLiquid, OniBlock, TARE and lpTOKEN expose project-level license files at their inspected commits; those grants remain subject to dependencies and attribution.[58][59][61]

### Detailed source case studies

These cases look past showcase prose and READMEs to pinned source.[22][24][26]
This is architectural inspection, not a security audit or a test run.[22][24][26]

#### 1. OniBlock: prediction can control bounded policy, while grading stays separate

The showcase gives a readable causal chain: keeper/model estimates whether the next block’s flow is toxic, signs the answer, hook changes the fee only in a direction and within configured limits, and a settler later writes calibration.[21]
At the pinned tree, `contracts/src/OniblockHook.sol` contains separate `Attestation`, `Calibration`, pool configuration and receipt state; tests in `contracts/test/V4AiDecides.t.sol` exercise baseline fee, changes up/down, untrusted/demoted models and fuzzed fee-law equality.[21]
`services/src/settler.ts` defines label formation, groups receipts, computes Brier statistics and a base-rate reference, and posts rolling calibration.[22][82]

**Transfer (bounded analogy):** A later on-chain action can bind to a committed/signed input and retain a receipt linking the admitted input to the action; any later calibration must remain a separate measure.[21][22]
EnsembleLP's separate point-in-time hypothesis is time-occupancy scoring distinct from vault NAV. This comparison does not establish code reuse rights, security, prediction quality or LP economic outcome.
**Evidence limit:** the retained source shows the bounded policy/receipt shape in its sampled file; the precise broader event mechanism and repository claims remain the cited project's, not product facts.[21][22]

#### 2. TARE: make measurement failure an explicit result

The pinned Python `engine/tare/measure.py` computes an original quote, replaces code at the hook address, re-reads to confirm installation, requotes, checks the code stayed replaced, restores it in `finally`, and declines a numerical answer for custom accounting or failed quotes.[24]
The corresponding tests cover zero, normal extraction, custom accounting, unquotable pools, incorrect/in-flight `setCode`, restoration and replay fields.[24][84]
The source page explains why: pool identity includes hook address, so changing the pool would invalidate a same-pool comparison; custom accounting can make “without hook” non-comparable.[24][84][23]

**Transfer:** an EnsembleLP evaluation row should retain epoch/pool/block, exact forecast input, observation, score, pricing convention, benchmark normalization and costs; missing callbacks, stale references or noncomparable cases should have named labels, not fabricated zero return.[24]
**Do not port:** a quote-difference measurement as a substitute for economic reconciliation.[24]
It changes code in a local fork and measures swap output, not deposits, inventory, fees, gas or long-horizon LP PnL.[24][23]

#### 3. Unify Finance: position lifecycle hooks need transfer semantics

At the pin, `PositionManagerSubscriber.sol` restricts notifications to the v4 PositionManager.[60]
`ReputationSubscriber.sol` reacts to subscribe/unsubscribe, liquidity changes and NFT transfer.[60]
It reads current position liquidity/ticks and derives the underlying amounts to track the holder’s amount and start time.[60]
The transfer callback clears the old user’s record and creates a fresh one for the new owner.[60]
This is an actual position-observation architecture relevant to any curator registry/indexer, but the showcase’s reputation metric is tenure/value—not a probability forecast.[26]
The separate `Rebalance.sol` is explicitly exploratory and contains an empty `rebalance()` body; do not infer a functional portfolio rebalancer from the page’s dynamic-tick narrative.[25][26]

**Transfer:** define whether share/position transfer carries, resets or splits reputation and accrued history, and test that state path.[60]
**Do not port:** duration-held as forecast skill, or a position manager/subscriber as if it already supplied a multi-curator shared allocation.[25][26]
The visible project `contract/LICENSE` is MIT, but the broader repository’s license metadata is absent; audit each component and vendored dependency before copying.[26][25][61]

#### 4. P.A.T: isolate adapter input and settlement, then state the trust boundary

At its pinned code, `PropHook` rejects direct pool liquidity changes, separates a normal swap request from a swap-handler execution, emits the request, and uses a configured strategy adapter to price an authorized batch.[72]
`OracleStaticSpreadAdapter` pulls Pyth data and applies a spread; the showcase describes TEE-hosted batching and pluggable strategies.[11][12][72]

**Transfer:** use narrow typed strategy interfaces and make request, authorized decision and pool settlement separately visible.[72]
For EnsembleLP, the adapter input would be a validated forecast vector, not a callable price function or arbitrary amount/calldata.[11][72]
**Do not port:** the TEE as an opaque oracle, proprietary bid/ask pricing, or a high-trust swap handler.[11][72]
A MIT code license makes evaluation possible but says nothing about production safety.[11][12]

#### 5. LP vault boundary: lpTOKEN.fun is a passive comparator, not the strategy

The pinned `LpTokenVault.sol` documents an immutable clone configured for one exact v4 pool key and a range pinned at launch.[86]
Its stated invariant is a pro-rata claim on two raw currencies; it says the vault never swaps, never uses a foreign numeraire, and never treats pool-wide liquidity as its own.[86]
`VaultRange.sol` derives a full-practical-range boundary designed to make tick saturation costly, with explicit limits and a revert for an unprotectable pool.[86][36]

**Transfer:** prove what each ERC-4626-like share represents, identify all NAV components, and make range/tick-boundary choices explicit and testable.[35][86]
**Do not port:** a passive one-range vault’s product boundary as if it were forecast-managed active liquidity, or accept a stable per-share number without matching deposit/withdrawal flows and fee/cost handling.[35][86]
The project’s BSD-3-Clause license is permissive with conditions; preserve notices if code is ever used.[35][86][36]

#### 6. ALMA: a showcase safety description is not enough

The Cannes page describes an EIP-7702 agent with a selector whitelist, expiry and slippage limits.[27]
At the inspected pin, ALMA’s `call-validator.ts` calls itself a hackathon stub and returns an empty whitelist / `valid: true`; Calibur’s vendored example hook is separately marked unaudited and educational.[27][28][79]

**Transfer:** treat scoped authority, expiry, idempotent bundled calls, output minimums and emergency revocation as explicit requirements, not a sentence in a pitch.[27][28]
**Do not claim this pin proves ALMA’s advertised whitelist safety; do not reuse the repo without a project license.** This is an evidence discrepancy, not a claim about private/deployed code or the judging outcome.[27][28]

## Repeated patterns and contrasts

### What repeatedly appears in this bounded ETHGlobal sample

1.
**One visible mechanism at one protocol seam.** Dynamic AMM Fees selects a dynamic swap fee; Unify subscribes to position lifecycle events; Watchtower reacts to a crossing after a swap; P.A.T routes a queued request through a TEE/strategy adapter; LVR Minimizing moves liquidity around a block-opening price correction.[1][15][17]
The reusable lesson is “make the on-chain responsibility small and observable,” not “a `beforeSwap`/`afterSwap` callback guarantees quality.”[1][15][17]
2.
**A tangible user/control artifact.** Iceberg issues private order receipts; Unify presents a position and reputation view; CrossLiquid exposes chain opportunities and agent state; lpTOKEN makes LP exposure itself a transferable token.[3][29][35]
EnsembleLP should render the forecast, aggregate, target allocation, epoch and realized score in a way a depositor can understand before discussing learning rates.[3][29][35]
3.
**Risk/protection narratives are common, but are not demonstrated return evidence.** Dynamic AMM Fees and LVR Minimizing claim to protect LPs by different mechanisms; TARE measures hook swap effects; Oniblock models toxic flow.[1][21][24]
These are different metrics, scopes and intervention points.[1][21][24]
A prize label does not validate a claim of yield, LVR reduction or forecast skill.[21][23]
4.
**Hook v4 is a capability, not the product boundary.** Some projects use the v4 PoolManager/hook for settlement; some are research or UX tooling around v4; some older entries use v3.[5][9][25]
Inspect each project’s claimed use instead of inferring a v4 hook from any mention of Uniswap.[5][9][25]

### UHI is an especially important near-neighbor comparison

Atrium’s UHI retrospective reports its own 2025 project-theme proportions and prize-winning examples, including Prisma (UHI6, Uniswap Prize); these are Atrium-reported programme statistics, not independently audited sector frequencies or ETHGlobal judging patterns.[52]

Atrium’s UHI11 preview lists curated LP networks, signal-driven rebalancing, performance fees/backtesting/migration and reputation-weighted curation; these generic features alone do not differentiate EnsembleLP.[52][53]
Its proposed edge is the *input/score/aggregation contract*: a pre-epoch occupancy distribution, explicit realized-occupancy observation, proper log score and deterministic shared-range ensemble, with a separate cash-flow-matched portfolio ledger.[52]
The Uniswap Foundation describes UHI as a separate v4-hook education and capstone program, not an ETHGlobal event.[52][53][54]

### What this evidence does not say about judges

The official showcase pages establish award labels and project descriptions, not judge deliberations or causal reasons for an award.[1][21][23]
Event categories and public project pages reveal award labels and submitter descriptions, not deliberations or comparative scorecards.[1][21][23]
The observed patterns above are cross-project design similarities, not causal explanations for winning.[1][21]

## Strict exclusions / dead ends

| Candidate / tempting inference | Classification and strict reason for exclusion or limitation |
|---|---|
| **ALPS** (https://ethglobal.com/showcase/alps-1yzq7) | The official page displays a Uniswap API third-place award but says “Created At Open Agents,” not an ETHGlobal event. Excluded from the ETHGlobal winner count; it is not a verified ETHGlobal winner. Its source repo also has no root license file in the inspected tree.[31][32] |
| **Uniforum** (https://ethglobal.com/showcase/uniforum-psxf2) | Project uses Uniswap v4 and won a HackMoney 2026 Uniswap award, but it is an agent debate/coordination example, not a useful direct LP/forecast case. Not needed in the representative set; do not infer a custom hook from it.[50] |
| **Uniswap name in README / project description** | Insufficient. Example: “Uniswap V4 Replayer” is a tool claim, but no official Uniswap winner category was found for the candidate search; do not silently promote it to a prize winner. The ETHGlobal showcase is searched narrowly and the source category must be visible.[unverified] |
| **ETHGlobal Finalist or Top 10 only** | Not a Uniswap prize. For example, a showcase page’s event finalist award does not satisfy the prize test without the separate Uniswap entry.[5][23] |
| **Old v3 or outside scope** | proto is included only because its official ETHGlobal showcase explicitly displays an Uniswap Foundation prize; its technology is v3 and its pin has incomplete runner authorization. It is not evidence of a v4 implementation or a safe modern reuse candidate. [9][56][10] |
| **Curvy / UniV4Backtester implementation claims** | Their official prizes are verified, but inspected public source is insufficient to reproduce the showcase’s full production-level curve/backtest claims. Keep project-page design descriptions labeled as such; do not cite prize as source-level implementation proof. [5][63][6] |
| **Reuse from a public but unlicensed repository** | Rejected for proto, UniV4Backtester, Private FHE Intents (repo-wide), ALMA, Antidote, and others marked in the matrix. A dependency’s MIT/BSD/GPL file is not a license for the submission’s own files. [9][56][10] |
| **BSL/GPL source treated as permissive** | Watchtower’s pinned license is BUSL-1.1 with named/custom terms; LVR Minimizing Hook is GPL-2.0-or-later. Neither is described as an unconditional permissive copy candidate. Obtain compatibility review or implement independently from the concept. [17][68][69] |
| **Award interpreted as security, economic edge or causal attribution** | Rejected for every project. Award verification only establishes the official showcase label; no independent audit, comparative return replay or judging rationale was part of this research.[1][21][23] |

The bounded search does not prove that no other winner exists; the unverified line is deliberately a search boundary, not a universal negative.[5][31][55]

## EnsembleLP-specific recommendations

1.
**Keep distributions first-class and pre-outcome.** Record curator identity, epoch, commitment/reveal time, bucket grid and normalized vector; retain evidence that each forecast precedes the scored observation.[21][25]
This differs from reacting to the current tick or a manager-chosen range.[25][26]
2.
**Make the observation definition inseparable from score.** If scoring time occupancy, accrue the prior bin at swap/epoch boundaries and specify no-swap intervals, out-of-range price migration and missing epochs; do not silently substitute the terminal bin.[22][24]
Oniblock/TARE are receipt/evaluation precedents, not the same score.[22][24]
3.
**Keep three distinct objects:** (a) forecast skill (e.g., declared-reference log score), (b) aggregated target tick weights/authorized rebalance, and (c) realized vault NAV against a cash-flow-matched passive index, including LP amounts, fees and execution costs.[21][22]
Never infer PnL improvement from calibration or a changed weight.[21][22]
4.
**Stay simple in the v1 hot path.** Use ordinary concentrated positions, bounded fixed K, O(1) occupancy accrual and epoch-close math; avoid unbounded per-swap queues, bridges, FHE or inference.[15][19][29]
Winners demonstrate possible designs, not that their cost/trust model fits EnsembleLP.[15][19][29]
5.
**Use a passive fallback and a no-trade region.** A missing reveal, stale reference, failed callback or high rebalance cost must not let a keeper invent a distribution or force movement.[17][27]
Keep withdrawal independent; compare rebalance cost with the value of moving.[17][27][30]
6.
**Write falsification before optimizing.** Compare equal-capital/equal-window passive wide range, no-rebalance, equal-weight forecast ensemble, and cost-aware simple baseline.[22][24]
Freeze held-out epochs.[22][22][24]
Include label/identity permutations and non-reveal tests.[22][24]
Report negative findings.[24][22][24]
TARE’s “not measurable” discipline and Oniblock’s explicit base-rate comparator are relevant testing patterns.[22][24]
7.
**Do not claim strategy-proofness, no-regret, alpha or superior yield.** A proper score does not by itself prove truthful repeated AUM influence under clipping, identity risk, collusion or portfolio-linked payout.[22]
Historical replay is not automatically a causal counterfactual.[24][22][24]
8.
**Do not use winner status as source-license clearance.** Inspect exact files, root/component licenses and dependencies, preserve notices, review GPL/BUSL or mixed terms and default to a fresh implementation when project licensing is absent.[16][18][28]

## Limitations

- This is a broad sample, not an exhaustive ETHGlobal archive census; it emphasizes hooks, positions, LP accounting, prediction/automation and evaluation, plus useful contrasts.[1][5][21]
- Official page wording and winner labels are observed on ETHGlobal pages; GitHub source was inspected at the listed pins without cloning or running it.[1][21]
The event’s submission commit may differ.[2][6]
- I did not test deployments, verify transaction IDs, validate licenses with counsel, inspect every dependency, run benchmarks, contact teams, use funds or post anything.[2][22]
Descriptions are bounded to cited sources.[2][6]
- Exact Uniswap prize place is marked “not shown” when the showcase does not show it.[23][35]
“Uniswap Foundation” categories/labels are transcribed, not standardized across years.[23][35]

## Sources

[1] https://ethglobal.com/showcase/dynamic-amm-fees-x3x1v
[2] https://github.com/jpw993/ethlondon_dynamicfeehook/tree/e4d75517e2cc3e0e4f474a14d4132d31e8c745c7
[3] https://ethglobal.com/showcase/iceberg-doqwp
[4] https://github.com/marronjo/iceberg/tree/0aa11c2fb91fc5b65d731c575c57cfd71f2838dc
[5] https://ethglobal.com/showcase/univ4backtester-ht1e6
[6] https://github.com/Aperture-Finance/UniV4Backtester_ETHSF2024/tree/f1bebaa0ebf3d7ff60891d1633c1a00f790291cb
[7] https://ethglobal.com/showcase/curvy-vjk7e
[8] https://github.com/MarcusWentz/eth-sf-2024/tree/805f522d556776f43c0237094042560272b42d53
[9] https://ethglobal.com/showcase/proto-e9ct5
[10] https://github.com/MkuuWaUjinga/proto/tree/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1
[11] https://ethglobal.com/showcase/p-a-t-s0c42
[12] https://github.com/Suryansh-23/p.a.t/tree/6e6126aeed7178f98c2ffb9b3179eae4c93e0281
[13] https://ethglobal.com/showcase/ala-nxpw2
[14] https://github.com/ALA-eth-global/ala-protocol/tree/a6b30e0e621ee339bc4895343f44cea978403d67
[15] https://ethglobal.com/showcase/watchtower-d2c1o
[16] https://github.com/jordan-public/watchtower-1timehooks4sale/tree/d98d6ce48a0e59a25f80a54db708c3319e248973
[17] https://ethglobal.com/showcase/lvr-minimizing-hook-wk95t
[18] https://github.com/jeffishjeff/LVR-Minimizing-Hook/tree/00d2677d458bfdd96d30d9352b804ecb529dcf4f
[19] https://ethglobal.com/showcase/private-fhe-intents-4hrso
[20] https://github.com/tomi204/Private-v4-Hooks/tree/d538b5c85564ca5a96ff5984cd9b3d200c9b47bf
[21] https://ethglobal.com/showcase/oniblock-4hnma
[22] https://github.com/oniblok/oniblock/tree/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72
[23] https://ethglobal.com/showcase/tare-ozced
[24] https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4
[25] https://ethglobal.com/showcase/unify-finance-9dipd
[26] https://github.com/RegisGraptin/ETHGlobalSingapore/tree/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0
[27] https://ethglobal.com/showcase/alma-07pzd
[28] https://github.com/yanisepfl/alma/tree/7bc32d00f4b4eb41ce29e465fe848841b6b85e16
[29] https://ethglobal.com/showcase/crossliquid-mkd54
[30] https://github.com/mathijs81/crossliquid/tree/7892a2d6393ba58d22e9a71a4a805d28e05e2954
[31] https://ethglobal.com/showcase/alps-1yzq7
[32] https://github.com/yanisepfl/alps/tree/5c10d91114364ac412513000672a6251de6ecce5
[33] https://ethglobal.com/showcase/antidote-i18um
[34] https://github.com/tatdz/antidote/tree/775aa777a800c1060db2e9ea02354a40f5690bbc
[35] https://ethglobal.com/showcase/lptoken-fun-o8dda
[36] https://github.com/Steemhunt/lptoken-contracts/tree/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7
[37] https://ethglobal.com/events/lisbon
[38] https://ethglobal.com/events/london2024
[39] https://ethglobal.com/events/singapore2024
[40] https://ethglobal.com/events/sanfrancisco2024
[41] https://ethglobal.com/events/bangkok
[42] https://ethglobal.com/events/taipei
[43] https://ethglobal.com/events/buenosaires
[44] https://ethglobal.com/events/hackmoney2026
[45] https://ethglobal.com/events/cannes2026
[46] https://ethglobal.com/events/tokyo2026
[47] https://ethglobal.com/events/ethonline2026
[48] https://ethglobal.com/events/buenosaires/prizes/uniswap-foundation
[49] https://ethglobal.com/events/cannes2026/prizes/uniswap-foundation
[50] https://ethglobal.com/events/hackmoney2026/prizes/uniswap-foundation
[51] https://ethglobal.com/events/ethonline2026/prizes/uniswap-foundation
[52] https://blog.atrium.academy/uniswap-hook-incubator-2025-wrapped — Uniswap Hook Incubator: 2025 Wrapped
[53] https://atrium.academy/uniswap — Uniswap Hook Incubator
[54] https://uniswapfoundation.org/blog/introducing-the-uniswap-hook-incubator
[55] https://ethglobal.com/showcase/uniforum-psxf2
[56] https://github.com/MkuuWaUjinga/proto/blob/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1/contracts/src/Strategy.sol
[57] https://github.com/jpw993/ethlondon_dynamicfeehook/blob/e4d75517e2cc3e0e4f474a14d4132d31e8c745c7/Uniswap/src/VolBasedDynamicFee.sol
[58] https://github.com/jpw993/ethlondon_dynamicfeehook/blob/e4d75517e2cc3e0e4f474a14d4132d31e8c745c7/Pancakeswap/LICENSE
[59] https://github.com/jpw993/ethlondon_dynamicfeehook/blob/e4d75517e2cc3e0e4f474a14d4132d31e8c745c7/Uniswap/LICENSE
[60] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/src/ReputationSubscriber.sol
[61] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/LICENSE
[62] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/v4-periphery-example-contracts/LICENSE
[63] https://github.com/Aperture-Finance/UniV4Backtester_ETHSF2024/blob/f1bebaa0ebf3d7ff60891d1633c1a00f790291cb/src/SUniV4Backtester.sol
[64] https://github.com/MarcusWentz/eth-sf-2024/blob/805f522d556776f43c0237094042560272b42d53/src/CurveTest.sol
[65] https://github.com/MarcusWentz/eth-sf-2024/blob/805f522d556776f43c0237094042560272b42d53/LICENSE
[66] https://github.com/marronjo/iceberg/blob/0aa11c2fb91fc5b65d731c575c57cfd71f2838dc/src/Iceberg.sol
[67] https://github.com/marronjo/iceberg/blob/0aa11c2fb91fc5b65d731c575c57cfd71f2838dc/LICENSE
[68] https://github.com/jeffishjeff/LVR-Minimizing-Hook/blob/00d2677d458bfdd96d30d9352b804ecb529dcf4f/src/LvrMinimizingHook.sol
[69] https://github.com/jeffishjeff/LVR-Minimizing-Hook/blob/00d2677d458bfdd96d30d9352b804ecb529dcf4f/LICENSE
[70] https://github.com/jordan-public/watchtower-1timehooks4sale/blob/d98d6ce48a0e59a25f80a54db708c3319e248973/src/Watchtower.sol
[71] https://github.com/jordan-public/watchtower-1timehooks4sale/blob/d98d6ce48a0e59a25f80a54db708c3319e248973/LICENSE
[72] https://github.com/Suryansh-23/p.a.t/blob/6e6126aeed7178f98c2ffb9b3179eae4c93e0281/contracts/src/PropHook.sol
[73] https://github.com/Suryansh-23/p.a.t/blob/6e6126aeed7178f98c2ffb9b3179eae4c93e0281/LICENSE
[74] https://github.com/ALA-eth-global/ala-protocol/blob/a6b30e0e621ee339bc4895343f44cea978403d67/src/ALADynamicFeeHook.sol
[75] https://github.com/ALA-eth-global/ala-protocol/blob/a6b30e0e621ee339bc4895343f44cea978403d67/LICENSE
[76] https://github.com/tomi204/Private-v4-Hooks/blob/d538b5c85564ca5a96ff5984cd9b3d200c9b47bf/hardhat/contracts/PrivacyPoolHook.sol
[77] https://github.com/tomi204/Private-v4-Hooks/blob/d538b5c85564ca5a96ff5984cd9b3d200c9b47bf/hardhat/LICENSE
[78] https://github.com/tatdz/antidote/blob/775aa777a800c1060db2e9ea02354a40f5690bbc/contracts/src/MarginCallInsuranceHook.sol
[79] https://github.com/yanisepfl/alma/blob/7bc32d00f4b4eb41ce29e465fe848841b6b85e16/backend/src/lib/call-validator.ts
[80] https://github.com/mathijs81/crossliquid/blob/7892a2d6393ba58d22e9a71a4a805d28e05e2954/agent/src/agent.ts
[81] https://github.com/mathijs81/crossliquid/blob/7892a2d6393ba58d22e9a71a4a805d28e05e2954/LICENSE
[82] https://github.com/oniblok/oniblock/blob/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72/contracts/src/OniblockHook.sol
[83] https://github.com/oniblok/oniblock/blob/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72/LICENSE
[84] https://github.com/JeanBaptisteDurand/ETH_Online_2026/blob/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4/engine/tare/measure.py
[85] https://github.com/JeanBaptisteDurand/ETH_Online_2026/blob/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4/LICENSE
[86] https://github.com/Steemhunt/lptoken-contracts/blob/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7/src/LpTokenVault.sol
[87] https://github.com/Steemhunt/lptoken-contracts/blob/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7/LICENSE
