# EnsembleLP implementation plan

> **For a future Hermes implementation session:** use the `subagent-driven-development` process when the user actually requests a build: bounded task ownership, two independent reviews per slice, then coordinator reruns the current integrated gates. Do not execute this plan merely because the file exists.

**Goal:** prove one real v4 loop: pre-outcome occupancy forecasts → calibrated bounded weights → actual shared LP placement → elapsed tick-bin evidence → separate score and real inventory/accounting receipt.

**Architecture:** a minimal `afterSwap` hook; fixed domain-bound commits/reveals; an explicitly post-lock `ALLOCATION_APPLIED` observation origin; a narrow direct-core unlock router with actual position ownership; bounded correct integer scoring; an explicit two-token share ledger and direct-core pro-rata exit; optional separately verified external valuation/callback/API adapters. Read [PRD.md](PRD.md), [ARCHITECTURE.md](ARCHITECTURE.md), [docs/CONTRACTS.md](docs/CONTRACTS.md), [MATH.md](MATH.md), [docs/ALLOCATION.md](docs/ALLOCATION.md), [SECURITY.md](SECURITY.md) and [TESTING.md](TESTING.md) as the same contract, not stylistic suggestions.

**Technologies:** Solidity/Foundry; actual pinned v4 core interfaces and selected authorized helpers; narrow original scoring/range logic; optional v4 SDK/React+TypeScript/viem; optional authorized Chainlink and Reactive adapters via [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md). No hidden credentials, external ADR/instructions, remote AI forecast or live fund use is part of this research pack.

---

Before coding the main loop:

This is a proposed decision contract and risk plan. A future builder must obtain user authorization for requested product implementation; no publication, Project ID or event eligibility is established.

Before coding the main loop:

- Establish the currently selected user's intent and workspace, and confirm whether official entry/late registration and actual prize requirements are known. Don't block a local learning prototype if public contest participation is unavailable, but do not imply submission eligibility. See [docs/ENTRY-GATE.md](docs/ENTRY-GATE.md).
- Confirm beta/publication/license requirements from user and independent reviewer. Root licensing remains unselected. Do not copyright/reuse competitor code or assume MIT terms from isolated metadata. Follow [docs/REPO-INTEGRATIONS.md](docs/REPO-INTEGRATIONS.md).
- Preserve inherited edits. Inventory `src`, `test`, `script`, `app` and any existing Git histories; no reset/stash/deletions merely to simplify agent contexts. This current research root is not a Git repo and has no product sources; future work may differ.
- Identify exact target protocol deployments/headcs/network environments through current official sources. This pack's read-only 1301 RPC/state lookup is not a product deployment. Mark target/pool/feed unresolved until actual value observation by authorized actor.
- Establish the currently selected user's intent and workspace, and confirm whether official entry/late registration and actual prize requirements are known. Don't block a local learning prototype if public contest participation is unavailable, but do not imply submission eligibility. See [docs/ENTRY-GATE.md](docs/ENTRY-GATE.md).
- Confirm beta/publication/license requirements from user and independent reviewer. Root licensing remains unselected. Do not copyright/reuse competitor code or assume MIT terms from isolated metadata. Follow [docs/REPO-INTEGRATIONS.md](docs/REPO-INTEGRATIONS.md).
- Preserve inherited edits. Inventory source/tests/scripts/UI and Git history; this scope remains docs only.
- Identify exact target protocol deployments/headcs/network environments through current official sources. This pack's read-only 1301 RPC/state lookup is not a product deployment. Mark target/pool/feed unresolved until actual authorized observation.
- An available API key and browser interaction are not implicit API/transaction consent. RPC/wallet/provider secrets remain local only.
- Do not imply audit, secure behavior, outperformance, yield, availability or prize approval.

**Done means:** a current ownership map, requirement-to-test index, source/license closure and first runnable vertical slice have exact file/path identities and no unresolved rights/caller/address assumption. Ambiguity on settlement or allocation returns to program design before implementation.

## 1. Freeze the small protocol owner interface

**Objective:** introduce *types and validation only* in one owned path so contracts, tests, replay and UI use the same probability identities—not ad-hoc forecast labels.

**Files:**
- Create `src/types/EnsembleTypes.sol`
- Create `src/libraries/ForecastValidation.sol`
- Create `test/unit/ForecastValidation.t.sol`
- Create `schemas/forecast-v1.json`/JSON examples as appropriate
- Modify `docs/EVIDENCE.md` with actual outputs only
- One coordinator owns dependency/root configs; a coder does not “helpfully” alter it.

