---
document: ensemble-lp-api-integration-guide
version: 0.1.0
state: current docs inspected; no authenticated API calls were used
---

# Uniswap developer platform / API integration guide

**Key revisions:** direct public HTTP reads of the current LP guide and create-position API reference were made and saved under `research/integrator/official-api/`. This is documentation acquisition, **not** API invocation or application registration. A user API key has not been obtained/used for this project. Normal SDK/public-RPC calls are separate evidence.

## 1. Responsibility split that matters

The current LP guide calls its endpoints **transaction-building** services: the provider gets pool state, computes dependent token amounts using Uniswap SDK machinery, creates calldata and optionally estimates gas; your application handles broadcasting via its own RPC provider, gas payment, errors and user signing. A documented fulfilled request is not itself a chain transaction.[58]

The LP API also documents `NonfungiblePositionManager`/`PositionManager` NFT-token-based mutation and v4 fee claim behavior. EnsembleLP's v0.1 design expects direct core positions keyed by its own router and salt. That ownership distinction is a real integration gate, not just an optional library suffix.[59][234]

**Selected responsibilities:**

| Actor | Required responsibility |
|---|---|
| Uniswap protocol | Deterministic pool state, position modifications, static hooks, flash accounting and actual inventory movement |
| EnsembleLP | Custom forecast/score/epoch state; validate q/grid/owner/intent; build narrow router-owned LP operations; produce truthful evidence |
| Uniswap SDK / official LP transaction builder | Optional, compatible pool/amount/transaction calculator; secondary read/model hints; must be version- and ownership-tested |
| Provider API | A server-side optional transaction builder/quote service under user-controlled account credentials; not the forecaster, settlement executor, oracle or secret truth |
| User's wallet/signing host | Inspect + approve exact transaction / typed permit; no agent-mediated fake signature |
| RPC/host | Satisfying layer-for-layer connectivity alone does not validate semantics; always execute readback |

## 2. Current observed LP endpoints

The current guide says its base host is **`https://liquidity.api.uniswap.org`**, **no version prefix**, every call requires `x-api-key`, and documentation example content type is `application/json`. It documents:[58]

| Endpoint | Intended capability | EnsembleLP posture |
|---|---|---|
| `POST /lp/check_approval` | Check tokens for LP action; can return an approval transaction or typed `v4BatchPermitData` | Mandatory if selecting the provider workflow; not the creation itself |
| `POST /lp/create` | Create V3/V4 position; pass `existingPool` with v4 Pool ID or `newPool` with tokens, fee, tick spacing, initial sqrt price and optional v4 `hooks` | Validated optional candidate. Must not call this wondering what custom allocator policy was executed; inspect returned owner/target/actions |
| `POST /lp/increase` | Increase a documented position represented in supplied operation, including V4 `nftTokenId` | No presumed mapping of core `(router,salt)` to a user/position NFT token ID |
| `POST /lp/decrease` | Remove percentage of a position; documented `liquidityPercentageToDecrease` integer 1–100 | Only if actual owned target/provider permission is demonstrated. Currency/quote slippage matters |
| `POST /lp/claim_fees` | Generate claim; guide says V4 performs `PositionManager` zero-liquidity decrease followed by `TAKE_PAIR` | Reference for a separate PM-owned workflow. Cannot be substituted to claim fees for EnsembleLP's unrelated direct core owner |
| `POST /lp/pool_info` | Current pool state for a token pair | Optional secondary/read view; raw canonical v4 events and state remain primary |
| `POST /lp/create_classic` | V2-only full-range LP interaction | Not in D0; not Uniswap v4 concentrated hook evidence |

This newer source makes a genuine distinction from earlier packet phrasing `/lp/approve`: **the currently read API guide uses `/lp/check_approval`**, not `/lp/approve`. The base signals must be rechecked at implementation time. Support for an arbitrary v4 hooks-controlling policy is the integrator's responsibility; having a `hooks` field does not make any hook valid.[58][45]

### Current request-body facts (V4)

The exact full field set is source-owned; these are only the inspected useful fields needed by a future adapter, not an exhaustive claimed schema:

