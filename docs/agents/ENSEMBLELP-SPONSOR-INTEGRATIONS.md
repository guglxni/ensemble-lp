---
document: ensemblelp-sponsor-integrations-and-agent-plan
date: 2026-12-02
status: binding instruction pack; no implementation performed
model: Kimi K3.1 Pro only
---

# EnsembleLP sponsor integrations and multiagent instruction pack

## 1. Mission and binding decision

Use the current UHI11 theme as product guidance, not as a reason to accumulate integrations. The theme is active management and curation of Uniswap v4 liquidity; the official RFH specifically emphasizes curators and automated strategies managing and rebalancing positions through hooks.[5][6]

**Approved smallest valuable scope:** finish and independently accept the existing HOOK-6 single-chain, direct-core EnsembleLP slice; preserve the accepted synthetic walking skeleton; then prepare a separately gated Unichain Sepolia demonstration. Do not rewrite completed work and do not add Reactive or any partner protocol to the critical path.

**Reactive decision:** optional read-only monitoring after core acceptance; callback-based epoch completion only after a fresh design/security/testnet gate. Reactive's current RFH text offers infrastructure but explicitly has no specific hook request, so it is not a mandate.[6]

**Current-event boundary:** Uniswap Foundation's program/title-sponsor relationship is supported, but exact UHI11 partner sponsors, prize amounts, judging weights, Project ID, late entry, and deployment requirements are not proven by the current captures.[1][2] See `verification/HOOK-9-CURRENT-UHI11-SPONSOR-RESEARCH.md` for the evidence matrix.

This pack is documentation only. It does not authorize a transaction, funding operation, deployment, mainnet action, Git mutation, sponsor contact, publication, or submission.

## 2. Binding authorities and current status

### 2.1 Normative order

All implementers and reviewers must receive the relevant full task text and these authorities; do not send an agent to rediscover the whole repository:

1. `PRD.md`, `MATH.md`, `docs/CONTRACTS.md`, `docs/ALLOCATION.md`, and `TESTING.md` define product, math, protocol, and test behavior.
2. `verification/HOOK-5B-ACCEPTANCE.md` defines the accepted narrow vertical slice.
3. `verification/HOOK-6-VAULT-DEMO-SPEC-REVIEW-03.md` and `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-03.md` define the latest recorded spec/design verdicts and remaining conditions.
4. `verification/HOOK-7-TESTNET-READINESS.md` controls testnet readiness and explicitly denies any current live-deployment claim.
5. `verification/HOOK-8-MULTICHAIN-REACTIVE-RESEARCH.md` controls prior Reactive and historical sponsor research.
6. `verification/HOOK-9-CURRENT-UHI11-SPONSOR-RESEARCH.md` controls current-event and integration dispositions.
7. `docs/agents/REACTIVE-MCP.md` controls any future Reactive MCP use.
8. `docs/development/API-CONTRACT.md` freezes the local synthetic producer/consumer API. A change requires coordinator review before backend or frontend work.

Older implementation reports and README test counts are historical execution receipts, not current integrated approval. A later review may supersede an older status statement; it does not silently rewrite normative math or protocol semantics.

### 2.2 Status that must not be overstated

- HOOK-5B: accepted.
- HOOK-6: latest recorded spec and design reviews pass their reviewed candidate; a fresh coordinator-integrated quality/security acceptance remains necessary.
- HOOK-7: no verified Unichain Sepolia deployment, funded wallet, live pool, or successful public lifecycle receipt.
- HOOK-8: no EnsembleLP Reactive contract, subscription, callback, or deployment.
- Backend/frontend: local synthetic surfaces only; no wallet, chain execution, live economics, or transaction claim.
- This HOOK-9 task: documentation and citation verification only.

## 3. Scope ledger

### 3.1 Core

- Two named curators and five ordered bins: `far-below`, `below`, `center`, `above`, `far-above`.
- Exact WAD vectors, commit/reveal, persistent-roster missingness, weighted aggregation, and fail-closed invalid inputs.
- At most five aligned direct-core positions owned by the router, with exact pool/tick/salt identity.
- Six phases: `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED`.
- Observation starts only after successful allocation; half-open tick-time accounting and one bounded close.
- Actual vault shares and inventory remain distinct from the synthetic passive benchmark; `rho = 0`.
- Bounded pro-rata exit, exact fee/principal attribution, residual handling, and atomic rollback.
- Versioned receipts with exact chain, pool, epoch, transaction, log, position-set, and evidence-state identities.
- Existing local synthetic API/UI with explicit unavailable execution/economics states.