**Required exact properties:** `K=5`, ordered bin names, each q is uint256 WAD, `q >= 1000000000000` (q-min `0.000001`; use derived named constant plus checked multiplication, never a loose stringDecimal), sum exactly `10**18`, current poolID/chainID/contract/epoch/referenceGridHash/rosterHash, curator derive from authenticated `msg.sender`, 32-byte salts. Fixed two-curator demo roster; following allowed config cap C≤8 as *separate tested inputs* while the admitted current valid cohort is normalized. Store state with positive explicit starting/missing-reveal policy and audit its raw-history vs current effective-normalization distinction.

**RED tests** (one behavioral test per cycle; each focused invocation expected behavioral FAIL/root failure, not syntax missing due genuine helper typo):
1. Shared A/B fixture aggregates into exact `[0.10,0.15,0.30,0.225,0.225]`, and AGainst changed A gives `[0.10,0.125,0.35,0.20,0.225]`; B and prior weights remain unchanged. Expected actual named WAD vectors.
2. Reject wrong len, missing/extra q fields, `true`, implicit value, negatives, zero when above q_min, bad total, wrong PoolID/chain/epoch/grid/order/curator and duplicate salt/statement. Reject rather than normalizing/truncating content.
3. Ledger change from the wrong address/current-roster generator/curator is rejected before use.
7. An invalid/missing reveal remains unscored, preserves exact persistent `P_j`, and does not change weights outside the valid set. `MATH.md §4.5` defines the valid-set aggregation/update and exact 0/1/2-valid/re-entry behavior; full roster order/config locks at reveal shut.

**Command:**
```sh
forge test --match-path test/unit/ForecastValidation.t.sol -vvv
```

**GREEN:** smallest decoder/q/domain math no prototype position nor secret-salt wired into public logs. Use own code/selected encoding, confirm against `cast keccak`/the chosen test library for an independent reference from same serialized actual bytes. No ROI per agent.

**Regression/commands:**
```sh
python -m unittest tools.tests.test_math_fixture -v
forge test --match-path test/unit/ForecastValidation.t.sol -vvv
```

A case's predicate must bind all domain and value fields; fixture identity alone insufficient. Independent spec then quality reviewer on this exact scope, each finding is fix+regression or honest blocker.

## 2. Freeze valid epochs and boundary time before math actions

**Objective:** empty or adversarial epoch lifecycle cannot fabricate ownership, score or an actual position.

**Files:**
- Create `src/EnsembleEpochController.sol` or named owning module
- Create `src/libraries/CommitReveal.sol`
- Create `test/unit/EpochLifecycle.t.sol`
- Coordinate shared type definitions from Task 1 (do not redefine them)

**Contract boundary:** same phase labels `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED`. Explicit `openedAt`, `commitDeadline`, `revealDeadline`, immutable positive absolute `fixedCloseCap`, positive `observationDuration`, `activationDeadline`, `observationStartedAt`, `observationEndsAt`, `callbackGracePeriod` and `generation`. Bind cap/config/grid/epoch identity before COMMIT; require `commitDeadline<revealDeadline<fixedCloseCap`, strict `now<activationDeadline` and `now<fixedCloseCap` before application; checked `min(now+observationDuration,fixedCloseCap)>now` before ALLOCATION_APPLIED. Without implementation tests don't assume that adding durations implies desired epoch start; forecast-period vs actual capital observation must start from the actual authorized allocation/reference event under the chosen policy. Later delays and all interval cutoffs are explicit—not retroactively inherited into future price records.

**RED checks before function implementations:**
- any early/late commit/reveal/out-of-order transition or overwriting a sealed commit revert;
- reveal binds chain ID, contract, pool, epoch, curator, typeof-lengthK, q, opening grid/ref tick, roster, salt; cross-pool, revreted q/epoch/forged user/role/copy identity fails;
- no clock before first activation is counted as current scored ACTIVE history, nor does execution late create fictive waiting duration;
- same-block swap/active transition followed by close gets explicit zero legitimetly or reject zero duration without rounding "not measured" into zero seconds;
- late `endsAt`, fixed-close overrun, duplicate calls and after-close callback do not alter frozen elapsed history;
- prevent committing/editing q once reveal begins; precommit fixes score/weights/reference/hash/caps and all aggregator controls;
- repeated callback/manual close for same epoch/generation gets idempotently rejected/idempotent no-state-mutation event without extra fee;
- future roster/config change only in allowed state with supplied signed no-key mutation test; duplicate identities fail. Isolated old counterfeits must fail.

**GREEN aliases/commands:** actual selected type definitions and custom typed errors, e.g. `WrongPhase`, `ForecastDomainMismatch`, `RevealWindowClosed`, `RosterMismatch`. Avoid Greek unicode or vague “not finalize” error without fact context.

