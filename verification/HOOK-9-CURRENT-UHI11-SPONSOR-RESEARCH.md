---
document: hook-9-current-uhi11-sponsor-research
date: 2026-12-02
status: complete from existing captures; no new network retrieval
ledger: research/uhi11-current/ledger.json
---

# HOOK-9: current UHI11 and sponsor-integration research

## 1. Decision

**Finish the existing single-chain EnsembleLP core and its Unichain Sepolia readiness path. Do not add a sponsor integration to the critical path.**

The approved product is a Uniswap v4 curated-liquidity demonstration: two curators submit five-bin occupancy forecasts, EnsembleLP aggregates them, applies at most five direct-core positions, observes tick occupancy, and closes with explicit receipts. Uniswap v4 and the selected Unichain Sepolia target are **core**. Reactive read-only monitoring is **optional later**; a Reactive callback keeper is **deferred behind a fresh design, security, funding, and deployment gate**. Uniswap's SDK and LP API are auxiliary, not substitutes for the direct-core position path.

No current UHI11 partner-sponsor, prize-amount, judging-weight, Project ID, late-entry, or EnsembleLP eligibility claim is made. The official captures prove the UHI11 theme and broad hookathon dates, but not a current partner prize matrix. Historical UHI8/UHI9 Reactive results are evidence of past usage and prizes only.

This was a documentation task. No contract, test, deployment, wallet, Git, sponsor-contact, publication, or submission action was performed.

## 2. Evidence boundary and method

- The report uses the existing `research/uhi11-current` captures and ledger, `verification/reactive-mcp`, HOOK-7, HOOK-8, ENTRY-GATE, and the binding product specifications.
- No `web_search`, repeated retrieval loop, or new MCP call was used. No controlling fact required one of the three permitted direct primary fetches.
- Numeric citations below refer **only** to `research/uhi11-current/ledger.json`. IDs were preserved, not renumbered or imported from another ledger.
- The canonical RFH capture is the rendered Notion text for the current page; the legacy RFH URL is a duplicate route, not independent corroboration.[3][6]
- Official event pages, official protocol documentation, vendor documentation, prior local synthesis, and user-supplied dates are labeled separately. A sales page, RFH idea, historical prize, or vendor blog is not a current UHI11 rulebook.
- `Unknown` means the existing official captures do not prove the fact. It does not mean the fact is false.

## 3. Current UHI11 facts

### 3.1 Theme and tracks

| Item | Officially supported current fact | Boundary |
|---|---|---|
| Cohort | UHI11 runs in the October-December 2026 sequence. | The sponsor page gives the 2026 cadence; the blog labels UHI11 "Curated Liquidity."[2][5] |
| Theme | **Active Management and Curation**, also described as **Curated Liquidity**. | These are compatible labels, not two separate themes.[2][5] |
| Product direction | Curators and automated strategies should actively manage and rebalance liquidity positions directly through hooks, with an emphasis on curated, professionally managed liquidity and onchain capital allocation.[5][6] | EnsembleLP's forecast-to-position-to-observation loop is directly thematic; that is not a prize or admission claim. |
| Track structure | Atrium says each 2026 hookathon has theme-focused workshops/office hours and specific prize pools for the best idea meeting the theme criteria; the RFH separately calls out a special prize track for the theme.[2][6] | Exact UHI11 track names, weights, amounts, and partner allocation are **unknown**. |
| Unichain wording | The current RFH catalog says a "Unichain prize track" rewards innovation and lists integration ideas.[6] | The captured page does not bind that wording to a dated UHI11 rulebook. Treat it as current RFH guidance, not proof of a UHI11 Unichain prize. |

### 3.2 Sponsors and prizes

- Atrium states that Uniswap Foundation funds UHI and is title sponsor for the hookathon prize pool.[1][2]
- The current RFH contains integration sections for Reactive Network, Across, Ink, Circle, EigenLayer, Fhenix, Flaunch, Arbitrum, Unichain, Chainlink, and Brevis.[6] This proves that official integration guidance exists for those names. It does **not** prove that each is a UHI11 sponsor, has a UHI11 prize, or would reward EnsembleLP.
- Atrium says top hooks win prizes, but the captures contain no exact UHI11 prize amounts, per-track allocations, or EnsembleLP award eligibility.[1]
- The historical blog records earlier partner prizes, including YOLO Protocol's UHI5 Across, Circle, Ink, and Uniswap prizes.[5] Those are historical facts only.