- `protocol`: protocol enum including `V4` according to guide.
- `chainId`: number; the current create-position schema had a concatenated enum that includes mainnet `1`, Unichain `130`, Sepolia `11155111` and **Unichain Sepolia `1301`**, among others. This is a point-in-time field-schema observation for this endpoint, not an actually verified Unichain API transaction or blanket support for every other provider operation.[45]
- `walletAddress`: exact checksummed supplied owner, not a fixture inference about Treasury ownership.
- Exactly **one** of `existingPool` (token0/token1 addresses and v4 `poolReference`, i.e. the v4 pool ID) or `newPool` (fee/tickSpacing/initialPrice as sqrtRatioX96 and optional `hooks`) fits the create operation's documented scheme.
- `independentToken`: exact address and smallest-unit amount; provider calculates the dependent token amount.
- Supply **one** of `priceBounds` (decimal human string) or `tickBounds` `{tickLower,tickUpper}` raw integers. D0 will prefer exact calculated bounds and then verify any returned tick/adjusted/actual range. Bounds not snapped by hand to a prettier display.
- `slippageTolerance`: decimal input (guide example `0.5` = 0.5%, not numeric `0.005`). Deadline: **Unix timestamp after which the transaction reverts**, named `deadline` in the current reference. High-performance quote APIs have different units/timing assumptions; not default one-second behavior.
- `simulateTransaction`: optional; the current reference says a true value asks for gas fee result. That is gas estimation, not validation of an actual later pool state.
- If `check_approval` returns `v4BatchPermitData`: pass exact provided `batchPermitData` and `signature` from the actual owner signing the typed permit. Current guide specifies the substitution into create/increase body. Signature is not invented by EnsembleLP, and approval may not replace a transaction-facing direct router-owner assessment.
- `gasFee` is optional and estimated, in the base/native unit of that chain according to the current reference. An actual execution cost is measured differently later.

The below is a **future adapter shell**, not something executed to create a position here:

```bash
# AFTER user has explicitly provisioned this credential through the official path:
# inspect the variable name without logging the key or registering a new account.
if [ -z "${UNISWAP_API_KEY:-}" ]; then
  printf '%s\n' 'BLOCKED: UNISWAP_API_KEY is unset; no LP API claim or call can be made.' >&2
  exit 2
fi

# Variables with concrete names are documents, not filled project credentials.
LP_HOST='https://liquidity.api.uniswap.org'
REQUEST_JSON='request.create.approved.json'

# Identity/body first: verify exact current schema, wallet identity, poolReference,
# tick bounds, fee, hooks, deadlines, slippage and simulation before invoking.
curl --fail-with-body --show-error --silent \
  --request POST --url "$LP_HOST/lp/create" \
  --header 'Content-Type: application/json' \
  --header 'Accept: application/json' \
  --header "x-api-key: ${UNISWAP_API_KEY}" \
  --data-binary "@$REQUEST_JSON" \
  --output "${TMPDIR:?}/uniswap-lp-create-response.json"
```

No actual `request.create.approved.json` is needed/created now; avoid fabricated example PoolIds, amounts, deadline or wallet. The reference includes `walletAddress` example strings, but they are not project identity. The future recipe must not download and execute third-party generation scripts without reviewing them.

### Optional `x-agent-info` header

Current create-position API reference documents optional JSON **analytics-only** `x-agent-info`, with `decision_origin` exactly `autonomous` or `human_mediated`, optional `integration_name` and `version`. It declares size/character restrictions and says it cannot change response status/body/swap behavior; don't use it as auth, sample-identification or as an organizer disclosure.[45]

If used in an explicitly authorized request, a legitimate option is:

```json
{
  "decision_origin": "human_mediated",
  "integration_name": "ensemble-lp",
  "version": "0.1.0"
}
```

This is configuration example only. Use `autonomous` if (and only if) the particular later genuinely shown action actually qualifies; not because a researcher is an agent. Never put API keys, session tokens, email/wallet address or user identifiers in this header. For our speculative doc no such request was sent.

### Current response types to verify syntactically and semantically

The full LP current page supplies analogous fields:

```text
requestId: string
token0 / token1: LPToken { tokenAddress, amount: string }
tickLower, tickUpper: integer
adjustedMinPrice, adjustedMaxPrice: string
create: TransactionRequest
gasFee?: string when requested simulation exists
```

A future `TransactionRequest` parser must require:

- exact `to`, `from`, `chainId`, nonempty (`data` != "" / "0x") as provider-guide warns;
- native token `value` in base units, amount string arithmetic, no precision-lost JS Number conversion of a large token bitfield;
- any fee fields (simulation estimates), declared deadlines and encoded action validation before they enter user's signature view;
- both `maxFeePerGas` and `gasPrice` not mixed contrary to provider guide;
- actual nonce identity/native balance and known target code, token balances, safe slippage, pool position / owner identity;
- replay response/`requestId` persists as an independent input record not suffixed by counter-based mock names.