```sh
forge test --match-path test/unit/EpochLifecycle.t.sol -vvv
```

Use Foundry `vm.warp` to test numeric CRT time lines; the invented simulated future never proves a real callback. Name each executed case executed when counting tests; no current product count belongs here.

**Done:** raw q commit, reveal, phase, time-cutoff and dedupe state boundary passes including no-entry and missing-reveal handling. Required review both; only then adapter scheduling optional has a typed permitted entity to call.

## 3. Actual Uniswap v4 harness, minimal hook and one direct-core position

**Objective:** replace mock-model confidence with a real local protocol test against the selected pinned v4 protocol. This is the first true integration slice.

**Files:**
- Create `src/EnsembleHook.sol`
- Create `src/EnsembleRouter.sol`
- Create `src/libraries/DirectPositionRegistry.sol`
- Create `test/integration/V4HarnessBase.t.sol`
- Create `test/integration/DirectPositionLifecycle.t.sol`
- Create local-only fixture tokens with clear synthetic names/roles under `test/`
- Modify only owned `script/` setup where desired; no global API/remote repo writes

**Reference selection:** exact sources/pins from [docs/REPO-INTEGRATIONS.md](docs/REPO-INTEGRATIONS.md); resolve coherent core/selected OZ helpers, compiler, remappings, tests and actual low-bit flag authorization. Inspect actual locked `IHooks`, `IPoolManager`/`IUnlockCallback` signatures and `BaseHook` implementation completely. Do not trade `PoolManager` BUSL source for conceptual copying or blindly copy `V4Router.sol` with its own implementation/sample terms.

**RED path:** produce failing integration test for authorized zero/minimal range creation using actual v4 PoolManager and unlock callback; then for one controlled mint with actual fixed synthetic token balances, leftover inventory and bounded slippage.

**Required assertions:** immutable complete `PoolKey` and chainID/hook binding; only selected PoolManager/callback/state are trusted for callback; `msg.sender` router position ownership exact; core position identity includes owner, lower and upper ticks and bytes32 salt; actual position read matches actual requested bounds/liquidity; second owner/salt cannot act; direct outside liquidity changes fail if policy says guarded, otherwise explicitly segregated ordinary LP inventory which never becomes user treasury; after authorized op actual signed pool Manager deltas balance and actual ERC20 balances reconcile; expected claims and residue disclosed.

**Flags:** start with only `AFTER_SWAP_FLAG = 1<<6` established from pinned Hooks source. Test all other permission flags false; use real hook-address permission construction helper mined with source review—not a static random contract address. `_afterSwap` return selector is exact `IHooks.afterSwap.selector` + zero delta in static/minimal mode. Do not add before-Swap/protocol-fee/liquidity-custom-accounting bits to enable imaginary product features.

**Protocol-vs-unit commands:**
```sh
forge build --sizes
forge test --match-path test/integration/DirectPositionLifecycle.t.sol -vvv
```

**Exit behaviors remain proposed.** The exact pin/API must decompose `PositionReductionOut_{i,j}` from the actual `LiqBurn_i` reduction separately from `PositionFeePay_{i,j}=floor(B*AttributableFeeBefore_{i,j}/T)`, or mark the exit unsupported. Integrate both plus the separate pre-exit free-cash/collectable non-position claim leg in one bounded direct-core unlock; prove source-specific attribution, per-token-atom reconciliation, rollback and B=T settlement before claiming an exit feature. Math vectors are fixture inputs only; current helper tests cover neither exit nor PoolManager behavior. Worst-case K<=5 gas and supported claim collection are prebuild gates. No fee/HWM formula is selected; rho=0 active.

## 4. Observation path integrated with the real hook

**Objective:** state O(1) per-swap elapsed-bin accumulation cannot be replaced with keeper-supplied y or sampling-price data.

**Files:**
- Create `src/libraries/OccupancyMath.sol`
- Create `test/unit/OccupancyMath.t.sol`
- Create `test/integration/OccupancyHook.t.sol`
- Update only named hook/epoch owners; do not duplicate grid math elsewhere.

**RED: pure boundary fixture.** For asynthetic five-bin series with easy recorded durations, compute expected y and assert arithmetic. Then for real V4 protocol calls in 3, instrument actual calls/swaps at `endsAt-1`, `endsAt`, `endsAt+1`; original pre-swap bin receives elapsed time; same-block swaps duration zero but update latest tick. No-swap full epoch gives opening tick the whole measured interval. Extreme negative/boundary tick handling and top/subgrid selection use declared half-open conventions; final tail not dropped only because no later `afterSwap`. Wrong time-period source and missing source-index separate from valid `y=0`.

