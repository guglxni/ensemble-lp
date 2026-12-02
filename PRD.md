---
document: ensemble-lp-prd
version: 0.1.0
date: 2026-11-19
state: core protocol implemented and executed on Ethereum Sepolia; see README status table
---

# EnsembleLP product requirements

## 1. The problem and a complete user-visible loop

A passive LP cannot express “I think price will spend most of the next interval here, but I am uncertain about the tails.” A curator score by itself supplies neither a useful portfolio state nor evidence that users earned more. EnsembleLP connects that missing path: several curators express uncertainty over **time spent in price regions**, and a pooled allocation changes deterministically from their information and previous calibration. Standard v4 concentrated liquidity supplies the actual pool/position mechanics.[16][17]

**One common example.** Alice starts with `[0.10, 0.20, 0.40, 0.20, 0.10]` over `far-below / below / center / above / far-above`; Bob has `[0.10, 0.10, 0.20, 0.25, 0.35]`. They each start at 50% demonstrator influence. Alice submits the one deliberate revised forecast `[0.10, 0.15, 0.50, 0.15, 0.10]`. Given unchanged Bob and valid reveals, the desired centre mass moves from 30% to 35%.

That expected arithmetic is just the beginning. The accepted product must then show the committed/revealed vectors, the actual allocation transaction, the time the pool subsequently spent in each range, and a *separate* account of assets and normalized passive comparison. A curator prediction merely agrees with a measurement; it cannot convert an LP loss into an accounting profit.

See [MATH.md](MATH.md) for the derivation and [docs/FIXTURES.md](docs/FIXTURES.md) for common values. The numeric example is synthetic, not market data.

## 2. Intended users and jobs

| Actor | User need | Enabling capability | Explicit non-assumption |
|---|---|---|---|
| LP/depositor | Get exposure to a transparent ensemble allocation and reclaim an exact claim on actual pool assets | Two-token contribution, accounting shares, proof of inventory, explicit exit | No guaranteed APY, downside protection or ERC-4626 compliance |
| Curator | Express a probabilistic path view before outcomes; earn measurable calibrated influence | Submit `q` distributions with commit/reveal, see component scores and influence provenance | No right to arbitrary pool changes, other users' assets or secret manipulation of the resolution grid |
| Strategy evaluator | Determine whether expert input adds value beyond generic rebalancing | Deterministic forecasts, richer point distributions, multiple predeclared comparators, replayable records | No statement that backtests equal production performance |
| Protocol owner | Configure bounded experiment parameters and resolve operational incidents | Allowlist and immutable/freeze-sensitive configuration | No discretionary selection of winning curator or keeper-generated replacement outcomes |
| Independent reviewer/judge | Trace an input change to the allocation/state/output with cryptographic transaction IDs | CLI-replayable evidence, ABI binding, safety fixtures, self-contained source/replay guide | No claimed sponsor award, judge rubric or winning probability |
| Relayer operator | Make a permitted scheduled transition happen | Current Reactive interface adapter; bounded retries and explicit manual fallback | No atomicity with earlier Uniswap swaps or guarantee of callback arrival |

## 3. Scope and user journeys

### 3.1 Curator forecasting loop