Validate encoded calldata by decoding against **matching selected contract version**. Never edit result `data` to make a desired position fit; fresh request and revalidation are needed. Compare transaction target to exact expected PM/router. Hooks can approve/override protocol interaction only where actual code permits. As the official guide warns, modifying validated calldata can create onchain reverts/losses.[58]

**Provider examples show v4 using `nftTokenId` on increase/decrease.** Their claim flow uses PositionManager/TAKE_PAIR as reference facts. Ensembled core vault inventory must instead discover exact position owner/key and not destroy fee attribution by assuming NFT token IDs apply to core direct minting. If I choose native LP-API operations later, add a reviewed ownership adapter and full test—not compatibility via a contract name.[59]

## 3. Trading Stack and Universal Router integration (optional)

Public guides at /trading describe an app-driven high-level flow around `/check_approval`, `/quote`, and final signing/broadcast. Actual current selected network/version/pair must be verified and host/schema can differ from LP-only service. Do not automatically combine network lists or ignore whether returned route is v4 for my pool.[88][90]

**Useful actually motivated case:** a depositor owns a single token but the frozen LP requires two exact tokens. A separate **explicit deposit-conversion** case may use Trading API routing as optionality, separate from curated position deposit/withdraw state. It introduces quote, signed route, destination receiver, fee, slippage, permit/domain and failed condition none of which may be hidden as autonomous LP strategy.

- Main hooks/allocator do not depend on external routing API.
- Cases only enabled when current **required pool versions/routes/target chain/pair** admitted by an actual relevant provider response. Researchers did not execute authenticated route calls. Do not claim a global provider includes 1301 for all operations based on LP create schema.
- The domain owner or user needs to approve any allowance/intent rather than API preknown userSignature. `Priority reordering`/`urgency` affects gas/speed possibilities, not calibration scores. `gasPrice` and EIP1559 fields need consistent arithmetic.
- Standard Universal Router commands are separate from custom pool/wallet authorization. Never send returned route method invocation as arbitrary period update or reward claim.[63]
- UniswapX/gasless tender status differs from submitted transaction completion; `/order/status` is not a cryptographic receipt for every adjacent state. Only selected application contract state demonstrates intended position/inventory.
- `EIP-5792`, `EIP-7702`, chain-specific wallet delegation and swap-batching fields are optionality requiring a specific user wallet/capability proof, not more gasless claims. No active “Calibur” feature adoption is forced.

Follow [SECURITY.md](../SECURITY.md) for signer/caller/roster/domain checks and save redacted request/response, actualexecutiondigest and actual failure records. If the input conversion fits nowhere in the D0 demo, leave the toolchain out of it.

## 4. SDKs and contract helpers

Use the pinned `Uniswap/sdks` v4 SDK paths from the checked repository record for selected versions only:

- human tick/range conversion checked against raw integer tick/slot;
- liquidity/amount bounds/delta reference with exact tick spacing and UID semantic expectations;
- high-level SDK (`Pool`s, candidate `Position`s, route encodings) compared to actual protocol owner/API produced data;
- convert smallest token units to/from human decimal only with explicit decimals; never double count decimal in a logging/price formatter;
- SDK helpers are **non-authoritative hints/cross-check** unless a real exact protocol integration is executed. Maintain raw StateView/PoolManager events as canonical transaction/position proof.[83][81][76]

No blanket API to “compose Uniswap-all-framework” exists; individual Interfaces and package variants need exact compiler/runtime/SDK version readiness, license and adoption mapping. For hosted version access/admission, server-side key storage is the provider guide's stated condition—it must not be exposed in frontend source. Build a separately scoped backend/proxy adapter after actual permission to obtain/use a key.[58]

## 5. Data APIs/subgraph as optional cross-check

The official Subgraphs page enumerates broad host/provider services/network patterns exactly as researched. It is **not** proof all providers serve all versions/chains or encode EnsembleLP custom raw-history/ownership semantics. Current official v4 entities include hooks/pools/token/state with distinct `pools`/`poolDeployers` filters depending on the current module. Actual endpoint/query/entity version availability must be tested before including a secondary index.[54][57]

When an optional index is enabled:

1. store query, chain/version, block range, schema commit, source/receivedAt and formatted units;
2. retrieve tick/owner/pool history independently from raw RPC metadata while protecting any RPC credentials;
3. check historical total elapsed seconds and exact source/list order against selected hook records;
4. compare position/fee ownership semantics—not just shared pool ID;
5. if the index fails or lags, UI says INDEX_UNAVAILABLE but it cannot usefully regenerate absent canonical events;
6. record the discrepancy as a finding rather than only adjusting display to show a complete path.