**Event contract:** recorded `poolId`, epoch/generation, effective old/new tick/old/new time, bounded duration, binned class and caller proof only for pool call; no arbitrary input `y`/duration coming via `hookData`. Enum role and raw events include domain before q/effect. Replay output handles missing RPC source/event logs `EVIDENCE_INCOMPLETE`, not as known zero. End-of-chain counter/ordering allocation and actual owner LP in-range time differ explicitly.

**Command:**
```sh
forge test --match-path test/unit/OccupancyMath.t.sol -vvv
forge test --match-path test/integration/OccupancyHook.t.sol -vvv
```

**Done:** actual v4 swaps prove occupancy histogram and previous/next position state usage; no score/regression claims from this alone. A synthetic sample must stay declared synthetic. Review this exact code with preceding base too; reconstructively static event wrappers not same-callback proof.

## 5. Fixed-point scoring and weights, then integer range-value fit

**Objective:** expected forecast-to-influence and target-to-ranges semantics becomes deterministic independently of future profits.

**Files:**
- Create `src/libraries/OccupancyScore.sol`
- Create `src/libraries/Influence.sol`
- Create `src/libraries/GridAllocation.sol`
- Create `test/unit/OccupancyScore.t.sol`
- Create `test/unit/Influence.t.sol`
- Create `test/unit/GridAllocation.t.sol`
- Create `test/integration/ForecastToPositions.t.sol`

**RED:** the fixture's score order and updated bounded weights must follow `A(initial)` greater than `B`, ⁰which currently only synthetic reference demonstrates; tests must use actual approximated fixed-point implementation and expected permitted precision/rounding—not fudge exact decimals. Negative score and observed mass in low-q bins, clipping domain, exact natural-log nats/reference, equality and positive prior mixing explicitly.

Test the intentional wrong `exp(+eta*loss)` fails the required higher-score/greater-weight ordering. Exercise domain boundaries where library could under/overflow, small qi(y), inappropriate reference zeroes, all weights zero, non-values with bools/overflow on JSON and one/K repeated Era stability. No non-scored identity accepted only because snapshot has label. Never create y by occupancy event at selected terminal price.

**RED allocation (planned):** implement only exact proposed v0 geometry, inward-aligned half-open five ranges, domain-separated salts and ordered position hash in [docs/ALLOCATION.md §2–4](docs/ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission). qWad_i are target weights only. Test `CProbeAtomic=10^quoteDecimals`, exact positive max LProbe_i, `L_i=floor(LProbe_i*lambdaWad*qWad_i/1e36)`, actual pinned-source amount results, net free-cash/claims/reserve inventory, finite uint128-derived lambda domain and integer maximal fit. Invalid geometry/mark/probe/positive row/token budget is ALLOCATION_INFEASIBLE with no applied state; no q mutation, merge or silent fallback. Exact source adapter and real protocol behavior are future gates.

```sh
forge test --match-path test/unit/OccupancyScore.t.sol -vvv
forge test --match-path test/unit/Influence.t.sol -vvv
forge test --match-path test/unit/GridAllocation.t.sol -vvv
forge test --match-path test/integration/ForecastToPositions.t.sol -vvv
```

**Done:** one changed forecast makes actual position values/bounds/movement under stated input while B unchanged; actual ledger matches. Raw q→target→actual differences stay visible. Out of budget says infeasible, not data scrubbed. Running pure tests doesn't prove onchain scoring/gas; complete named real protocol integration required. Collected fees / native/claims residual actual signations must reconcile before economics.

## 6. Share ledger, actual inventory and proposed user exits

**Objective:** protect two-token inventory and withdrawal rights as a distinct asset claim; never slimly masquerade as compliant ERC-4626.

**Files:**
- Create `src/EnsembleVault.sol`
- Create `src/libraries/Inventory.sol`
- Create `src/libraries/ReturnAccounting.sol`
- Create `test/unit/Inventory.t.sol`
- Create `test/unit/ReturnAccounting.t.sol`
- Create `test/integration/TwoAssetDepositRedeem.t.sol`
- Create `test/integration/FailureRecovery.t.sol`

**Future exit assertions:** use `PositionReductionOut_{i,j}` for actual reduction principal and `PositionFeePay_{i,j}=floor(B*AttributableFeeBefore_{i,j}/T)` for separately attributed current position fees. Prove both from the exact selected pinned core path and reconcile `PositionExitPay_j=Σ_i(PositionReductionOut_{i,j}+PositionFeePay_{i,j})` against token-atomic outputs. The pre-exit cash/claim leg is separate; don't count principal or in-flight fees there. Unsupported/decompositional mismatch reverts/unsupported; no current helper or implementation has run.