**Current-sponsor conclusion:** Uniswap Foundation's program/title-sponsor relationship is supported. A complete current UHI11 partner-sponsor list and all partner prize amounts are **unknown**. No logo or RFH heading may be promoted into a prize claim.

### 3.3 Judging

Atrium describes a demo-day panel of investors and researchers and says that crypto VCs judge projects.[1] The sponsorship sales page lists a judging slot as a possible technology-integration sponsorship benefit.[2] Neither capture supplies a UHI11 scoring rubric, judge roster for this cohort, criterion weights, or a rule that using a sponsor's software earns points.

**Current-judging conclusion:** presentation to an investor/researcher panel is supported; exact UHI11 judging criteria and weights are **unknown**. Build for user value and verifiable behavior, not presumed sponsor scoring.

### 3.4 Dates and deadlines

| Date/item | Evidence class | Exact supported statement |
|---|---|---|
| Orientation | Official Atrium sponsor page | Thursday, October 1, 2026.[2] |
| Hookathon | Official Atrium sponsor page | Monday, November 16 through Thursday, December 3, 2026.[2] |
| Demo Day date | Official Atrium sponsor page | Friday, December 11, 2026.[2] |
| Demo Day time | Official Luma capture | `2026-12-11T16:00:00.000Z` to `2026-12-11T17:30:00.000Z`, with page timezone `America/New_York`; the description identifies the eleventh UHI Demo Day.[4] |
| Final submission | **User-supplied local ENTRY-GATE input** | December 3, 2026 at 11:59 pm PST. No official capture in this packet independently proves the time or timezone. |
| Idea submission | **User-supplied local ENTRY-GATE input** | November 16, 2026 at 11:59 pm PST. No official capture in this packet independently proves the time or timezone. |
| Program applications | Official Atrium program page | "Applications are currently closed."[1] This is a program-application statement, not proof of Project ID or late-entry policy. |

### 3.5 Deployment expectations

The curriculum includes deploying a first hook to Sepolia testnet, and the hookathon asks for a custom capstone presented at demo day.[1] The graduation guide recommends starting on testnet and separately describes Unichain deployment as a requirement for most Uniswap Foundation grants.[7] That graduation/grant guidance is not a UHI11 submission requirement.

**Current-deployment conclusion:** the captures support testnet development and a presented custom hook. They do not prove a UHI11 requirement to deploy to Unichain Sepolia, to deploy to mainnet, to use Reactive, or to integrate any partner. EnsembleLP's Unichain Sepolia target is a local engineering choice supported by published chain and v4 deployment metadata, not an event requirement.[8][12]

### 3.6 Project ID and late entry

`docs/ENTRY-GATE.md` requires the user to supply the Project ID and records late-entry status as unknown. The official captures do not establish a Project ID, late-entry eligibility, a submission endpoint, or an exception to the application/submission dates. "Applications are currently closed" cannot be expanded into a late-entry ruling.[1]

**Status:** **unknown and user-gated**. No agent may invent an ID, request a sponsor exception, or submit the project.

## 4. Historical UHI8/UHI9 separation

### 4.1 Officially captured event context

Atrium lists UHI8 as **Asset-Class Specific Liquidity**, with Hookathon March 2-19, 2026 and Demo Day March 27; UHI9 is **Impermanent Loss and Yield Systems**, with Hookathon May 25-June 11, 2026 and Demo Day June 19.[2] Neither is UHI11.

### 4.2 Prior local sponsor research

The following facts are retained from `verification/HOOK-8-MULTICHAIN-REACTIVE-RESEARCH.md` §4, which contains the underlying official-post captures and quotations in the prior research packet. They are not assigned new numeric IDs here:

