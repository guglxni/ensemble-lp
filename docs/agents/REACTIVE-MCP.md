---
document: ensemblelp-reactive-mcp-runbook
date: 2026-12-02
status: configured and verified; Lasna testnet exercise run 2026-12-03 (see section 12)
---

# Reactive MCP runbook for EnsembleLP

## 1. Purpose and hard boundary

Reactive MCP is a read-only documentation, chain-diagnosis, planning, template, and static-checking tool. It never needs a private key and does not send transactions; generated code still requires local review and testing before any deployment.[28]

For EnsembleLP, MCP use is **not** core work. Use it only after the coordinator opens the optional Reactive gate in `docs/agents/ENSEMBLELP-SPONSOR-INTEGRATIONS.md`. The current RFH offers Reactive infrastructure without naming a specific hook request, so MCP access is not evidence of a current prize, sponsor requirement, or product need.[6]

No MCP, deployment, wallet, funding, or transaction call was made while writing this runbook.

## 2. Configured Hermes state

The active Hermes configuration at `/Users/aaryanguglani/.hermes/config.yaml` contains:

```yaml
mcp_servers:
  reactive-mcp:
    url: https://mcp.rnk.dev/mcp
    connect_timeout: 60.0
    enabled: true
```

The existing `verification/REACTIVE-MCP-SETUP.md` receipt records supported CLI setup, public HTTP transport, no authentication, and 14/14 tools discovered. It also records the session boundary:

- **Native Hermes tools:** start a new session or run the interactive `/reload-mcp` command after configuration changes. A fresh subagent/session is preferred.
- **Ad-hoc calls:** `mcporter` can call the endpoint in the current session.
- Do not add a duplicate server or hand-edit configuration when the entry already exists.
- A configuration or successful `hermes mcp test reactive-mcp` proves connectivity/tool discovery, not contract correctness, callback delivery, deployment, or service availability.

## 3. Existing local artifacts

| Path | Use | What it does not prove |
|---|---|---|
| `verification/REACTIVE-MCP-SETUP.md` | Setup and prior live read-only verification receipt. | Current network health or deployment readiness. |
| `verification/reactive-mcp/tools-schema.json` | Captured 14-tool schema and server instructions. | That a generated contract is safe. |
| `verification/reactive-mcp/network-lasna.json` | Prior Lasna registry/health response, including observed testnet lanes. | A present RPC slot, finality guarantee, or callback success. |
| `verification/reactive-mcp/search-omni-keeper.json` | Existing documentation-search output. | A complete design or current event rule. |
| `verification/reactive-mcp/doc-reactive-contracts.json` | Existing full Reactive-contract documentation output. | EnsembleLP compatibility. |
| `verification/reactive-mcp/doc-requesting-callbacks.json` | Present but empty; do not cite it as evidence. | Any callback fact. |
| `verification/reactive-mcp/plan-ensemblelp-request-close.json` | **Design input** for a possible epoch-close RC/callback pair. | Approval, compiled source, a deployed address, or a live callback. |

Do not regenerate these artifacts blindly. Read the existing output, identify the missing controlling fact, and make a new named call only when the future Reactive gate requires it.

## 4. Ad-hoc `mcporter` operation

Run from the repository root. The following are the existing verified calling forms:

```bash
npx --yes mcporter list \
  --http-url https://mcp.rnk.dev/mcp --name reactive-mcp --schema

npx --yes mcporter call \
  'https://mcp.rnk.dev/mcp.get_network_info(network: "lasna")' \
  --output json

npx --yes mcporter call \
  'https://mcp.rnk.dev/mcp.search_docs(query: "callback proxy sender authentication")' \
  --output json

npx --yes mcporter call \
  'https://mcp.rnk.dev/mcp.get_doc(slug: "callback-contracts")' \
  --output json
```

Use the native `mcp__reactive_mcp__*` tools when available in a fresh/reloaded Hermes session. Use ad-hoc `mcporter` for a bounded one-off call or to preserve a raw artifact. Do not put a key, seed, keystore password, private salt, or signed transaction in either path.

## 5. The 14 captured tools

The captured server instruction is binding: before writing or changing a reactive/callback contract, call `plan_rc`, then `get_rc_template`; afterward run `check_rc_source`. Use `search_docs` rather than memory for platform questions, never use Legacy APIs, and start deployed-contract debugging with `get_rc_health` or `trace_origin_event`.