No `ERC4626` exposed asset /totalAssets unless future true single underlying adapter qualified. Expose **two-token** previews+deposits+actual proportionate redemption. D0 supported pairstokens excludes untested fee-on-transfer/rebasing/weird native sources with explicit fail behavior. Owner user signatures/gas/slippage/min-out as appropriate for asset transfer, never curators withdrawal access.

At accepted inception require `S0>0`, positive two-token funding, contemporaneously valid common-quote marks and identical actual/passive opening baskets; set `syntheticBenchmarkShareSupply0=S0`. Total `passiveBenchmarkNAV=passiveBasketValue` is quoteAtomic; `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share. Matched opening baskets and supply yield equal actual/benchmark opening NAV/share. Later exact token-atomic flows use valid pre-flow benchmark NAV/share with separate actual/synthetic supply changes once; TWR segmentation is not another transition. Missing/stale/nonpositive/incompatible marks or invalid inception/flow make comparator/HWM/performance/fee unavailable, never zero, and cannot mutate HWM. Benchmark-only outperformance never qualifies; `rho=0` active, no fee formula/ABI/mint/HWM advancement rule selected.

At accepted inception, require actual supply `S0>0`, positive two-token funding, valid contemporaneous common-quote marks, identical actual/passive opening baskets and `syntheticBenchmarkShareSupply0=S0`; otherwise comparator/HWM is unavailable, never zero. `passiveBenchmarkNAV=passiveBasketValue` is total quoteAtomic; `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share. The same opening basket and share count make actual and benchmark opening NAV/share equal. Later flows use exact actual token-atomic amounts and valid pre-flow benchmark NAV/share; actual and synthetic supplies are distinct and updated once per flow, not again at TWR subperiod boundaries. Missing/stale/nonpositive/incompatible marks or unknown flow leave comparator/HWM/performance/fee unavailable and cannot mutate HWM. Benchmark-only outperformance never qualifies; `rho=0` remains active. This specification selects no fee formula, ABI, mint, crystallization or HWM advancement rule.

**Fee/HWM boundary (rho=0):** the specification approves no fee formula, ABI, fee-share mint, crystallization step or HWM initialization/advancement rule. Missing/stale/nonpositive marks, invalid common inception or unknown flow make comparator/HWM/fee unavailable and do not mutate HWM. Any future nonzero-rho candidate is a separate decision with its own cash-flow, formula, rounding, idempotency, implementation, tests and independent review.


5. **Exit adversarial cases:** oracle/benchmark/callback/reveal availability does not gate technical two-token exit. Test non-active and active phases, reentrancy, duplicate/replayed requests, empty/failed position readback, exact-last-share and partial shareholder, min-out failure, missing claim attribution, cap exceedance and gas at the declared worst-case position count. All failure paths are all-errors atomic; no unsupported position is silently skipped. This path is a pre-build integration/gas gate, not tested product behavior.

```sh
forge test --match-path test/unit/Inventory.t.sol -vvv
forge test --match-path test/unit/ReturnAccounting.t.sol -vvv
forge test --match-path test/integration/TwoAssetDepositRedeem.t.sol -vvv
forge test --match-path test/integration/FailureRecovery.t.sol -vvv
```