- **UHI8 Reactive prize:** SwapPilot and VFA Hook; the alumni entries were UniBrain, PerpHinge, and "Autonomous Liquidity Optimization Hoook" (source spelling retained).
- **UHI8 prize categories:** the prior Atrium newsletter capture linked separate Uniswap, Reactive Network, and Unichain winner pages.
- **UHI9 Reactive prize:** Lambda, Unistrata, Maestro, and Veritas.
- **Usage versus winning:** Reactive's UHI9 vendor post said six projects demonstrated an onchain callback: EvenFlow, Unistrata, TrancheShield, Lambda, Maestro, and Veritas. EvenFlow and TrancheShield are usage examples, not verified Reactive prize winners in the prior Atrium winner post.
- **Lambda limitation:** the prior capture describes a live testnet callback to a stand-in receiver on Unichain Sepolia, while the real Hyperliquid perpetual leg was fork-tested. It is not proof of a production cross-chain hedge.

These historical results show that Reactive automation can be relevant to hook projects. They do not establish current sponsorship, a current prize, safe fund movement, or a reason to enlarge EnsembleLP's scope.

## 5. Integration assessment for EnsembleLP

Disposition meanings: **core** is required for the approved slice; **optional** may be added only after core acceptance without changing its trust root; **defer** requires a fresh written gate; **reject** is unsuitable for the current product slice, not a judgment about the vendor.

### 5.1 Decision matrix

