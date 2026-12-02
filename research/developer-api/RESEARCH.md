# Uniswap developer platform and non-core technology assessment for EnsembleLP

**Research checked:** 19 Nov 2026 (Asia/Kolkata).[unverified]
**Scope:** official Uniswap Developer Platform/API, portal, first-party repos and optional UI.[1][4][20]

## Executive decision

> **Coordinator precedence — integrated specification.** The first-pass critical-path recommendation below is preserved as worker evidence, not the final selection. The canonical design uses an open/standard static-fee v4 pool, a minimal `afterSwap` occupancy hook, and direct-router-owned core positions: the router is the core position owner (`msg.sender`) with explicit bounds and salt, and separately performs PoolManager unlock/`unlockCallback` plus settle/take. PositionManager/NFT ownership is not the critical path. SDK/API support may later be considered for compatible ordinary user-owned standard positions or view/build conveniences after exact compatibility and ownership checks; neither is authority for custom hook-owned position/vault accounting. The LP API remains optional, key-gated transaction building; its callback/proof/vault behavior is untested. Chain history and callback proof are not a Receipt for LP profit.

Use optional LP API builders only for ordinary compatible user-owned standard positions or view helpers after pin, license, and exact ownership/API checks; they are not the critical path or custom hook/vault authority.[23][27][30]

**Core:** the coordinator-selected design uses an open/standard static-fee v4 pool with a minimal `afterSwap` occupancy hook. The PoolManager is the selected core execution surface.[44]

Direct router-owned positions and a separate unlock/settle/take operation are design choices, not tested product behavior. This report preserves earlier PositionManager and permissioning options as historical evidence, not selected design. SDK/API and subgraph surfaces remain optional; no API callback/proof/vault flow is tested, and history or callback receipt is not LP-profit proof.

Use the v4 subgraph only as a possible secondary cross-check; raw logs/replay remain the proposed truth path and neither has been integrated.[16][18][20]

### PositionManager, APIs and ordinary standard positions

PositionManager, LP API builders and SDK methods may be considered later for compatible ordinary user-owned standard positions or view/build conveniences.[11][12][23]

Any future transaction needs independent owner/recipient/bounds/salt/signature/receipt checks.[11][12][30]

These surfaces are not the selected critical path or authority for custom hook-owned positions, router position keys or vault accounting.[23][30]

The current LP API docs describe a key-gated transaction request, not execution. If a separately authorized ordinary-position use case is proposed, verify the exact pool/hook/owner, user signature, broadcast and receipt/readback; none of those was tested here.


## Surface map: USE NOW / OPTIONAL / DO NOT USE

The canonical API disposition above supersedes all following contributor-era priority labels and future workflow/checklist language. The lower sections retain primary docs/source evidence, not an approved integration plan. No endpoint address, SDK package, deployment, API key, callback adapter or receipt is selected for EnsembleLP; a key-gated API response would still need user signature/broadcast and exact state readback.

## Retained developer-API evidence (not product priorities)

The entries below are bounded primary docs/source evidence from the worker packet. They do not set the EnsembleLP core path, establish account/API access, authorize keys or prove compatibility.



## 1. Developer Platform navigation and actual API families

The inspected Uniswap developer pages included current Markdown routes for LP integration and create-position API operations. For future readers, use the currently verified links recorded in [`verification/REPO-AUDIT.md`](../../verification/REPO-AUDIT.md): `https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide.md` and `https://developers.uniswap.org/docs/api-reference/create_position.md`. These page reads establish documented transaction-building capability only, not a compatible EnsembleLP API call. Existing raw packets preserve their original retrieved URL evidence; no old `Sources` block was hand-edited.

## 3. Contributor navigation and API/access notes (historical snapshot only)

These navigation/access observations are retained from the worker research snapshot. They describe pages/products seen then, not a current eligibility, account entitlement, key, route, app behavior or product requirement; use the current official `.md` LP docs links above for a future read.

- Trading API base is `https://trade-api.gateway.uniswap.org/v1`; LP API base is `https://liquidity.api.uniswap.org`.[3][11]
- API calls require `x-api-key`; keep it server-side, not in client bundles.[3][5]
- The Uniswap blog says the platform moved from beta to live; account access was not tested.[6]
- API quote/LP builders return transaction data; wallet signing and chain submission remain with the integrator.[2][3][11]
- No API call was made for this research.[unverified]





## Current availability and access

- The API's supported-chain, token and pool details are time-sensitive; captured values are not selected current product facts.[4][9][10]
- Quote, fee and deployment information is also unselected and does not establish a tested route or product address.[7][27]
- The separate deployments listing remains a research capture, not a selected current state.[42]