1. Read `poolId`, epoch identifier, current reference tick, bin boundaries, opening timestamp, commit/reveal deadlines, grid hash and immutable domain.
2. Assert five finite nonnegative values sum to exactly 100% and respect the positive minimum. A UI may normalize its own editable form, but it must display the exact normalized vector and submit only that explicit value; it must not silently change an on-chain hostile input.
3. Generate a secret random 32-byte salt locally. Store `epochs/{epoch}/local-secrets.json` under the ignored `.ensemblelp-private/` directory with 0600 permissions. No wallet private key or API token is placed in this file.
4. Calculate the canonical commitment described in [docs/CONTRACTS.md](docs/CONTRACTS.md). Check locally against the RPC/contract encoding before signing.
5. Submit once per `(poolId, epoch, curator)` during COMMIT; address uniqueness, the pool ID and opening grid are enforced. Repeated or modified commitments are rejected by default.
6. Reveal the full vector and salt after the commitment cutoff. Validate the reference tick and epoch, not only the probability bytes.
7. At reveal shut, snapshot the full-roster weights and valid set. A missing/invalid reveal gets `score=null`, leaves its stored `P_j` unchanged and does not enter scored q; valid forecasts are normalized over their stored weights only within valid set `S`, with valid-only weight updates per [MATH.md §4.5](MATH.md#45-missingness-inactivity-and-identity). If no valid q exists, create no uniform q, no applied forecast and no scored epoch. An unchanged prior position set may remain only if that whole set was explicitly fixed in immutable epoch config before COMMIT; otherwise no new position is applied. This is not a generic passive-range fallback or fit.
8. The accepted pool decision comes from deterministic bounded aggregation with a passive allocation anchor; the keeper cannot “correct” an unpopular forecast. Cohort weights/order/config lock at reveal shut; changes apply only to the next generation.

Commit/reveal is a *suspected-miner-suppression* measure, not confidentiality after reveal nor a complete information-guarantee. FHE or FHE decryption polling is not included merely to remove a coordinator dependency.[34]

### 3.2 Depositor loop

1. Display tokens, decimal bases, live epoch state, current allocation, proportional redemption expectations and failed/stale valuation indicators.
2. Contributions are permitted only in a declared entry state (`IDLE` or fully `FINALIZED`), at the actual pre-flow NAV/share. No performance fee is taken from an unvalued or interpolated estimated NAV.
3. The two accepted ERC-20 amounts and their declared approvals go to the inventory controller. A coordinator transaction leads to a hooking-compatible fixed PoolKey and associated target ranges. Pool currency ordering (`Currency0 <= Currency1`) is part of configuration.
4. Shares represent pooled accounting rights; they do not confer rights to select curated positions, change the hook address, withdraw from arbitrary epochs or directly call the PoolManager.
5. At allowed redemption, the proposed all-phase bounded direct-core path uses pre-exit `B=sharesBurned`, `T=totalSharesImmediatelyBefore`, `0<B<=T`; each of at most five ordered positions uses `LiqBurn_i=LiqBefore_i` for `B=T`, else `floor(B*LiqBefore_i/T)`. It returns actual position outputs plus a distinct per-token `floor(B*NetCashClaim_j/T)` free-cash/actually collected non-position-claim entitlement after only named same-token obligations. Exact pinned-source collection, reconciliation, rollback, last-holder settlement and planned numerical vectors are in [docs/CONTRACTS.md §7.1](docs/CONTRACTS.md#71-exit-algorithm-and-bounded-support-policy). No oracle or mark gates it; proposed, not tested/available. Optional conversion is separate.
6. The receipt contains actual token balances/deltas, position keys, event IDs, PoolManager non-delta settlement proof relevant to the unlock, fees and external valuation record. It does not print a final `USD profit` when only a synthetic oracle exists.

### 3.3 Observation and epoch close

Canonical start, interval, no-input and close rules are [MATH.md §3](MATH.md#3-bins-represent-time-occupancy-not-terminal-price) and [docs/CONTRACTS.md §3](docs/CONTRACTS.md#3-epoch-and-phase-semantics). Immutable config binds positive absolute `fixedCloseCap` before COMMIT, with positive duration and `commitDeadline<revealDeadline<fixedCloseCap`; application requires `now<activationDeadline` and `now<fixedCloseCap`, checked `min(now+observationDuration,fixedCloseCap)>now`. Reveal cutoff locks valid cohort; only successful `ALLOCATION_APPLIED` sets `observationStartedAt`, exclusive end, start tick, tx/log identity and actual set. End<=now rejects before application, with no y or tau/T. Failed/missed/infeasible/no-valid-q application means no applied-forecast/no-scored-epoch, never uniform q or fabricated y.

1. Opening captures `sqrtPriceX96`, current reference tick, grid identifiers and setup timestamp; that is not observation start. Tick-to-UI conversion is *token1 per token0* with decimal adjustment; the UI reverses it only as a labelled choice.
2. Only `ACTIVE` `afterSwap` callbacks in `[observationStartedAt, observationEndsAt)` accrue seconds to the previous tick. The positive `observationDuration` and immutable positive absolute `fixedCloseCap` are bound into config/grid/epoch identity before COMMIT; require `commitDeadline < revealDeadline < fixedCloseCap` and, before apply, strict `now < activationDeadline` and `now < fixedCloseCap`. Checked `observationEndsAt=min(now+observationDuration,fixedCloseCap)` must be `>now` before successful apply; otherwise no `ALLOCATION_APPLIED`, no origin and no scored epoch.
3. Cross-tail seconds go to declared tail buckets. Exact boundary and no-swap behavior uses half-open intervals; a valid start/end with no swaps assigns the full interval to the start/current bin.
4. Close, late callback, manual fallback and Reactive paths share the same origin checks/deadline cap and freeze the final partial interval exactly once. Same-block apply/swap/close ordering follows transaction order; same-timestamp events have zero duration.
5. Score only eligible q against valid applied-position y after cohort lock and successful allocation; never include setup/COMMIT/REVEAL/pre-apply time. Missing reveals remain unscored and retain weights per [MATH.md §4.5](MATH.md#45-missingness-inactivity-and-identity).
6. Close uses the fixed deadline plus bounded grace and records valuation availability. No callback is required by the proposed exit rule, but the exit remains unbuilt and can revert/return unsupported on exact-source, claim, funds or K<=5 gas limits; do not guarantee availability.
7. Markouts retain execution-time amounts and saved external reference identity/time; repeated maturity observations are idempotent.




V4's core unlock/flash-accounting contract settles the **earlier complete batch**, not a subsequent Reactive callback. Delays and missed callbacks cannot be waved away as a single atomic operation.[66][37]

## 4. Lifecycle and admitted actions

States are exactly `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED`. No other state alias is allowed in events, storage or evidence. Bind positive absolute `fixedCloseCap` before COMMIT and require `commitDeadline<revealDeadline<fixedCloseCap`, positive duration, and strict `now<activationDeadline` and `now<fixedCloseCap` at apply.

| From | To | Guarded action |
|---|---|---|
| IDLE | COMMIT | Snapshot config/grid/roster and deadlines including fixedCloseCap and observationDuration; no scoring origin |
| COMMIT | REVEAL | Deadline reached; accepted commitment records remain immutable |
| REVEAL | ACTIVE | Reveal cutoff locks cohort; only successful authorized feasible allocation after strict deadline/cap and positive-exclusive-end checks records `ALLOCATION_APPLIED` and observation origin |
| REVEAL | FINALIZED | No valid q / no positive valid prior mass / infeasible or missed/failed apply: no-applied-forecast/no-scored-epoch; never uniform q or scored time |
| ACTIVE | CLOSING | Observation deadline reached; flush only through the exclusive end and freeze once |
| CLOSING | FINALIZED | Complete evidence and one idempotent close, using current Reactive callback or explicit fallback |
| FINALIZED | IDLE | Final receipt persisted, fees/benchmarks applied once; deposit gate assessed afresh; exit remains independently admitted per §7 |

`afterSwap` records only while phase is `ACTIVE` and only inside `[observationStartedAt, observationEndsAt)` after successful allocation application. COMMIT/REVEAL and pre-application time are never scored. Close/manual/Reactive paths use the same origin checks and deadline cap. Active pro-rata exits are the only declared asset-changing exception; see the canonical direct-core exit algorithm in [docs/CONTRACTS.md §7.1](docs/CONTRACTS.md#71-exit-algorithm-and-bounded-support-policy).

Deposits remain blocked during allocation/measurement. The proposed direct-core pro-rata two-token exit is specified for every phase, including ACTIVE, without forecast, markout, callback, HWM or external-oracle dependency. It is not implemented or guaranteed available: unsupported/unattributable claims, insufficient funds, source/settlement mismatch or unprofiled K<=5 gas must revert/return explicit unsupported. See the canonical accounting proposal and pre-build gates in [docs/CONTRACTS.md §7.1](docs/CONTRACTS.md#71-exit-algorithm-and-bounded-support-policy).

## 5. Required external capabilities, without “full-stack” inflation

### Uniswap protocol

- `PoolManager`, `PoolKey`/`PoolId`, `modifyLiquidity`, `unlock`, one `IUnlockCallback` router, bounded deltas and settle/take are the essential position path. Use exact pinned interfaces, not an inferred command shape.[226]
- `afterSwap` occupancy observation is the only v0.1 hook. Mine the required address low bit and bind `PoolKey.hooks` to the resulting deployment; an ordinary address with a base class is not enough.[228]
- Static fee configuration is explicit. `DYNAMIC_FEE_FLAG` is not confused with a bps fee such as 3000; v0.1 does not implement fee routing by forecast.[16]
- `StateView` and the relevant core/periphery price/amount helpers are candidate code dependencies subject to compilation and licensing, not already integrated utilities.[76][231]
- ERC-6909 is recognized as an optional internal claims path only if profiling demonstrates benefit and the vault reconciles it. No token-delta compiler flag is enabled without owning its semantic conditions.[65]

### Uniswap developer platform and APIs

- Official TS SDK v4 liquidity utilities are a reference for UI/data adapters where compatible; they are not a replacement for custom hook position reconciliation or raw logs.[83][81]
- Smart Order Router/Universal Routing API is **optional** for any explicit token conversion which the user actually needs; it does not execute the ensemble's custom allocation transaction.[89][63]
- The REST liquidity endpoints can be evaluated for an explicitly unrelated auxiliary transaction only after reading exact body and response fields. The current guide distinguishes `/lp/check_approval` (checking token authorizations and, where applicable, returning an approval transaction) from `/lp/create`; checking or granting an approval does not administer a v4 position. An API `permitData` object requires owner signature/domain verification before broadcast, never a fabricated `userSignature`.[58]
- The hosted API key is a new user-acquired credential, absent at pack creation. No API HTTP integration is claimed from reading docs or running public RPC calls.
- Raw `Swap` logs and hook events are canonical for this system's audit. The official subgraph may supply a secondary index only after field/entity compatibility is actually queried; its derived freshness/supply/position fields need independent reconciliation before becoming a pricing dependency.[54][57]

### Sponsor capabilities selected by causality

- **Reactive:** scheduled legitimate close notification only. Pin the current `requestCallbackV_1_0` path; reject old callback API guesses. Repeated/lost/late messages are expected fixtures and are separate from asset settlement.
- **Chainlink:** an independently sourced valuation record for fee/accounting reference and markouts. A selected feed's actual base/quote, decimals, source and status must be read from the official address catalogue at the time of integration.[106]
- **Fhenix:** optional curator privacy after a tested threat model; no security presumed from a cofhe SDK.
- **Brevis:** possible verifiable historical/compute extension only if it supplies evidence that the local v4 receipts cannot. Zero-knowledge does not prove LP profitability.
- **Across/CCTP:** out of v0.1; one pool eschews unnecessary bridge dependency.
- **Arbitrum/Stylus target:** defer. A pause notice cannot establish available current deployment capacity.[98]

The general sponsor directory and Request for Hooks do not establish a UHI11 track, payment, admission or judge preference.[2][3]

## 6. Performance and accounting policy

The vault must expose four different results without blending them:

1. **Forecast skill:** `S(q,y) = Σ y_k ln(q_k/q0_k)` with the eligible normalized tick-time histogram `y`, including tails.
2. **Actual investment result:** flow-aware per-share NAV with actual balances, fees, gas, slippage and inventory effects; no optional score blends into it.
3. **Comparator result:** a separately named flow-matched passive benchmark basket with synthetic benchmark shares and per-share NAV, plus fixed/full-range LP measures normalized to the same capital and external flows. Its exact units/issuance/redemption rules are [MATH.md §6.2](MATH.md#62-flow-aware-benchmark-shares-and-per-share-valuation); do not multiply per-share NAV by actual vault supply or represent a benchmark as live balance/settled execution.
4. **Execution/decision result:** whether requested commitments, allocation, callbacks and withdrawals actually landed, and what they cost.

A future candidate fee requires actual NAV/share to exceed the equal-inception, exact-flow-matched passive comparator and all independently defined HWM/gates. Benchmark-only outperformance earns none. Missing/stale/incompatible marks or invalid inception make comparator and profit/fee calculations unavailable, never zero. `ρ = 0` is the active base. A change in forecast influence alone does not trigger a fee; a positive lead over HODL is not automatically risk-adjusted alpha.

At one accepted inception, set actual opening share supply `S0>0` only alongside positive two-token funding and contemporaneously valid common-quote marks; the actual opening asset basket must equal the passive benchmark's two-token opening basket, with `syntheticBenchmarkShareSupply0=S0`. Otherwise comparator and HWM are unavailable, never zero. `passiveBenchmarkNAV=passiveBasketValue` is total quoteAtomic; `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic benchmark share. The matched basket and share count make opening actual/benchmark NAV/share equal. Later exact token-atomic flows update actual and synthetic supply separately, once against valid pre-flow benchmark NAV/share; TWR subperiods do not duplicate supply transitions. Missing/stale/nonpositive/incompatible marks or invalid inception/flow leave comparator, HWM, performance and fee unavailable and cannot mutate HWM. Benchmark-only outperformance never qualifies. `rho=0` active; no nonzero-rho fee formula, ABI, mint, crystallization or HWM transition is selected. These are proposed semantics, not executed outcomes.

**Experiments required, all unfilled:** compare fixed wide, full-range, equal-weight ensemble and volatility/cost-aware allocation over equal time, capital and data; include fees, gas, price/inventory impact, automation failure and a registered forecaster-permutation null. An accuracy change cannot be presented as an economic win.

## 7. Acceptance scenarios

A scenario counts as passed only when the named behavior ran, and its evidence is read back. Coverage percentages count only declared scenarios. The numbered named behaviors are:

- **MVP-01 deterministic input/output:** two valid commitments and reveals expose the exact shared q combination; no more than the configured curator/bin caps are exercised.
- **MVP-02 ownership coupled to allocation:** after locked valid reveal and successful allocation application, an authorized router replacement of the canonical fixture matches the intended centre-range step and balances total deltas. Both expected positions and actual balances are checked. Observation starts only from that `ALLOCATION_APPLIED` transaction.
- **MVP-03 timing fidelity:** setup/commit/reveal time and all pre-apply seconds never enter `y`; only the successful `ALLOCATION_APPLIED`-origin ACTIVE interval accrues. Path spans several ticks and tails; previous bucket gets each elapsed interval and there are no double counted or lost seconds. No-swaps with valid start/end ticks receives the complete horizon in its current bin.
- **MVP-04 replay and wrong domain:** bad salt, malformed vector, insufficient/residual mass, duplicate curator/reveal, wrong reference tick, chain/pool or selector is rejected; missing reveals preserve stored weights and exact valid-only policy, per [MATH.md §4.5](MATH.md#45-missingness-inactivity-and-identity).
- **MVP-05 settlement:** every positive PoolManager currency delta is accounted; unauthorized withdrawals fail; fee/principal attribution matches actual owner. Any exit min-out, position, settlement or transfer failure rolls back shares, positions and ledger together.
- **MVP-06 truthful fallback:** omitted Reactive event, wrong sender, duplicate callback, wrong epoch and late manual close alter only their intended admitted state. Never fabricate a source observation from a close payload.
- **MVP-07 economics:** a NAV change with constant shares behaves as priced inventory; supply-only changes with same pre-event condition do not invent manager excess. Fee crystallization repeated twice stays once.
- **MVP-08 proposed exit acceptance (unbuilt):** stale/out-of-round valuation, inactive oracle, negative markout or sequencer not-ready do not gate the proposed all-phase technical path, but no exit availability is claimed. Future tests must prove exact selected-pin PoolManager reduction/collection, attributable amounts, liability/dust reconciliation and remaining ledger state; unsupported claims/funds/gas fail atomically.
- **MVP-09 evidence UI:** loading, uncommitted, committed, revealed, active, unavailable, callback-pending and manually recovered have distinct visible states. No interpretive prose claims profit that raw balances do not establish.
- **MVP-10 reproducibility:** a fresh checkout obtains the exact pins, executes the declared tests, reproduces named local behaviors and regenerates the same displayed fixture. Empty test discovery is a failure.

Detailed failure cases are in [SECURITY.md](SECURITY.md), [TESTING.md](TESTING.md), [REQUIREMENTS.md](REQUIREMENTS.md), and [PLAN.md](PLAN.md). None is claimed to have run here.

## 8. Defer and reject rules

No dynamic fees/UniswapX/position subgraph/subscriptions/privacy/cross-chain extension is added unless it creates a testable user action or a new independently verified capability. “Uses the complete Uniswap stack” means the options are surveyed and chosen intentionally, not that every option makes the product better. If the forecaster-to-shared-liquidity link fails, additional sponsor logos do not rescue the concept.

Observe updates/limitations first in [docs/EVIDENCE.md](docs/EVIDENCE.md) and [docs/ENTRY-GATE.md](docs/ENTRY-GATE.md). No initial idea-form submission, Project ID, prize schedule or continued eligibility has been confirmed.

## Sources

[2] https://atriumacademy.notion.site/atrium-academy-request-for-hooks — Request for Hooks
[3] https://atrium.academy/sponsors — UHI Sponsor Information
[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[17] https://developers.uniswap.org/docs/protocols/v4/concepts/architecture
    > "Uniswap v4 inherits all of the capital efficiency gains of Uniswap v3, but provides flexibility via *hooks* and gas optimizations across the entire lifecycle."
[34] https://cofhe-docs.fhenix.zone/cofhe/get-started/introduction/compatibility
[37] https://dev.reactive.network/origins-and-destinations
[54] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/entities
[57] https://developers.uniswap.org/docs/ecosystem/subgraphs/overview
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[63] https://developers.uniswap.org/docs/protocols/universal-router/overview
    > "The `UniversalRouter` is an ETH and ERC20 swap router that aggregates trades across Uniswap v2, v3, and v4. It is unowned and non-upgradeable."
[65] https://developers.uniswap.org/docs/protocols/v4/concepts/erc-6909
    > "minting and burning ERC-6909 tokens are more gas-efficient"
[66] https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting
    > "After returning execution context back to `PoolManager`, the core contract checks that balances are resolved - nothing is owed to or from the `PoolManager`."
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[81] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/position-fetching
[83] https://developers.uniswap.org/docs/sdks/v4/overview
[89] https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide
[98] https://docs.arbitrum.io/notices/stylus-activation-pause-notice
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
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
[231] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