| Integration | Capability and technical basis | Exact EnsembleLP seam | User value | Added trust, code, and test burden | Current-track relevance | Disposition |
|---|---|---|---|---|---|---|
| **Uniswap v4 hook + direct-core positions** | Hook permissions are encoded in the hook address; swaps invoke the selected hook, and direct `PoolManager` positions avoid an NFT/periphery ownership mismatch.[9] | `protocol/src/EnsembleHook.sol`, `EnsembleEpochController.sol`, `EnsembleRouter.sol`, and `EnsembleVault.sol`; five router-owned positions keyed by pool, ticks, and salt. | Converts curator forecasts into actual liquidity and measures realized occupancy rather than displaying only a chart. | PoolManager callback authorization, unlock settlement, position/fee attribution, exact deltas, atomic rollback, boundary and gas tests. | **Direct theme fit.** No special-prize assumption. | **Core.** |
| **Unichain Sepolia** | Chain ID `1301`, public testnet RPC, explorer, and official v4 deployment rows are captured.[8][12] | Deployment target and receipt `chainId`; exact PoolManager/StateView/PositionManager addresses must be resolved and checked at execution time. | A concrete Uniswap-aligned testnet target with low-value demonstration assets. | RPC availability, funded throwaway wallet, contract-code and pool verification, finality, receipts; no production SLA. | Strong ecosystem fit; current UHI11 prize relevance **unverified**. | **Core target after gate; no mainnet.** |
| **Reactive Network** | Event/cron subscriptions can produce callbacks; current docs require system authorization, two-part callback authentication, funding, and failure handling.[13][14][15][16] | Later read-only receipt monitor; separately, a narrowly scoped epoch-completion request from `EnsembleEpochController` to a destination adapter. No arbitrary fund-moving dispatcher. | Monitoring and, later, completion when no swap occurs. | Reactive validators, origin ingestion, signer/proxy, destination caller, finality/replay, debt, gas, failed callbacks, recovery, and new adapter tests. | RFH explicitly offers Reactive infrastructure but names no specific hook request; historical UHI8/UHI9 relevance does not prove a current track.[6] | **Optional read-only later; defer keeper.** |
| **Uniswap v4 SDK** | TypeScript/JavaScript abstractions for v4 contracts, pools, positions, swaps, and liquidity.[11] | Offchain encoding or independent position/PoolId cross-checks; never the authoritative onchain ledger. | Easier auxiliary tooling and differential checks. | Version pinning, ABI/address verification, JS precision boundaries, differential fixtures; no contract-security reduction. | Useful tooling, not a user feature or verified track. | **Optional tooling; defer from smallest slice.** |
| **Uniswap LP API** | Transaction-building endpoints for liquidity operations; v4 fee collection uses PositionManager and `TAKE_PAIR`; API keys must remain server-side.[10] | Only a future user-owned PositionManager workflow. It must not generate EnsembleLP's router-owned direct-core positions or fees. | Potential hosted transaction construction for a different user flow. | API admission/key, hosted calldata trust, chain/token/pool binding, simulation, independent receipt reconciliation, and a separate ownership model. | Official RFH lists API ideas, but no current prize claim; weak fit to the selected direct-core seam.[6] | **Defer; reject as core replacement.** |
| **Across** | Across prices and executes cross-chain transfers and exposes terminal transfer status.[19] | No approved seam. A hypothetical future treasury transfer would be a separate fund-moving adapter, not part of scoring or epoch close. | Possible future asset mobility. | Relayer/bridge trust, destination fill, token identity, partial/failed settlement, accounting, replay, recovery, and end-to-end value conservation. | Historical sponsor evidence exists; current UHI11 relevance **unverified**. | **Defer; reject for current scope.** |
| **Circle CCTP** | Burn-and-mint native asset transfer and destination hooks can trigger actions after arrival.[20] | No approved seam. Do not equate the local mock USDC/WETH fixture with canonical cross-chain USDC liquidity. | Possible future USDC mobility or post-arrival automation. | Attestation, source/destination domains, finality, mint/burn reconciliation, hook caller authentication, replay, recovery, and real token addresses. | RFH lists CCTP/Paymaster/Wallets ideas; current UHI11 prize relevance **unverified**.[6] | **Defer; reject for current scope.** |
| **Brevis** | Historical data access, offchain computation with a ZK proof, and onchain verification form a three-step coprocessor flow.[17] | A future independently verified historical-performance or backtesting receipt; not the live forecast, score, position, or close path. | Could make historical curator claims verifiable without putting all computation onchain. | Data identity, circuit correctness, prover/gateway availability, proof verification, replay/domain binding, and substantial new code/tests. | RFH lists backtesting and historical-performance ideas; thematic but not necessary.[6] | **Defer.** |
| **Ink** | Ink is an OP Stack L2 with one-second block times; official v4 deployments enumerate Ink mainnet contracts.[8][21] | Only an independent future deployment with its own chain ID, addresses, pool, tokens, and receipts. | Another deployment venue, not a new core capability. | New chain operations, address/code/pool verification, funding, finality, and duplicate receipt domains. | RFH lists Ink ideas and historical Ink prizes exist; current UHI11 track **unverified**.[5][6] | **Defer; no multi-chain expansion now.** |
| **Fhenix** | CoFHE provides encrypted computation with tightly version-pinned packages and named supported networks.[18] | A future private-forecast experiment only after the existing commit/reveal threat model is redesigned; no hidden score or position mutation. | Privacy for sensitive curator inputs could be useful. | FHE access control, encrypted-state auditing, package/version coupling, supported-chain constraints, new threat model and tests. Captured network definitions do not list Unichain Sepolia. | RFH has concrete FHE ideas and says valid submissions must use its library, but that wording is not tied to a UHI11 rulebook.[6] | **Defer; reject for current slice.** |
| **Flaunch** | The RFH suggests fee routing, buybacks, and launch-related hooks; the captured manager-types technical URL is a Page Not Found result.[6][23] | No approved seam. A memecoin launcher or fee switch would be a different product and requires fresh technical documentation. | No demonstrated EnsembleLP user need. | Unverified API, tokenomics, fee authority, migration/claim safety, and new economic tests. | Idea-only evidence; current UHI11 track **unverified**. | **Reject for current scope.** |
| **Chainlink** | The RFH suggests oracle-valued positions, dynamic fees, and cross-chain data.[6] | At most a future explicit valuation adapter after an exact feed, chain, decimals, heartbeat, and sequencer policy is proven; never an unauthenticated owner mark. | Potentially better external valuation where a real feed exists. | Oracle identity/staleness, decimals, sequencer and fallback semantics, new trust root, and adversarial price tests. | Thematic oracle possibility; no current UHI11 prize claim. | **Defer; not required for core.** |
| **EigenLayer** | The RFH describes either implementing an AVS integration or consuming an existing mainnet AVS for its sponsor-track guidance.[6] | No approved seam. A future operator/AVS could attest historical analysis, but cannot replace local deterministic scoring or position authorization. | Possible shared operator infrastructure for a later service. | Operator set, slashing/liveness, attestation verification, offchain services, mainnet dependency, and a large new security/test surface. | RFH guidance only; current UHI11 relevance **unverified**. | **Defer; reject for current scope.** |
| **Arbitrum Stylus** | Current Arbitrum guidance pauses new/expired Stylus activation on One and Nova while leaving Solidity/EVM deployment and execution unaffected.[22] | None. EnsembleLP's pinned Solidity 0.8.26/Cancun core remains Solidity; no Rust/Stylus rewrite. | No demonstrated need. | New language/runtime, activation pause, chain-specific tooling, and a second implementation to audit. | RFH lists Stylus ideas; current UHI11 track **unverified**.[6] | **Reject for current scope.** |