## 4. Retained subgraph and source-tree observations

These worker observations may help locate a future evidence source, but they are not selected deployments, API endpoints, event decoders or product integrations. All stated currentness, availability and accuracy must be rechecked before use; no history was queried or replayed for EnsembleLP.


## 4. Contributor raw-history observations (not selected evidence paths)

The following event-query/replay sequence was proposed by the worker only. It requires a real authorized deployment, selected PoolKey/PoolId, ABI, block bounds and a tested decoder; none has been selected or executed for EnsembleLP. Do not use these example steps as claims of current evidence.

## 5. Historical read-only command example (not run here)

This is a worker-captured example only. It requires future operator-supplied addresses/blocks and an authorization decision; do not mistake it for an EnsembleLP dataset, tested command or receipt.

- Worker-captured `cast`/log signature notes below are documentation of the research packet only; no EnsembleLP log query was performed and no returned history supports a receipt or LP-performance claim.



- First-party repo `Uniswap/v4-subgraph` schema defines `Swap` with amounts, post-swap tick/price, timestamp, sender/origin/logIndex.[18][21]
- Its `ModifyLiquidity` records include range bounds, amount, sender/origin/logIndex.[18][21]
- Its `Position` entity tracks tokenId, owner/origin/creation time and derived subscriptions, unsubscriptions and transfers.[18][21]
- PoolHourData/PoolDayData include period prices, volumes and feesUSD.[18][21]
- Those fields support analytics and discovery, not exact raw state replay or an individual position's fee claim.[18][21][29]
- V4 pool IDs are bytes32 hashes derived from PoolKey parameters, not per-pool addresses.[18][29]
- The checked `networks.json` contains Unichain Sepolia PoolManager/PositionManager start blocks 7,092,034/7,094,939; config isn't proof of a public endpoint.[20][22]
- The official PoolManager guide identifies the core surface in this architecture.[44]
- Direct router-owned core positions and separate unlock/settle/take are the coordinator-selected architecture, not an executed integration or a result established by this worker inventory.
- PositionManager/NFT ownership is an evaluated alternative only, not the selected core. Its owner/tokenId-salt/recipient details remain worker-level notes and are not verified against sources in this child namespace.



## 4. Workable recommendation and acceptance tests

The original worker's implementation workflows and checklists below are preserved only as historical suggestions. They conflict with the coordinator-selected direct router-owned core path and must not be read as approved API keys, PositionManager, fee or deployment steps. None ran.

## Retained acceptance-test suggestions (not executed or adopted)



This report records recommendations and acceptance tests, not an executed integration.[unverified]

## 5. Retained evidence-based caveats (integration not executed)

- A successful quote/LP-build response is not a transaction; verify receipt and state.[2][3][11]
- Swap logs give tick/price/fee and amounts, not individual collection or external-dollar NAV.[25][26][29]
- Public subgraph endpoints are examples, not Labs service guarantees; validate deployment and schema.[16][20]
- API and Graph gateway keys require secure handling; don't commit or ship them.[3][5][16]
- `StateView.getSlot0` was smoke-tested on zero PoolId at block 68,209,396; it returned zero values, not a live target-pool result.[26][38]
- No API integration, API-key entitlement or contract deployment was tested.[unverified]





## 6. Retained source-map and primary-source records

The original source-map inventory is preserved below as historical retrieval/page identities; its IDs retain their master numbering. The duplicated final `Sources` block is untouched for parent rendering. These source listings are not an approved integration plan.