| # | Tool | Purpose and exact EnsembleLP use |
|---|---|---|
| 1 | `get_network_info` | Read Lasna/mainnet registry, chain ID, system contract, cron emitter, supported lanes/proxies, node capabilities, fees, and sequencer ingestion. Use `network: "lasna"` for the candidate testnet design; never infer present health from the old capture. |
| 2 | `list_subscriptions` | Read an RC's active filters and Subscribe/Unsubscribe history. Pass the deployer address when checking for accidental EOA-owned subscriptions. Requires a real RC address; do not use a placeholder. |
| 3 | `validate_subscription` | Check chain support, testnet pairing, canonical topic0/event signature, indexed topics, origin code, recent matches, and exact RC filter before or after deployment. Use the full `EpochCloseRequested` signature and actual origin address. |
| 4 | `get_rc_health` | Read debt, reserves, balance, subscriptions, payment failures, blacklist/whitelist events, and react reverts. Required before funding/operation and after a suspected failure. |
| 5 | `trace_origin_event` | Follow an exact Unichain Sepolia origin transaction/log through filter match, sequencer, reactive transaction, callback request, and delivery. Requires origin chain ID and transaction hash; add log index and expected RC when known. |
| 6 | `trace_reactive_tx` | Explain a Reactive transaction, its triggering log, react result, requested callbacks, and known delivery. Use the Reactive transaction hash, not the origin hash. |
| 7 | `decode_callback` | Statically inspect a callback request or Reactive transaction: first address slot, gas, recipient code, callback-sender/RC match, and destination debt. Use before accepting a generated payload and during diagnosis. |
| 8 | `estimate_cost` | Estimate REACT per reaction/day and destination callback costs from live fees. Supply measured react gas, expected events, cron tier, and callback gas; do not use the default gas as a measurement. |
| 9 | `explain_error` | Decode revert data or explain names/selectors such as `InDebt`, `NotAuthorized`, `CallbackNotAuthorized`, `NotAContract`, and `InsufficientGas`. This is offline diagnosis, not a fix authorization. |
| 10 | `plan_rc` | Convert the approved event/callback description into canonical subscription topics, LogRecord decoding, `requestCallbackV_1_0`, proxy, guarded receiver shape, deployment order, funding guidance, and pitfalls. Call before any Reactive source is written. |
| 11 | `get_rc_template` | Call after `plan_rc` with the same trigger arguments to obtain Omni reactive/callback templates. Treat output as unaudited generated source, not a drop-in product. |
| 12 | `check_rc_source` | After every source write/change, statically check for Legacy API, missing `onlySystem`, noncanonical topics/payloads, zero-topic mistakes, unsubscribe drift, bad callback first argument, gas bounds, missing callback modifiers, and cron cost. Findings are "likely," not proof. |
| 13 | `search_docs` | Search bundled current Omni documentation for subscriptions, callbacks, economy, cron, RPC, networks, and debugging. Use specific queries and retain the returned sections/URLs. |
| 14 | `get_doc` | Retrieve a full bundled page or section by slug/anchor, including `reactive-mcp`, `origins-and-destinations`, `reactive-contracts`, `callback-contracts`, `economy`, and `debugging`. |

The schemas and optional-parameter limits are in `verification/reactive-mcp/tools-schema.json`; consult that capture before constructing a non-native call. Do not invent parameters or use a mainnet network value for the approved testnet design.

## 6. Existing epoch-close plan input

`verification/reactive-mcp/plan-ensemblelp-request-close.json` is the starting design artifact. Its material inputs are:

```json
{
  "originChainId": 1301,
  "originContract": "0x0000000000000000000000000000000000000001",
  "eventSignature": "EpochCloseRequested(bytes32 indexed poolId, uint64 indexed epoch, bytes32 gridHash, bytes32 activePositionSetHash)",
  "destinationChainId": 1301,
  "callbackFunction": "onReactiveEpochClose(address reactiveContract, bytes32 poolId, uint64 epoch, bytes32 gridHash, bytes32 activePositionSetHash, bytes32 requestKey)",
  "gasLimit": 300000,
  "network": "lasna"
}
```

The origin address is an explicit placeholder, not a deployed EnsembleLP controller. The plan also names Lasna system contract `0x8888888888888888888888888888888888888888`, Unichain Sepolia callback proxy `0x775c9B990ADe401060B78D0e98684eEf8d2466C1`, and a `requestCallbackV_1_0` configuration. Re-resolve all addresses and support at execution time; do not copy them into a transaction from this document.

The candidate is deliberately narrow: observe a specific epoch-close request and call one destination completion function. It does not authorize fund movement, arbitrary target calldata, forecast mutation, score rewriting, or a replacement for manual close.

## 7. Required plan-to-template-to-check workflow

### Step 0: open the design gate

- Core HOOK-6 integrated acceptance is complete.
- The user has separately authorized Reactive testnet work.
- The exact origin contract, event, destination adapter, chain, pool/epoch domain, request-key rule, finality policy, and recovery behavior are written.
- The existing plan is copied into the review packet with its SHA-256; no existing artifact is overwritten.

### Step 1: confirm documentation and network