### 5.2 Reactive-specific conclusion

Reactive is the strongest optional addition because it can observe events without a swap and the current RFH explicitly offers its infrastructure.[6] That still does not make it core. The existing plan artifact, `verification/reactive-mcp/plan-ensemblelp-request-close.json`, is a design input for a future epoch-completion keeper, not approval to implement or deploy it.

The smallest later keeper candidate is a one-action completion request bound to Unichain Sepolia `1301`, one pool, one epoch, the committed grid hash, `CLOSING` state, and a source-receipt-derived request key. It must not move user funds, select arbitrary targets, rewrite scores, or bypass the existing manual close. Reactive callbacks are separate transactions and are not atomic with swaps or allocation.

### 5.3 Research-paper boundaries

The retained papers motivate checks, not production claims:

- XChainWatcher supports decoding multi-chain events, building relations, and applying detection rules; EnsembleLP may use that model for read-only anomaly monitoring.[24]
- Count of Monte Crypto supports explicit end-to-end inflow/outflow accounting; any future bridge slice needs conservation and residual tests before it can be considered.[25]
- Conditional Transaction Mechanisms shows that evaluation order and delayed writes are mechanism-design concerns; a keeper queue must not pretend callbacks are immediate or free.[26]
- XIR binds messages to authenticated delivery history across protocol boundaries; it is relevant to future multi-hop identity, not evidence that Reactive, Across, or CCTP already supplies EnsembleLP with that property.[27]

None of these papers is a Uniswap, Atrium, or Reactive security endorsement.

## 6. Approved smallest valuable scope

1. **Accept, repair only as needed, and independently review the existing HOOK-6 protocol slice.** Do not regenerate it from scratch.
2. Keep two named curators, five ordered bins, commit/reveal, weighted aggregation, five direct-core positions, afterSwap occupancy, explicit close/finalization, actual vault shares, a separate passive benchmark, and `rho = 0`.
3. Preserve fail-closed missingness, exact WAD arithmetic, immutable epoch configuration, half-open observation intervals, direct-position ownership, bounded exit, and receipt identities from PRD/MATH/CONTRACTS/TESTING and HOOK-5B.
4. Retain the local synthetic backend/frontend as clearly labeled synthetic surfaces. They are not transaction or economic evidence.
5. After integrated specification and quality approval, prepare Unichain Sepolia deployment as a separate gated execution. No deployment is implied by this report.
6. Leave Reactive, LP API, SDK productization, bridges, FHE, AVS, alternate chains, launchers, and Stylus outside the critical path.

The executable ownership and acceptance plan is `docs/agents/ENSEMBLELP-SPONSOR-INTEGRATIONS.md`; the Reactive tool procedure is `docs/agents/REACTIVE-MCP.md`.

## 7. Unknowns and fresh gates

| Unknown | What would resolve it | Until then |
|---|---|---|
| Exact UHI11 partner-sponsor list and prize matrix | Dated official UHI11 rulebook/prize page | Make no sponsor, amount, or eligibility claim. |
| Judging rubric and weights | Official UHI11 judging instructions | Optimize for verified user value, not presumed sponsor points. |
| Official final-submission time/timezone | Official submission instructions | Retain the ENTRY-GATE date as user-supplied only. |
| Project ID and late entry | User-supplied ID plus official organizer confirmation | Do not submit or contact sponsors. |
| UHI11 deployment requirement | Official cohort/submission rules | Treat Unichain Sepolia as local target, not event mandate. |
| Current Reactive lane health at execution time | Fresh read-only network/subscription/health checks | Existing Lasna probe is historical evidence, not readiness. |
| Exact callback ABI and library pin | Fresh official docs plus compile/differential tests | Do not copy legacy examples. |
| Live pool, tokens, marks, funding, and gas | Explicit testnet configuration and funded throwaway wallet | No deployment or economic claim. |
| Flaunch manager API | Working official technical documentation | No integration design from the 404 capture. |
| Chainlink feed and Fhenix target support | Exact current network/feed documentation | No oracle or encrypted-forecast claim. |