Uniswap hook permission bits are address-encoded, so deployment and verification must prove the mined/assigned address and implemented permissions rather than treating any deployed address as valid.[9]

### 3.2 Optional after core acceptance

- Reactive read-only monitoring and alerting with no write authority.
- Uniswap v4 SDK for offchain encoding or differential position/PoolId checks; it is an auxiliary TypeScript/JavaScript library, not an onchain authority.[11]
- A separately specified valuation adapter only after exact feed and network proof.

### 3.3 Deferred or rejected for this slice

| Candidate | Rule |
|---|---|
| Reactive callback keeper | **Defer.** Fresh plan, template, source check, finality/replay/debt/gas/recovery design, independent reviews, and testnet gate.[13][14][15][16] |
| Uniswap LP API | **Defer; never replace direct-core positions.** It is a hosted transaction-building service and its v4 fee path uses PositionManager, which is a different ownership model.[10] |
| Across | **Defer/reject current scope.** Cross-chain transfers add bridge, terminal-settlement, and accounting risk.[19] |
| Circle CCTP | **Defer/reject current scope.** Burn/mint and destination hooks require real token/domain/finality proof; mock USDC is not canonical liquidity.[20] |
| Brevis | **Defer.** Possible future historical-performance proof, not live scoring or allocation.[17] |
| Ink or other chains | **Defer.** Independent deployment only; no multi-chain receipt or liquidity claim.[8][21] |
| Fhenix | **Defer/reject current scope.** New encrypted threat model and version/network constraints; captured SDK network definitions do not list Unichain Sepolia.[18] |
| Flaunch | **Reject current scope.** RFH ideas exist, but the captured manager-types technical page is a 404.[6][23] |
| Chainlink | **Defer.** No exact current feed/chain/heartbeat proof; no unauthenticated owner marks. |
| EigenLayer AVS | **Defer/reject current scope.** RFH AVS guidance is not a user requirement and adds operator/mainnet trust.[6] |
| Arbitrum Stylus | **Reject current scope.** No rewrite; new/expired Stylus activation is paused on Arbitrum One/Nova while Solidity/EVM is unaffected.[22] |
| Nonzero performance fee, dynamic fees, cross-chain fund movement | **Reject without new specification and security review.** |

No disposition is a prize or eligibility claim.

## 4. Coordinator contract freeze

Before dispatching writers, the coordinator must freeze these shared contracts in the task prompt:

- `PoolKey`/`PoolId`, ordered five-bin IDs, WAD units, signed nats, seconds, tick direction, and atomic token units.
- `poolId`, `epoch`, `gridHash`, `rosterHash`, `activeReceiptGeneration`, and `activePositionSetHash` identity rules.
- `Forecast`, `PolicyRecord`, `PlannedPosition`, `Operation`, `EpochConfig`, `EpochState`, and `EpochReceipt` field ownership.
- Exact phase names, evidence states, `null` semantics, error taxonomy, and API error envelope.
- Mutable versus immutable fields and the only authorized state-transition paths.
- Exact public entrypoints and test files for each writer.

One writer owns each shared type. File-disjoint work does not permit independent schema drift. Any contract change stops affected consumers until the coordinator supplies the revised contract and compatibility cases.

## 5. Disjoint ownership and execution plan

### Task 0: coordinator inventory and gap map

**Owner:** coordinator only.
**Writes:** `verification/HOOK-6-INTEGRATED-PLAN.md` and `verification/HOOK-6-INTEGRATED-MANIFEST.json` (proposed new files).
**Reads:** all binding authorities and current source/test files.

1. Inventory existing protocol, backend, frontend, scripts, and prior review artifacts.
2. Record SHA-256 for every source, test, fixture, lock, and specification in scope.
3. Map every HOOK-5B/HOOK-6 acceptance item to an existing test or a named missing test.
4. Classify each gap as spec defect, implementation defect, test-oracle defect, evidence defect, or external blocker.
5. Freeze the public contracts in §4 and issue disjoint tasks below.
6. Do not regenerate completed components merely because the prior owner exited.

**Acceptance:** every binding requirement has an owner, exact path, test oracle, and current status; no two writers own the same file.

### Task 1: protocol verification and minimal repair

**Owner:** one protocol implementer, Kimi K3.1 Pro.
**Exclusive writes:**

- `protocol/src/**`
- `protocol/test/**`
- `protocol/script/LocalDemo.s.sol`
- `protocol/script/VaultDemo.s.sol`
- `protocol/foundry.toml` only for a reviewed toolchain necessity