**Future gate only:** the ROI/NAV comparison must use the exact common-inception passive basket, `S0` synthetic benchmark supply, total/per-share units, and exact-flow policy from [MATH.md §6.2](MATH.md#62-flow-aware-benchmark-shares-and-per-share-valuation). No helper or supplied suite executes this behavior today; retain it only as planned future acceptance, not as current math-helper tests or a chosen fee formula.

## 7. Observability, explicit evidence and light UI vertical slice

**Objective:** render the actual named causal chain, not a fabricated AI average APY panel.

**Files (once dependencies authorized):**
- Create `src/indexer/replay.ts` or approved same-language implementation
- Create `src/indexer/schema.ts`
- Create `services/api/optional-uniswap-lp.ts` **only after admission/driver review**
- Create `app/src/App.tsx`, `app/src/components/ForecastGrid.tsx`, `AllocationEvidence.tsx`, `OccupancyTimeline.tsx`, `ScoreEvidence.tsx`, `InventoryAccounting.tsx`, `RecoveryPanel.tsx` as file ownership assigned
- Create `app/src/fixture.ts` wired to shared oracle expectations; no duplicated numbers
- Create `tests/replay.test...` named via selected tested launcher (vitest/bun/node decided along actual SDK package)
- Create `verification/fixtures/` with actual immutable scenario serialization

**Contract:** read actual events/StateView/protocol state, classify ledger and [DESIGN.md](DESIGN.md) panels, support default two-curator shared five-bin change and markdown/evidence path. Synthetic view cannot impose `onchain` label or treat active-screen show of chart as real call. The actual frontend must expose target vs actual and q capital-value conversion distinct coherently; panel has copied pool/epoch/receipt IDs not identity names. Full source identities, bin range/allocation/owner+tick bounds/salt type visible in advanced pane.

**SDK/auxiliary role:** selected v4-SDK can compare bounds, amounts, encodings and metadata. Current inspected package says `@uniswap/v4-sdk` 2.4.7, Node>=18, component MIT; workspace `*_` package refs and Bun tests mean require actual dependency resolution/validation no simple download package presumed. No actual selected workspace integration exists yet. Apply [DEPENDENCIES](docs/DEPENDENCIES.md) and current [LP API](docs/API-INTEGRATIONS.md), not this paragraph as final current tool state. Browser signer/transports not automation authorized source. Only a true explicit user JSON review signature can permit a transaction; service actor analytics header `x-agent-info` not creator/creator auth.

**RED replay/integrity cases:** reorder/duplicate/reused A or B, wrong source poolId, expected `.5/.5` observed stale `.5068/.4931`, changed derived values without source, wrong old tick/new tick, missing calldata/duration, array length 4/6, full WAD sum deviates, y missing mapped to zero, duplicate callbacks with sequenced receipts—all must fail/delivered failure instead of reported green pass. JSON-proxy records preserve raw input/results/errors and explicit unavailable/unsettled field semantics. Reject `NaN`/Infinity and decimals as unbounded JS Number, no accidental BigInt silent truncation.

**RED app navigation (tests first with real actual service):** show initial A change 40→50, aggregate30→35; actual allocation state follows data extension; no valid input/passive fallback, bad callback/feed visible separately; none of those movement labels claim capital returned dollars. `User Actual PNL` displays raw any legitimate formula no passive-index phantom or fee-share counting.

**Commands** once selected packages/source exist, record their actual versions:
```sh
npm ci       # after review and approved lockfile; no npx install of unknown tools
npm run typecheck
npm test     # count parser required, no zero-test/pass-on-no-tests interpretation
npm run build
# Run owned local UI / launch point/listener cleanup and screenshot evidence when approved.
```

**Done:** independent worker uses fresh RPC log export, recomputes exact data, invalid fixture targets each real loader not only pure helper. Capture actual UI viewport evidence if requested and data/control sources. No UI code exists at doc-pack time. Source SDK/liquidity-planner use is optional and unneeded for first application.

## 8. External valuation adapter only after specific real testnet feed proof

**Objective:** use one external mark legitimately for declared common-quote value/reference performance; never make it occupancy truth or oracle -replay tool.

**Files:**
- Create `src/adapters/ChainlinkPriceEvidence.sol` after approved pins
- Create `test/unit/ChainlinkPriceEvidence.t.sol`
- Create `test/fork/PriceEvidenceFork.t.sol`
- Create `verification/network-evidence.schema.json` and logged actual records

**RED:** wrong feed/base/quote/chain/version/mismatched prices/network decision, <=0 answer, bad or future timestamp, bad decimals/scale overflow, stale/round inconsistent, recent price while declared sequencer unavailable/grace. Missing/stale valuation makes dependent comparator/HWM/fee unavailable and cannot mutate HWM; it never sets NAV to zero. Exit itself is mark-independent in the proposal but still has unproven source-attribution, claims, funds and K<=5 support and is not guaranteed available. Separately **explicitly** `answeredInRound` deprecation in some current Chainlink API needs version-based exact requested-round/startedAt freshness policy, not naively overwriting standards to remove fields without reading current contract target. Don't assume a writer'ISequencerUptimeFeed's interface is the consumer response the same.

**Commands when actual user-supplied local environment is explicitly approved**:
```sh
# assert exact environment variable name is set, without printing value
: "${UNICHAIN_SEPOLIA_RPC_URL:?set authorised RPC endpoint in local environment, not in repository}"
cast chain-id --rpc-url "$UNICHAIN_SEPOLIA_RPC_URL"
cast chain --rpc-url "$UNICHAIN_SEPOLIA_RPC_URL"
forge test --match-path test/fork/PriceEvidenceFork.t.sol --fork-url "$UNICHAIN_SEPOLIA_RPC_URL" -vvv
```

**Done:** exact pair/feed/proxy contract, chain ID and code selection shown; actual answer/decimals/timestamps/differences/receipts/readback of selected epoch; live target sequencer state/addresses independently checked when required. Missing mark explicit. If actual target doesn't expose specific needed mark, choose disclosed alternate or exclude optional fee/benchmark value fields; don't force source to satisfy tests. Upper bounds are application configuration; external data is not admission to treasury. Review oracles/failurepath independently.

## 9. One current Reactive adapter—or explicit manual scheduler

**Objective:** automate legitimate observable close if it is live, with transparent unknown/failure states. Binding one proxy alone is insufficient.

**Files** after gate acceptable:
- Create `src/adapters/ReactiveCompletion.sol`
- Create separately selected compilation/remapping profile for any API requiring `>=0.8.29`, or choose no import/manual date path
- Create `test/unit/ReactiveCompletion.t.sol`
- Create `test/integration/ReactiveFlow.t.sol` actual adapter/mock scope explicitly labeled
- Create `scripts/reactive-evidence.ts` when actual legitimate remote account/data access is authorized

**RED types and pending op:** full domain fixed intent `chainId`, receiving contract, RSCSubscribertopic/selector, poolID, epoch, generator, grid, expected CLOSING, action enum, `nonce/requestKey`, `chain0`/bindings; one function fixed action only. Auth handshake doesn't let arbitrary bytes or CALLDATA_SELECTOR execute. Expected code-origin event and current exact config function `requestCallbackV_1_0(config)` validated from current protocol docs/source + current chain support.

**RED status separation:** `reactive request submitted`, origin event accepted, dest callback call unknown/accepted, actual target code run, actual poolBalance/settlement states, replay no-op, late/manual race, duplicate fee, wrong chain/pool/proxy, blocked gas/fund refunds. Authentic but wrong-type event yields reject; callback receiver can't close COMMIT. No scheduled older `Callback` request status considered automatic current Omni callback; no mock as live proof. Test handler signature identity and low -level returnexactactualABI and RVM slot per current doc rather than legacy`AbstractCallback` inferred from historical projects. Thedemonstrationdoesnotclaimcallbackatomicallywithprior_swap.

**Commands:** always unit/local first; actual network only later with explicit user authority and scoped provider credential.

```sh
forge test --match-path test/unit/ReactiveCompletion.t.sol -vvv
forge test --match-path test/integration/ReactiveFlow.t.sol -vvv
# network steps require real user/account/network proof, exact current examples and a separately reviewed script
```

**Done** either (a) actual named Network origin→reactive message→destination callback `.receipt` plus real contract state/readback and proof no replay/double set or (b) selected manual/permissionless fallback with explicit status, grace and actual state transition; don't call fallback reactive automation. No need for Chainlink Automation /CRE plus all other schedulers just because they exist. Under missing library LICENSE, create own minimal interface only where interface facts/design permission are proper and legal, or omit library inheritence altogether—not copy blocked code.

## 10. Falsification, explicit nulls, independent release audit

**Objective:** publish only what a real command on specific revision proved, while maintaining rejected hypotheses and failure readouts.

**Files:** `scripts/replay-or-compare` selected launcher, `research/evaluations/` actual derived fixtures, `verification/REVIEW-....md`, `CI` workflow optional after user consent, final runbook updates.

**Experiments not yet performed:** fixed deterministic simulation on fully specified synthetic input counterfactual versus actual onchain protocol; then authorized historic accounting replay only with raw bounded records; then if possible independent N/M-steps scenario. Clearly distinguish replays from causal-counterfactual-lp PnL when swap demand is modified by post liquidity. Compare static broad LP/no-rebalance, passive grid, equal current curators and weighted stepwise curators. Equal capital/time/reference/horizons and cash-flow normalized reference. Persist negative/nullresult/rulesalwayspast outcome readings not optimizer -tuned.

**Required counterexamples:** any correct/high-score q plus LVR in excess of fees/gas produces loss; wrong q may produce profit under explicitly chosen revenues—the existing specified synthetic proofs separated not numeric claims of future economics. Tick-time alone lacks volume, competition/competing depth/vol/fee/LVR conditions. Test with/without permuted curator labels, true-plus-null forecasts, liveness edge and cost assumptions; document geometry/qmodel sensitivity static vs dynamic grid. Moving capital may add gas/slippage versus static passive. Resource quotes actual CLI fields/routes/software source variants never convert documentation status into technical score.

**Actual commands** through named, existing future tools and selected framework version, each save unmodified stdout/stderr+exit+source hashes (the current pack's tiny Python helper counts are not this future full suite):

```sh
python -m unittest discover -s tools/tests -v
forge test -vvv
# Only if corresponding installed test stack exists: npm test with its real --outputreport supported.
# Actual negative CLI/curl matrix and mis-signed responses must not be mistaken for passed security integrations.
```

Parse actual named test report for count/completeness/rollovers/skips. `exit 0` is necessary, not sufficient for semantic cases that never ran, and a following `printf PASS` invalidates no failed status. UI action/position/control executions retain actual receipts independently. Tracing past UHI /paper/readme test frequencies are transferred as architecture fitness, not as test coverage.

**Independent auditors / release manifest** cover math, inventory and exit authority, pool/callback/oraclechecks and schema/replay before expandibility. Hash exactbytes headsetreviewbounds source/mocks/flags/owner addresses. A dated UHI0 examplereportdoesnotvalidateoursolcrevision/noa sign global. Public repo/commit/push/submission deliberately separate user consent.

## 11. Required future coding work partition

| Independent bounded component | Sole files | Dependency / shared contract |
|---|---|---|
| Types & input policy | `src/types/EnsembleTypes.sol`, `ForecastValidation.sol`, shared test helpers | Canonical five-bin and WAD definitions; freeze first before worker split |
| Epoch + commit/reveal | `EnsembleEpochController.sol`, `CommitReveal.sol`, named tests | Types owner frozen; sole phase + roster mutation |
| Hook + observation | `EnsembleHook.sol`, `OccupancyMath.sol`, hook tests | Needed exact epoch selector/phase/view inference; owner types |
| Router + DirectPositionRegistry | Router/registry/V4 integration | Locks actual core dependency. No semantic ownership assumptions |
| Scoring + weight allocator | score/influence libs/tests | Epoch/y input and domain/receiver valid batch identifies q |
| Allocation | `GridAllocation.sol`, target math/fixtures | Frozen qcardinality/currentstate/v4 unit interface, never 4626 mislabeled adapter |
| Vault + inventory + flow/performance | vault/inventory/return libs/integration | Actual registry/router + scoped quote source; no callback assumptions |
| Indexer/cumulative receipts | raw import/schema/replay runner | Sole emission/capture/replay schema owner. UI consumes not mutates this schema |
| Frontend | `app/` named components | schema/API frozen; no contract parameter reinterpretation |
| Chainlink adapter | adapter/tests/evidence | owner safe noop vs unavailable independent exit path |
| Reactive completion | `src/adapters/ReactiveCompletion.sol`, separate compiler profile tests, current-origin raw evidence | Optional current API / network compatibility gate. Never synthesize authenticated callbacks from documentation; operator fallback remains explicit. |
| Uniswap API / SDK helper | `services/uniswap/`, selected app components, server-only API case tests with external transport isolated | Only after a concrete user operation is authorized; base, network, owner and permit/Signing proof. Core hook still settled directly. |
| Coordinator verification and packaging | `verification/`, `tools/`, exact generated index / zip manifest | One shared manifest owner. Parse all executed named cases, review changed bytes and regenerate inputs before final status. |

Each future worker receives authoritative [CONTRACTS](docs/CONTRACTS.md), [ALLOCATION](docs/ALLOCATION.md) and [FIXTURES](docs/FIXTURES.md), owns its listed paths exclusively and supplies focused RED → GREEN → affected integration reports. A row in this plan proves no deployment or work execution.

## 12. Holder-of-last-resort acceptance

Do not declare the product's shared allocation loop verified until the same frozen two-curator fixture and its changed vector has:

- immutable input identity and valid actual prospective commitments, admission proof and fixed grid;
- expected valid cohort / bounded weight calculation reproduced independently;
- optional actual signed authentication / API path only when selected, preserving the direct protocol owner / settlement boundary;
- one genuine target conversion to router-owned v4 positions with exact position identities, actual balances/fees/LP inventory/residuals and actual receipts;
- independently captured real measured occupancy at an epoch cutoff and clearly unavailable/gapped reporting instead of forced values;
- independently accounted actual NAV/fees/slippage/gas versus cash-flow passive reference, plus exact test on post-mint manager fee units only if fees are enabled;
- actual two-token exit which remains valid in the allowed stale-marked / lacking-callback recovery cases;
- actual UI action state where the user can distinguish intent from onchain success; no fake `userSignature`, magic recipient or recruited automation backend;
- spec-compliance review showing the intended product contract, then quality/security review of all changed product/test/source components, then reproducible coordinator-integrated receipt on final bytes.

An independent CMP/sponsor approval or live API account is needed only for those separately named selected integrations. Any unavailable component should be honestly cut or pending, not substituted with a chart. Historical form [draft](docs/SUBMISSION-FORM.md) and [entry gate](docs/ENTRY-GATE.md) govern current submission language, while the README records actual product-state, not a future version number.