1. Use `search_docs` for the controlling subscription/callback/economy question.
2. Use `get_doc` for the full relevant section.
3. Use `get_network_info(network: "lasna")` for current registry and lane data.
4. Stop on missing Unichain Sepolia support, testnet/mainnet mismatch, or unavailable controlling documentation. Reactive documentation requires testnet origins to pair with testnet destinations.[14]

### Step 2: plan

Call `plan_rc` with the approved exact arguments. If they match the existing artifact, compare the new result with it and explain every difference. If any argument changes, save a new plan and treat the old one as historical. Do not blindly regenerate until an answer happens to look preferable.

### Step 3: template

Call `get_rc_template` with the same trigger arguments and explicit names such as `EnsembleEpochReactive` and `EnsembleReactiveAdapter`. Save raw output. Review the generated source before creating any project file.

### Step 4: local TDD and static checks

1. Write failing authorization, replay, finality, debt, gas, failure, and recovery tests first.
2. Add the minimum generated/adapted source needed for one behavior.
3. Run `check_rc_source` after every Reactive or callback source change, with the complete source and correct `kind`.
4. Run local compile/unit/integration/fuzz gates and retain exact results.
5. Obtain fresh spec review, then quality/security review. A clean MCP static result is not either review.

### Step 5: pre-deployment validation

- `validate_subscription` with actual origin address, full event signature, canonical topics, expected RC when available, and Lasna.
- `decode_callback` for the exact destination chain, recipient, payload, RC, function signature, and gas.
- `estimate_cost` using measured react/callback gas and actual event/cron frequency.
- Explicit funded throwaway testnet accounts and user authorization; no credentials pass through MCP.

### Step 6: post-deployment read-only verification

- `list_subscriptions` to prove the RC, not its deployer EOA, owns the exact active filter.
- `get_rc_health` to verify zero debt, reserves/balance, and active subscriptions.
- `trace_origin_event` for the exact origin receipt/log.
- `trace_reactive_tx` and `decode_callback` for the Reactive transaction and callback request.
- Independently read destination receipts/state. A requested or received callback is not an applied epoch transition.

## 8. Security and generated-code review checklist

Generated code can be wrong, especially where funds move; the MCP documentation explicitly requires reading it before onchain use.[28] EnsembleLP's candidate should not move funds at all.

### Reactive contract

- Use Omni APIs only; reject `vmOnly`, `service.subscribe`, and `emit Callback` legacy patterns.
- Constructor subscription uses the actual RC address and canonical event topic; no deployer-EOA subscription.
- `react()` has `onlySystem`; no public react path.
- Decode only the expected event fields and bind origin chain, emitter, transaction, log index, block identity, pool, epoch, grid, position-set hash, action, and request key.
- Use the documented ignore sentinel for wildcard topics rather than accidentally using a zero topic.
- No arbitrary `(target, bytes, msg.value)` dispatcher and no owner-selected pool/epoch payload.
- Cron is not needed for the first candidate; if later added, price every tick, including ticks with no action. Cron subscriptions can bill on every tick.[13]
- Pause/resume cannot rewrite observations or bypass destination authorization.

### Destination callback

- First callback parameter is the address slot expected by the current API.
- Require both the service-provider/proxy check and the exact callback-sender/RC check; the documentation says to use both always.[15]
- `callbackSender_` is immutable and correctly initialized. A wrong value requires redeployment, not a hidden setter.[15]
- Bind destination chain, recipient, pool, epoch, grid, expected state, permitted action, and request key.
- Duplicate/stale/reordered callbacks cannot reset clocks, issue/burn shares, move assets, or finalize twice.
- Manual close and callback close share the same phase, origin, cap, and idempotency rules.
- Failed callback handling preserves evidence and does not fabricate a successful observation or close. Failed callbacks can still emit failure and charge gas.[15]

### Finality, replay, debt, gas, and recovery

- Define the origin confirmation/finality policy before subscription. MCP traces do not themselves prove reorg safety.
- Persist exact source receipt identity and consumed request key; duplicates are explicit no-ops/reverts according to the approved state machine.
- Zero debt stops execution; top-up recovery revalidates current state and never repeats an applied action.[16]
- Measure gas. The captured economy documentation gives a 900,000 reactive-transaction maximum and 100,000 callback minimum; these are protocol bounds, not recommended EnsembleLP values.[16]
- Keep a manual/permissionless recovery path with identical authorization and accounting checks.
- Any unexpected token movement, residual mismatch, unbounded retry, or owner bypass stops the demonstration.

## 9. Rate limits and failure handling

The captured MCP documentation identifies three retry classes: HTTP 429/503, `SERVER_BUSY`, and `RPC_LIMIT_REACHED`.[28]