**Dependencies:** Task 0. Backend and frontend may proceed only against the frozen synthetic API; they must not consume unfinished chain output.

**Required behavior slices, in TDD order:**

1. Forecast validation and commit/reveal identity.
2. Epoch opening, deadlines, immutable cap, and valid/invalid phase transitions.
3. Weighted aggregation and five-range allocation feasibility.
4. Successful direct-core application and observation origin.
5. afterSwap occupancy, no-swap close, late/duplicate close, and finalization.
6. Vault deposit, bounded partial/full exit, fee/principal attribution, residuals, and recovery.
7. Local demo receipt and negative-path evidence.

For each slice: write one focused failing test, observe the expected RED, write the minimal implementation, observe GREEN, then run the relevant regression suite. For an already-existing guard, use a disclosed temporary mutation to prove the regression can fail, restore the exact source, and rerun GREEN. Never weaken or delete an assertion to obtain a pass.

**Exact acceptance test paths:**

- `protocol/test/Toolchain.t.sol`
- `protocol/test/unit/ForecastValidation.t.sol`
- `protocol/test/unit/EpochLifecycle.t.sol`
- `protocol/test/unit/EnsembleScoring.t.sol`
- `protocol/test/unit/AllocationMath.t.sol`
- `protocol/test/unit/OccupancyMath.t.sol`
- `protocol/test/unit/Inventory.t.sol`
- `protocol/test/unit/ReturnAccounting.t.sol`
- `protocol/test/integration/FiveRangeAllocationLifecycle.t.sol`
- `protocol/test/integration/ScoringLifecycle.t.sol`
- `protocol/test/integration/DirectPositionLifecycle.t.sol`
- `protocol/test/integration/OccupancyLifecycle.t.sol`
- `protocol/test/integration/TwoAssetDeposit.t.sol`
- `protocol/test/integration/ExitPreflight.t.sol`
- `protocol/test/integration/DirectExitAuthorization.t.sol`
- `protocol/test/integration/DirectExitLifecycle.t.sol`
- `protocol/test/integration/DirectExitComparator.t.sol`
- `protocol/test/integration/DirectExitCrossFlow.t.sol`
- `protocol/test/integration/DirectExitEvents.t.sol`
- `protocol/test/integration/DirectExitFailureRecovery.t.sol`
- `protocol/test/integration/DirectExitFuzzMatrix.t.sol`
- `protocol/test/integration/DirectExitGasMatrix.t.sol`
- `protocol/test/integration/DirectExitInventoryValidation.t.sol`
- `protocol/test/integration/DirectExitMixedDecimal.t.sol`
- `protocol/test/integration/DirectExitNumericBoundary.t.sol`
- `protocol/test/integration/DirectExitRecovery.t.sol`
- `protocol/test/integration/DirectExitResidualMatrix.t.sol`
- `protocol/test/integration/DirectExitRouterBoundary.t.sol`
- `protocol/test/integration/VaultDemoNegative.t.sol`
- `protocol/test/integration/VaultDemoGas.t.sol`

**Required adversarial oracles:** zero/one/two valid forecasts; consecutive missing and re-entry; malformed sum and q-min boundaries; negative ticks and extreme aligned ticks; late activation; zero-duration/end-cap rejection; no-swap observation; same-timestamp apply/swap; duplicate callback/close; wrong caller/proxy/pool/epoch/grid; partial and last-holder exit; uncollectable claim; unsolicited tokens; insufficient funds; residual mismatch; atomic revert; and measured `K <= 5` gas/stack behavior.

**Future local gates, not run by this documentation task:**

```bash
cd protocol
forge fmt --check
forge build --sizes
forge test -vvv
forge coverage
```

**Acceptance:** all required test identities execute with zero unexpected failures/skips, exact receipt and accounting invariants hold, gas is measured rather than assumed, and no out-of-scope integration is introduced.

### Task 2: synthetic backend verification and minimal repair

**Owner:** one backend implementer, Kimi K3.1 Pro.
**Exclusive writes:** `backend/ensemblelp/**`, `backend/tests/**`, `backend/README.md`; dependency files only with coordinator approval.
**Dependencies:** Task 0 and frozen `docs/development/API-CONTRACT.md`.

Preserve the local-only synthetic service. Do not add RPC, wallet, transaction, persistence, live-market, or hosted API behavior. Preserve exact decimal strings, literal nonempty curator IDs, canonical JSON/digests, explicit `null`, and structured HTTP 400 errors.

**Exact acceptance test paths:**