## 8. Local implementation status carried forward

- HOOK-5B is the accepted narrow vertical slice.
- HOOK-6 specification review 03 and design review 03 pass the reviewed candidate, while the older integrated quality review remains a failure record until a fresh integrated review passes.
- HOOK-7 records no live Unichain Sepolia deployment, funded wallet, pool, or successful lifecycle receipt.
- HOOK-8 records no Reactive contract, subscription, callback, or deployment.
- Worker-local test counts are not coordinator-integrated acceptance. Current source/test hashes and fresh spec-then-quality reviews are required before any testnet action.

## 9. Ledger coverage

The following groups preserve every current-ledger ID and identify the evidence family used in this pack; no ID is imported from another ledger:

- Program, cadence, and RFH alias: [1][2][3]
- Demo Day, annual review, and canonical RFH: [4][5][6]
- Graduation, v4 deployments, and hook concepts: [7][8][9]
- LP API, v4 SDK, and Unichain network: [10][11][12]
- Reactive contracts, origins, and callbacks: [13][14][15]
- Reactive economy, Brevis, and Fhenix: [16][17][18]
- Across, CCTP, and Ink: [19][20][21]
- Stylus, Flaunch capture status, and XChainWatcher: [22][23][24]
- Accounting, conditional transactions, and XIR: [25][26][27]
- Reactive MCP operating limits: [28]

## Sources

[1] https://atrium.academy/uniswap
    > "Uniswap Foundation’s grant will cover tuition. Applications are currently closed."
    > "Uniswap Foundation is the title sponsor for the hookathon prize pool"
    > "Design a custom hook with your own idea or seek inspiration from a “Request for Hooks” page. You’ll hack solo or in pairs and present your project in a demo day to a panel of investors & researchers. Top hooks will win prizes."
    > "Top crypto VCs (Variant Fund, a16z, Dragonfly Capital, USV) judge the projects."
    > "Learn the evolution of Uniswap from v1 to v4, including architectural decisions and the problems hooks solve. Understand the mathematics behind Ticks & token pair prices. Deploy your first (Memecoin points) hook to Sepolia testnet."
[2] https://atrium.academy/sponsors
    > "UHI11
Active Management and Curation
ORIENTATION
Thursday October 1, 2026
HOOKATHON
Monday November 16 to Thursday December 3, 2026
DEMO DAY
Friday December 11, 2026"
    > "Judging slot for your tech integrations"
    > "The UHI Hookathon is a 3-week online hackathon that is the culminating experience for 100+ experienced Solidity developers focused on building Uniswap v4 hooks."
    > "UHI8
Asset-Class Specific Liquidity
ORIENTATION
Thursday January 15, 2026
HOOKATHON
Monday March 2 to Thursday March 19, 2026
DEMO DAY
Friday March 27, 2026"
    > "UHI9
Impermanent Loss and Yield Systems
ORIENTATION
Thursday April 9, 2026
HOOKATHON
Monday May 25 to Thursday June 11, 2026
DEMO DAY
Friday June 19, 2026"
[3] https://atriumacademy.notion.site/atrium-academy-request-for-hooks
    > "Open proposals for high-impact hooks waiting to be built."
[4] https://luma.com/atrium-pu5d
    > "The 11th iteration of the Uniswap Hook Incubator's Demo Day!"
    > "UHI11 Demo Day - Uniswap Hook Incubator
"startDate":"2026-12-11T11:00:00.000-05:00","endDate":"2026-12-11T12:30:00.000-05:00","organizer""
[5] https://blog.atrium.academy/uniswap-hook-incubator-2025-wrapped
    > "UHI11 (October - December 2026): Curated Liquidity
Focus: Active Management & Curation"
    > "The final Hookathon of 2026 bridges DeFi asset management with Uniswap liquidity. Hooks enable curators and automated strategies to manage positions directly, bringing Wall Street-caliber portfolio management onchain."
    > "YOLO Protocol