[1] https://developers.uniswap.org/docs/trading/overview
[2] https://developers.uniswap.org/docs/trading/swapping-api/getting-started
[3] https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide
[4] https://developers.uniswap.org/docs/trading/swapping-api/supported-chains
[5] https://developers.uniswap.org/docs/trading/swapping-api/faqs
[6] https://blog.uniswap.org/uniswap-developer-platform-is-live
[7] https://developers.uniswap.org/docs/api-reference/aggregator_quote
[8] https://developers.uniswap.org/docs/api-reference/get_supported_chains
[9] https://developers.uniswap.org/docs/api-reference/get_tokens
[10] https://developers.uniswap.org/docs/api-reference/pool_info
[11] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[12] https://developers.uniswap.org/docs/api-reference/create_position
[13] https://developers.uniswap.org/docs/api-reference/increase_position
[14] https://developers.uniswap.org/docs/api-reference/decrease_position
[15] https://developers.uniswap.org/docs/api-reference/claim_fees
[16] https://developers.uniswap.org/docs/ecosystem/subgraphs/overview
[17] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/queries
[18] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/entities
[19] https://developers.uniswap.org/docs/ecosystem/subgraphs/guides/v4-query-examples
[20] https://github.com/Uniswap/v4-subgraph
[21] https://github.com/Uniswap/v4-subgraph/blob/main/schema.graphql
[22] https://github.com/Uniswap/v4-subgraph/blob/main/networks.json
[23] https://developers.uniswap.org/docs/sdks/v4/overview
[24] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/position-fetching
[25] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/collect-fees
[26] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
[27] https://developers.uniswap.org/docs/protocols/v4/deployments
[28] https://github.com/Uniswap/sdks
[29] https://github.com/Uniswap/v4-core
[30] https://github.com/Uniswap/v4-periphery
[31] https://developers.uniswap.org/docs/protocols/universal-router/overview
[32] https://developers.uniswap.org/docs/protocols/permit2/overview
[33] https://developers.uniswap.org/docs/trading/embed-app
[34] https://developers.uniswap.org/docs/trading/custom-interface-links
[35] https://developers.uniswap.org/docs/sdk/swap-widget/overview
[36] https://github.com/Uniswap/widgets
[38] https://developers.uniswap.org/docs/unichain/technical-information/network-information
[40] https://ethereum.org/developers/docs/apis/json-rpc
[41] https://developers.uniswap.org/docs/protocols/v4/guides/managing-liquidity/calculate-fees
[42] https://developers.uniswap.org/docs/deployments
[43] https://developers.uniswap.org/deployments.json
[45] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
[50] https://developers.uniswap.org/docs/changelog/active-notifications/sunset-of-universal-router-2-0-and-2-1-1

## Sources

[1] https://developers.uniswap.org/docs/trading/overview
[2] https://developers.uniswap.org/docs/trading/swapping-api/getting-started
[3] https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide
[4] https://developers.uniswap.org/docs/trading/swapping-api/supported-chains
[5] https://developers.uniswap.org/docs/trading/swapping-api/faqs
[6] https://blog.uniswap.org/uniswap-developer-platform-is-live
[7] https://developers.uniswap.org/docs/api-reference/aggregator_quote
[8] https://developers.uniswap.org/docs/api-reference/get_supported_chains
[9] https://developers.uniswap.org/docs/api-reference/get_tokens
[10] https://developers.uniswap.org/docs/api-reference/pool_info
[11] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[12] https://developers.uniswap.org/docs/api-reference/create_position
[13] https://developers.uniswap.org/docs/api-reference/increase_position
[14] https://developers.uniswap.org/docs/api-reference/decrease_position
[15] https://developers.uniswap.org/docs/api-reference/claim_fees
[16] https://developers.uniswap.org/docs/ecosystem/subgraphs/overview
[17] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/queries
[18] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/entities
[19] https://developers.uniswap.org/docs/ecosystem/subgraphs/guides/v4-query-examples
[20] https://github.com/Uniswap/v4-subgraph
[21] https://github.com/Uniswap/v4-subgraph/blob/main/schema.graphql
[22] https://github.com/Uniswap/v4-subgraph/blob/main/networks.json
[23] https://developers.uniswap.org/docs/sdks/v4/overview
[24] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/position-fetching
[25] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/collect-fees
[26] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
[27] https://developers.uniswap.org/docs/protocols/v4/deployments
[28] https://github.com/Uniswap/sdks
[29] https://github.com/Uniswap/v4-core
[30] https://github.com/Uniswap/v4-periphery
[31] https://developers.uniswap.org/docs/protocols/universal-router/overview
[32] https://developers.uniswap.org/docs/protocols/permit2/overview
[33] https://developers.uniswap.org/docs/trading/embed-app
[34] https://developers.uniswap.org/docs/trading/custom-interface-links
[35] https://developers.uniswap.org/docs/sdk/swap-widget/overview
[36] https://github.com/Uniswap/widgets
[38] https://developers.uniswap.org/docs/unichain/technical-information/network-information
[40] https://ethereum.org/developers/docs/apis/json-rpc
[41] https://developers.uniswap.org/docs/protocols/v4/guides/managing-liquidity/calculate-fees
[42] https://developers.uniswap.org/docs/deployments
[43] https://developers.uniswap.org/deployments.json
[44] https://developers.uniswap.org/docs/protocols/v4/concepts/poolmanager
[45] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
[50] https://developers.uniswap.org/docs/changelog/active-notifications/sunset-of-universal-router-2-0-and-2-1-1