- `backend/tests/test_fixture.py`
- `backend/tests/test_forecast.py`
- `backend/tests/test_forecast_validation.py`
- `backend/tests/test_calibration.py`
- `backend/tests/test_calibration_boundaries.py`
- `backend/tests/test_calibration_fixture.py`
- `backend/tests/test_calibration_validation.py`
- `backend/tests/test_api.py`
- `tools/tests/**`

**Future gates:**

```bash
backend/.venv/bin/python -m pytest backend/tests -q
python -m unittest discover -s tools/tests -v
backend/.venv/bin/python -m pip check
```

**Acceptance:** canonical fixture remains byte-identical unless separately approved; all public constructors and endpoints enforce the same domain rules; malformed JSON/UTF-8, duplicate/empty IDs, extreme decimals, rounding failure, and unavailable execution states have exact responses; no synthetic value is labeled as a chain result.

### Task 3: synthetic frontend verification and minimal repair

**Owner:** one frontend implementer, Kimi K3.1 Pro.
**Exclusive writes:** `frontend/src/**`, `frontend/README.md`; `frontend/package.json` and `frontend/package-lock.json` only with coordinator approval.
**Dependencies:** Task 0 and frozen API contract. Do not edit generated in-source JavaScript, declarations, tsbuildinfo, `dist`, or stale `.demo.json` as authoritative source.

Preserve the five-bin editor, exact decimal wire strings, deliberate Alice change, initial/changed aggregate comparison, calibration explanation, and explicit synthetic/unavailable notices. No wallet connect, transaction button, live APY, or sponsor badge.

**Exact acceptance test paths:**

- `frontend/src/test/parsers.test.ts`
- `frontend/src/test/App.test.tsx`
- `frontend/src/test/ApiValidation.test.tsx`
- `frontend/src/test/modulePolicy.test.ts`
- `frontend/src/test/styles.test.ts`

**Future gates:**

```bash
cd frontend
npm run test -- --run
npm run typecheck
npm run build
```

**Acceptance:** all authoritative tests are TypeScript/TSX and actually collected; malformed and boundary API responses fail closed; no unavailable value renders as zero or success; 320px/640px browser geometry, keyboard, and screen-reader checks are separately recorded if UI acceptance requires them.

### Task 4: spec review, then quality review, then coordinator acceptance

**Owners:** fresh read-only spec reviewer, then fresh read-only quality/security reviewer, both Kimi K3.1 Pro.
**Writes:** reviewers write only their assigned reports:

- `verification/HOOK-6-INTEGRATED-SPEC-REVIEW.md`
- `verification/HOOK-6-INTEGRATED-QUALITY-REVIEW.md`
- coordinator writes `verification/HOOK-6-INTEGRATED-ACCEPTANCE.md`

**Order is mandatory:**

1. **Spec review first.** Compare every requirement and exact public behavior; independently probe malformed types, valid extremes, duplicates, identity substitution, missing observations, and state/replay boundaries. Reject scope additions.
2. Repair spec gaps and repeat spec review. Do not start quality review with an open spec gap.
3. **Quality/security review second.** Inspect authorization, arithmetic, external calls, rollback, resource bounds, test quality, dependency pins, and evidence honesty.
4. Repair and repeat quality review. A worker's self-review is not either gate.
5. Coordinator reruns all gates after writers quiesce, parses actual structured reports where available, verifies required test identities/counts/skips, and binds results to current hashes.

Cap repair at three no-progress cycles for a task. On a further blocker, stop dependent work, preserve evidence, and escalate rather than weakening the oracle.

**Evidence package:** raw command output, launcher/runtime versions, exact commands, exit codes, source/test/fixture hashes, collected/passed/failed/pending counts, review verdicts, and remaining limitations. A final successful logging command cannot hide an earlier failed test. Worker-local counts do not transfer across later edits.

### Task 5: Unichain Sepolia preparation and separately authorized execution

**Owner:** deployment implementer only after Task 4 passes and the protocol writer is finished.
**Exclusive proposed writes:**

- `protocol/script/DeployUnichainSepolia.s.sol`
- `protocol/script/VerifyUnichainSepolia.s.sol`
- `docs/DEPLOYMENT.md`
- `verification/HOOK-7-UNICHAIN-SEPOLIA-EXECUTION.md`

**Pre-deployment gates:**

1. Explicit user authorization for testnet transactions and funding.
2. User-supplied Unichain Sepolia RPC and a funded throwaway testnet wallet; no mainnet key.
3. Fresh official address resolution and RPC `eth_chainId`/contract-code checks. The captured metadata identifies chain `1301` and a public RPC explicitly marked not for production use.[12]
4. Exact v4 PoolManager and periphery mappings for the selected chain; Uniswap warns not to assume identical addresses across chains.[8]
5. Hook permission/address proof, exact PoolKey/PoolId, canonical token identity, initial inventory, minimum outputs, and bounded gas.
6. A written finality/reorg policy and a manual recovery path with the same authorization and accounting checks.
7. No secrets in command lines, MCP calls, logs, receipts, frontend, or reports.