- On HTTP 429/503, retry shortly with exponential backoff and jitter; maximum three attempts for one controlling call.
- On `SERVER_BUSY`, treat the tool as not run and follow the returned retry hint.
- On `RPC_LIMIT_REACHED`, the server did not obtain an RPC slot before deadline; retry later, not in a tight parallel loop.
- Do not fan out duplicate calls or repeatedly regenerate plans/templates to bypass a limit.
- After the retry cap, record `UNAVAILABLE`/`UNKNOWN`, preserve the error, and continue from existing evidence where possible.
- Public RPC infrastructure can be load-balanced with differing capabilities. A successful response is not a service-level guarantee.
- Never convert an empty output, including `doc-requesting-callbacks.json`, into a quoted fact.

## 10. Output preservation and evidence integrity

For each new ad-hoc call, preserve raw stdout, stderr, exit status, timestamp, exact command, and SHA-256 under a new name in `verification/reactive-mcp/`. Do not overwrite the existing schema, network, search, documentation, or plan artifacts.

Suggested naming:

```text
verification/reactive-mcp/<utc>_<tool>_<subject>.json
verification/reactive-mcp/<utc>_<tool>_<subject>.stderr
verification/reactive-mcp/<utc>_<tool>_<subject>.exit
verification/reactive-mcp/<utc>_<tool>_<subject>.sha256
```

For generated source, also preserve the plan/template/check response hashes and the exact reviewed local source/test hashes. A report must distinguish:

- `PLANNED`: plan/template exists.
- `STATICALLY_CHECKED`: `check_rc_source` returned findings/no findings.
- `LOCALLY_VERIFIED`: named local tests passed against a recorded hash.
- `SUBSCRIPTION_VALIDATED`: exact filter checked.
- `REACTIVE_REQUEST_SUBMITTED`: origin/request evidence exists.
- `REACTIVE_CALLBACK_RECEIVED`: destination receipt exists.
- `LOCAL_ACTION_APPLIED`: destination state transition and accounting verified.

None of these labels implies current UHI11 sponsorship, a prize, production readiness, or permission to submit.

## 11. Current unknowns

- Deployed RCs exist on Lasna testnet (section 12); real callbacks were delivered and one applied `requestClose()`, but no callback has finalized an epoch.
- The plan's origin address is a placeholder and all live addresses require fresh resolution.
- Current Lasna/Unichain Sepolia lane health, finality behavior, fees, and RPC availability are not established by the old probe.
- The exact current Omni library pin and callback ABI must be compiled and differentially tested before use.
- Reactive's historical UHI8/UHI9 prizes and current RFH presence do not prove a UHI11 track or EnsembleLP eligibility.
- No mainnet, public deployment, sponsor contact, publication, or submission is authorized.

## 12. Ledger coverage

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

## 12. Lasna testnet exercise status (2026-12-03, issue #6)

Read-only MCP captures from this exercise are in `verification/reactive-mcp/lasna-testnet/` (run 01) and `lasna-testnet-02/` (run 02): `get_network_info`, `plan_rc`, `check_rc_source` with explicit kinds (RC, adapter, and the corrected RC), `list_subscriptions`, `get_rc_health`, `trace_origin_event`, `trace_reactive_tx`, `validate_subscription`; no keys, no transactions.

- **Run 01 (frozen filter):** static checks `OK_SOURCE`, `plan_rc` `OK_PLAN`, `list_subscriptions` `OK_SUBSCRIBED`, `get_rc_health` `HEALTHY`, but `trace_origin_event` returned `REACTED_NO_CALLBACK`: the frozen `react()` filter did not match the live Cron100 log (indexed block number in `topic1`, empty `data`, `opCode 2`). See `verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md`.
- **Run 02 (corrected filter, user-approved):** the RC requested callbacks from real ticks (`trace_reactive_tx`: "react() succeeded and requested 1 callback(s)"); the adapter received five `NOT_DUE` no-ops and one applied `REQUEST_CLOSE`. `FINALIZE_MANUAL` deliveries failed at the proxy (`CallbackFailure`) for lack of gas under the frozen 600000 limit. See `verification/HOOK-10-REACTIVE-TESTNET-FINDING-02.md`.
- **Tool caveats seen live:** after a successful delivery the MCP trace tools report `CALLBACK_NOT_POSTED` because Lasna does not post delivery results back (read delivery from the destination); `validate_subscription` returned `NO_RECENT_EVENTS` while ticks were occurring; the `tools.reactive` monitor now accepts the live `list_subscriptions`/`get_rc_health` shapes but its trace/decode components still need a source-evidence envelope the MCP does not provide.
- **Still unknown/unproven:** callback-driven finalization, behavior with a corrected callback gas limit, replay protection under real repeated delivery beyond the observed NOT_DUE/failure cases, delivery guarantees, validator decentralization, anything on mainnet.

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