Repository [Uniswap/v4-subgraph] in the reuse guide is source/pin provenance, not an existing operational deployment binding. Sources and past observed pattern roots are separate from production state.

## 6. Additional Uniswap capabilities intentionally not forced

- **PositionManager notify/subscriptions:** possible positional updates but not needed for direct router ownership and flow control; any subscriber that's a real contract owner is a whole different model. Require predicate/compatibility proof first from current periphery implementation.
- **LP API hook creation:** can be supported by a `newPool.hooks` field per current guide, but the API returning V4 `PositionManager` direct-to-wallet or other transaction calldata may not know any forecast semantics. Validate caller authority, matching flag bits, returned position id and collect path—not only nonce or positive `requestId`.
- **AI/liquidity-planner developer tools:** current API reference showed `uniswap/uniswap-ai`'s `liquidity-planner` skill as an optional tool. This is a future candidate after repository/license/source inspection; it does not make an LLM a calibrated forecaster or authorize the model to sign. Treat its readme/tools as reference only until `gh` source/license/pin audit clears. Adopting it isn't necessary just because the docs provide it.
- **ERC-6909:** potential internal claim token only if actual settlement path benefits, not extra return merited by selecting stock token address to hold in an NFT. No enable unless all science/test deltas reconcile.
- **Dynamic fees:** v0.1 uses a normal static fee, leaving Strata-like fee controller overlap out; a forced dynamic fee would neither solve LVR nor prove occupancy-forecasting improvement.[184]
- **Custom accounting/return deltas:** no inventory compounds/alter accounting without explicit v4 flag semantics and actual measured user benefit. They dramatically change how `afterSwap` return delta interacts, so are not compatible by preserving flag low bit alone.[228]
- **Rehypothecation hooks/lending:** ergonomic LP side earn yield pattern not testable within the intended original short core then retreat, reference only. Original creator's test success proves none of our balances.
- **UniswapX, cross-chain orders, bridge-linked deposits:** not a component of one-pool/time-occupancy allocation. They resolve routing not prediction skill or economic proof.
- **Liquidity gating:** currently open pool/hook observation reduces API/composability surface. If anti-incentive benchmarking or trusted co-actors **actually** requires exclusive positions after tests, gating is a new policy decision with greater integrator/public LP composability costs and additional core rights/security proof.
- **FLAUNCH, Launchpad, LP migration, public custody/withdraw wrappers:** no new issuance/bridge feature unless explicitly requested later and legal/user/security conditions meet.

## 7. Required integration acceptance, separate labels

1. `DOCUMENTATION_VERIFIED` — official URL, current text/version exactly read and fixture/schema noted; achieved for the current publicly fetched LP-guide artifacts only at captured time.
2. `REPOSITORY_INSPECTED` — valid repo, exact commit, actual source/license paths inspected; adoption issue may remain.
3. `LOCAL_TYPE_COMPATIBLE` — package/compiler/API selected and actual project integration compiles under the observed locked versions.
4. `LOCAL_PROTOCOL_EXECUTED` — intended position / caller / key / settle path commits on an actual selected local engine.
5. `EXTERNAL_ADMISSION_VERIFIED` — correct authenticated API/platform setup genuinely available to this project, no fabricated user/signing key.
6. `TESTNET_EXECUTED` — actual named network and state verified by receipt/readback.
7. `INDEPENDENTLY_REVIEWED` — distinct hash-bound review covers the intended specific scope, not upstream claims alone.

Passing the first two does not confer the others. There are currently **no code claims beyond the tiny documentation/reference helpers** and no product technology-confidence change based solely on viewing a provider page.

## Sources

[45] https://developers.uniswap.org/docs/api-reference/create_position
[54] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/entities
[57] https://developers.uniswap.org/docs/ecosystem/subgraphs/overview
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[63] https://developers.uniswap.org/docs/protocols/universal-router/overview
    > "The `UniversalRouter` is an ETH and ERC20 swap router that aggregates trades across Uniswap v2, v3, and v4. It is unowned and non-upgradeable."
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[81] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/position-fetching
[83] https://developers.uniswap.org/docs/sdks/v4/overview
[88] https://developers.uniswap.org/docs/trading/swapping-api/getting-started
[90] https://developers.uniswap.org/docs/trading/swapping-api/supported-chains
[184] https://github.com/Mattboss10/Strata
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle"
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
[234] https://github.com/Uniswap/v4-core/blob/main/src/libraries/Position.sol
    > "// positionKey = keccak256(abi.encodePacked(owner, tickLower, tickUpper, salt))"