**Execution evidence:** deployment and verification transactions, chain ID, code hash, hook permissions, pool initialization identity, two commitments/reveals, allocation, actual position set, observation start/end, close/finalization, partial and full exit where authorized, balances before/after, fees/claims, gas, and explorer-independent RPC receipts. Missing evidence remains `UNVERIFIED`; no fabricated zero or placeholder becomes a live value.

**Stop conditions:** wrong chain/address/code, unexplained balance delta, failed partial settlement, replay, unexpected token residual, unbounded gas, unavailable finality evidence, or any request to use mainnet. Revert/stop rather than patching live state through an owner bypass.

### Task 6: optional Reactive work only after a fresh gate

**Owner:** a new Reactive implementer after core/testnet acceptance and explicit coordinator approval.
**Exclusive proposed writes:** `protocol/src/reactive/**`, `protocol/test/reactive/**`, `protocol/script/reactive/**`, and new files under `verification/reactive-mcp/**`.
**Tool procedure:** `docs/agents/REACTIVE-MCP.md`.

Start with `verification/reactive-mcp/plan-ensemblelp-request-close.json` as the design input. Do not blindly regenerate it. If any event, chain, gas, payload, or trust parameter changes, run `plan_rc` again and diff the result. Use `get_rc_template` with the same arguments, review the generated source, follow TDD, and run `check_rc_source` after every source change.[28]

The only candidate action is bounded epoch completion. It must bind source chain/transaction/log/block identity, destination chain/recipient, pool, epoch, grid, state, action, and request key. It must not select arbitrary calls, move funds, rewrite observations, or bypass manual close.

**Mandatory Reactive test matrix:** unsupported subscription; wrong origin/emitter/selector; wrong RVM ID or callback sender; wrong destination/pool/epoch/action; duplicate origin log; duplicate callback; reordered/stale/reorged origin; failed callback; zero debt; top-up recovery; insufficient/greater-than-limit gas; cron tick with no action; manual close before/after callback; and exactly-once finalization. Reactive documentation states that debt stops execution, failed callbacks still cost gas, reactive gas is capped at 900,000, and callback gas has a 100,000 minimum.[15][16]

## 6. Security, finality, replay, debt, gas, and recovery invariants

These apply to every future automation adapter:

- **Authorization:** authenticate both the network/proxy path and the specific reactive contract; bind the full operation domain. A caller allowlist alone is insufficient.[15]
- **Finality:** label observed, included, confirmed, and finalized states separately. Do not mutate from an unsafe head or treat a submitted request as an applied callback.
- **Replay:** derive request identity from exact source receipt plus step identity; duplicate logs/callbacks cannot reset clocks, issue shares, move funds, or finalize twice.
- **Atomicity:** a PoolManager unlock batch is atomic within its transaction; callbacks, swaps, and manual close are separate transactions ordered by the chain.
- **Debt:** zero debt is an operational stop, not a product failure. Recovery tops up and revalidates state; it never skips authorization or repeats an applied action.
- **Gas:** measure the actual `K <= 5` path. Failed callbacks may still be charged; cron subscriptions can bill on every tick even without action.[13][15][16]
- **Recovery:** manual/permissionless fallback uses the same phase, origin, cap, and idempotency rules. No curative timestamp or owner override may rewrite source observations.
- **Accounting:** actual assets, position principal, attributable fees, obligations, synthetic benchmark shares, and actual vault shares remain distinct. Any future cross-chain slice must prove end-to-end value conservation.[25]

## 7. Prohibited actions and truthful reporting

- No mainnet deployment, mainnet funding, or production RPC claim.
- No public frontend/API exposure without a new security design.
- No Git commit/push, release, publication, sponsor contact, Project ID invention, or submission without explicit user direction.
- No private key, seed, keystore password, API key, or private salt in MCP, logs, citations, or reports.
- No sponsor logo, historical prize, RFH heading, or vendor usage claim presented as current UHI11 eligibility.
- No "testnet executed," "callback received," "economic return," or "integrated pass" without exact current evidence.

Report completed local work, blocked external gates, and unknowns separately. The preferred truthful outcome is a small verified core with explicit limitations, not a broad unverified sponsor demo.

## 8. Ledger coverage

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