(UHI5, Across Prize, Circle Prize, Ink Prize, Uniswap Prize)"
[6] https://atriumacademy.notion.site/Request-for-Hooks-20f5f0444abe80588371e59b27a3e714
    > "The goal here is to empower curators and automated strategies to actively manage and rebalance liquidity positions directly through Hooks — pushing hook innovation toward curated, professionally managed liquidity that drives the next stage of on-chain capital allocation."
    > "Reactive Network doesn’t have specific hook requests for this hackathon. Instead, they are excited to provide the infrastructure that can help you implement a range of ecosystem and sponsor hook ideas listed below, but not limited to just this list."
    > "Ultimately, the Unichain prize track will reward the best innovation of any kind from builders in the Hookathon."
    > "Note: Valid submissions must use operations from the Fhenix FHE library in your smart contracts. (E.g. FHE.add() sub()...)"
    > "AVS or App: for the EigenLayer sponsor track, choose to either implement an AVS integration with Uniswap v4 hooks (aka AVS Builder) or leverage an existing mainnet AVS as part of your solution (aka AVS Consumer App)."
[7] https://atriumacademy.notion.site/graduation-pathways
    > "Start with Testnet: Deploy first to testnet to gather feedback, enable forks, and show momentum while thoroughly testing your code."
    > "Deploy to Unichain:"
    > "Required to be eligible for most Uniswap Foundation grants"
[8] https://developers.uniswap.org/docs/protocols/v4/deployments.md
    > "Integrators should **no longer assume that they are deployed to the same addresses across chains** and be extremely careful to confirm mappings below."
    > "### Unichain Sepolia: 1301"
    > "| [PoolManager](https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol) | [`0x00b036b58a818b1bc34d502d3fe730db729e62ac`](https://sepolia.uniscan.xyz/address/0x00b036b58a818b1bc34d502d3fe730db729e62ac#code) |"
[9] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks.md
    > "Hook contracts specify the permissions that determine which hook functions they implement, which is encoded in the address of the contract."
    > "A hook contract must be deployed to an address whose low bits encode exactly the permissions it implements."
    > "just because you made a hook, that does not mean you will get liquidity routed to your hook from the Uniswap frontend."
[10] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide.md
    > "The Uniswap API lp endpoints are a transaction-building service for liquidity provisioning operations."
    > "Store your Uniswap API key server-side and attach it to requests over HTTPS. Do not ship it in front-end code; proxy calls through your own backend so the key is never exposed to users."
    > "Uniswap v4: Generates a zero-liquidity decrease via the v4 `PositionManager` followed by `TAKE_PAIR` to sweep all collected fees."
[11] https://developers.uniswap.org/docs/sdks/v4/overview.md
    > "The Uniswap v4 SDK provides abstractions to assist you with interacting with the Uniswap v4 smart contracts in a TypeScript/JavaScript environment (for example websites and node scripts)."
[12] https://developers.uniswap.org/docs/unichain/technical-information/network-information.md
    > "**Chain ID**           | 1301"
    > "**Public RPC URL**     | [https://sepolia.unichain.org](https://sepolia.unichain.org) (Not for production use)"
[13] https://dev.reactive.network/reactive-contracts
    > "Implement react() with onlySystem."
    > "Reactive Network replaces the first 160 bits of the payload with the address of the reactive contract that requested the callback, so the destination can authenticate the sender."
    > "Cron subscriptions bill on every tick whether or not your react() does anything."
[14] https://dev.reactive.network/origins-and-destinations
    > "Mainnets and testnets must not be mixed: if the origin is a testnet, the destination must also be a testnet."
    > "Unichain Sepolia
✅
1301
0x775c9B990ADe401060B78D0e98684eEf8d2466C1"
[15] https://dev.reactive.network/callback-contracts
    > "Together they establish that the call came through the network and originated from the contract you trust. Use both, always."
    > "A failed callback still costs you. The proxy charges after the call regardless of the outcome, so a reverting callback method burns gas, emits CallbackFailure, and bills you for the attempt."
    > "Getting callbackSender_ wrong is unrecoverable. There’s no setter, so a mismatched address means redeploying."
[16] https://dev.reactive.network/economy
    > "Execution stops whenever debt is greater than zero, not merely when a contract is underfunded."
    > "The maximum gas limit for reactive transactions is 900,000 units."
    > "Reactive Network enforces a minimum callback gas limit of 100,000 gas."
    > "Validators write these records after delivery, so an empty array means no callback has been recorded yet rather than that one failed."
[17] https://coprocessor-docs.brevis.network
    > "Data Access: Smart contracts, through Brevis’s APIs, can trustlessly access the full historical on-chain data, such as states, transactions, and events, from Ethereum and other chains."
    > "Computation: Developers then can build and deploy their customized business logic as application circuits without any prior knowledge of ZK using Brevis’s SDK. Brevis runs the computation and generates a ZK proof off-chain for the results."
    > "Using the Results: The computation results, along with the ZK proof, are submitted back on-chain for application smart contracts to seamlessly verify and consume."
[18] https://cofhe-docs.fhenix.zone/cofhe/get-started/introduction/compatibility
    > "Every `@cofhe/*` package is released from the same monorepo at the same version, and each one pins the others exactly. Keep them all on the same version."
    > "The SDK ships chain definitions for these networks, exported from `@cofhe/sdk/chains`:"
    > "Ethereum Sepolia | `11155111`"
    > "Arbitrum Sepolia | `421614`"
    > "Base Sepolia | `84532`"
[19] https://docs.across.to/introduction
    > "Across moves money between chains. You tell it what you want to move and where it should land; it prices that transfer, tells you what the user has to authorize, and reports what happened to the funds until the outcome is settled."
    > "Poll the transfer until
status.isTerminal is true rather than assuming a successful submission means delivered
funds."
[20] https://developers.circle.com/cctp
    > "CCTP natively transfers USDC across
blockchains using burn-and-mint, and extends to EURC and registered third-party
assets through [CCTP for non-USDC](https://developers.circle.com/cctp/expanded-assets.md), all without
traditional bridge liquidity pools."
    > "Trigger automated actions on the destination blockchain after assets arrive"
[21] https://docs.inkonchain.com/faq
    > "Ink is an OP Stack Layer 2 launched with 1-second blocktimes."
[22] https://docs.arbitrum.io/notices/stylus-activation-pause-notice
    > "You cannot activate new or expired Stylus contracts on Arbitrum One or Arbitrum Nova while the pause is in effect."
    > "Solidity and EVM contract deployment and execution are unaffected."
[23] https://docs.flaunch.gg/for-builders/manager-types
    > "The URL `for-builders/manager-types` does not exist. This page may have been moved, renamed, or deleted."
[24] https://arxiv.org/abs/2410.02029
    > "It operates in three main phases: (1) decoding events and transactions from multiple blockchains, (2) building logic relations from the extracted data, and (3) evaluating these relations against a set of detection rules."
[25] https://arxiv.org/abs/2410.01107
    > "We show that a simple invariant that balances cross-chain inflows and outflows is compatible with legitimate use, yet precisely identifies every known attack (and several likely attacks) in this data."
[26] https://arxiv.org/abs/2609.12197
    > "A conditional transaction mechanism (CTM) decides which pending conditions to evaluate first because each evaluation delays the eventual write."
[27] https://arxiv.org/abs/2609.20010
    > "This representation binds an application message to an ordered record of authenticated cross-chain protocol deliveries, preserving message identity and verification history across protocol boundaries."
[28] https://dev.reactive.network/reactive-mcp
    > "Reactive MCP never asks for private keys and never sends transactions. It reads chain data and generates code, and you deploy that code yourself. The endpoint is public and needs no authentication. Reactive MCP is an early release (v0.1), so expect tools and report formats to evolve."
    > "Plan. plan_rc turns your description into exact parameters:"
    > "Start from a template. get_rc_template returns a standalone reactive contract, or a pair if the RC sends callbacks to a contract of yours."
    > "Check the source. check_rc_source checks the result against common mistakes. Run it again after every change."
    > "Generated code can be wrong. Read it before it goes on-chain, especially the parts that move funds."
    > "HTTP 429 or 503: too many requests. Retry shortly."
    > "SERVER_BUSY: the tool call wasn’t run. The result includes a retry hint."
    > "RPC_LIMIT_REACHED: the server couldn’t get an RPC slot within the call’s deadline. Retry shortly."
