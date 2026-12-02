---
document: ensemble-lp-shared-contracts
version: 0.1.0
state: intended future interfaces; no Solidity source built or compiled
---

# Shared contracts, schema and semantics

This is the producer/consumer contract authority for future implementation. It does not instantiate a contract, authorize a transaction or assert third-party API compatibility. Declare shared types in one owned library/package only; consume them in tests, UI, hooks and replay rather than redeclaring conflicting numeric/textual fields.

Repository and compiler choices are future verified inputs from [REPO-INTEGRATIONS.md](REPO-INTEGRATIONS.md). Any interface drift must reconcile this document, [../PRD.md](../PRD.md), [../MATH.md](../MATH.md), [DEMO.md](DEMO.md), tests and UI in one reviewed change.

## 1. Common fixture

The same synthetic fixture is shared across product, math, contracts, test and demo:

```json
{
  "schema_version": 1,
  "bins": ["far-below", "below", "center", "above", "far-above"],
  "q_A_initial": ["0.10", "0.20", "0.40", "0.20", "0.10"],
  "q_A_deliberate_change": ["0.10", "0.15", "0.50", "0.15", "0.10"],
  "q_B": ["0.10", "0.10", "0.20", "0.25", "0.35"],
  "prior_weights": ["0.50", "0.50"],
  "kind": "synthetic fixture; not a market observation, deployed transaction or profitability evidence"
}
```

The full machine-readable figure is [../research/integrator/math-fixture.json](../research/integrator/math-fixture.json). It additionally records derived distributions and numerical examples. It is not an ABI schema, not a Solidity test artifact yet, and not a commitment already mined onchain. `K = 5` throughout. The demonstrator uses two valid forecast identities with equal prior influence; no historical forecasting performance is alleged.

One deliberate change is **the curator forecast object replacement** above: Alice is the only changed identity, changing her centre forecast by +0.10 and moving 0.05 from each of her two neighbouring bins; Bob is unchanged. With 50/50 weight and exact arithmetic, the ensemble changes `[0.10, 0.15, 0.30, 0.225, 0.225] → [0.10, 0.125, 0.35, 0.20, 0.225]`. Fees/assets/returns are not numerically assumed.

| Symbol / field | Type and unit | Meaning |
|---|---|---|
| `WAD` | `1e18` dimensionless scale | Probabilities and weights |
| `NAT_WAD` | signed WAD-scaled nats | Natural-log score, not yield |
| `SECONDS` | uint64 seconds | Occupancy time; unset never means zero |
| `tick` / `tickSpacing` | pinned v4 int24 | Raw token1/token0 tick direction, before decimal/UI adjustment |
| `currency0`, `currency1` | PoolKey currencies | Core ordering, not display/USD ordering |
| `positionKey` | router owner + tick bounds + bytes32 salt | Direct-core identity; fees require exact owner/key attribution[230] |
| `poolId`, `epoch`, `gridHash`, `rosterHash` | protocol IDs and canonical bytes32 snapshots | Bind the selected pool, epoch, grid and full ordered roster |
| `qWad` | five uint256 values summing WAD | Occupancy forecast including tails |
| `txHash`, `blockNumber`, `logIndex` | exact RPC identity/order | Receipt identity, not a display assertion |
| `ALLOCATION_APPLIED` | successful authorized router/PoolManager state transition | Binds actual active position set and application transaction/log; failed apply creates no observation start |
| `observationStartedAt`, `startingTick` | timestamp/tick initialized on apply | Observation origin, never COMMIT/REVEAL `openedAt` |
| `passiveBenchmarkShares` | dimensionless synthetic share count | Separate from actual vault shares; at inception equals positive actual opening share supply `S0` under identical opening baskets |
| `passiveBenchmarkNAV` | total common-quote atomic units | Exactly `passiveBasketValue`; never divided by shares |
| `passiveBenchmarkNAVPerShare` | common-quote atomic units per synthetic benchmark share | `floor(passiveBenchmarkNAV / passiveBenchmarkShares)`; at accepted inception `passiveBenchmarkShares=S0` and equals actual opening NAV/share |
| `syntheticBenchmarkShareSupply0` | synthetic benchmark shares at accepted inception | Exactly actual opening supply `S0`; distinct from actual vault supply thereafter |
| `BalanceDelta=(d0,d1)` | signed pool-perspective amounts | Positive pays/sends, negative receives; markout at later marks is received-value less paid-value, diagnostic only |

The volume/asset conversion domain is **not** the q domain. A distribution over future tick occupancy is neither a claim on LP fees nor an asset distribution. Exact normalisation, not fuzzy wire inspection, is required:

```text
sum(q_A_initial) = sum(q_A_deliberate_change) = sum(q_B) = 1
q_min = 0.000001 (declared D0 parameter, value as a non-zero vector lane)
K = 5
initial demonstrator weights: w_A = w_B = 0.5
```

### Forecast commitment

Use EIP-155-like chain separation in the explicit ABI payload; do not let a constructor/deployment ID imply chain separation if the payload excludes it. The function is normally `keccak256` so the chosen Solidity encoder and other language implementations can be differentially tested:

```text
FORECAST_DOMAIN = keccak256("ENSEMBLELP_OCCUPANCY_V1")
commitment = keccak256(
    abi.encode(
        FORECAST_DOMAIN,
        block.chainid,
        address(this),
        poolId,
        epoch,
        openingReferenceTick,
        gridHash,
        rosterHash,
        curator,
        qWad,
        salt
    )
)
```

- `salt` is 32 bytes of secure-RNG output created only when processing a forecast.
- `curator = msg.sender` at commit; a hidden owner field does not let an entry be replayed through a second identity.
- Identity includes the exact five-member roster order; reordered names or changed reference tick are different commitments.
- Public reveal calldata remains onchain; not logging salt does not create permanent secrecy.
- Shared log/event processing should redact UI private salt files while preserving public receipt data.
- A valid signature or commitment shows who submitted the bytes; it does not affirm their forecast quality or absence of self trading.

### Position and execution boundary

Only the planned router may call `unlock`; the selector and intended PoolKey are hardcoded/fixed by deployment. The external originator of `unlock` must `ONLY_HOOK` for aggregate allocation or `ONLY_VAULT` for ordinary allowed deposit/withdrawal bookkeeping. The callback returned from PoolManager must `ONLY_POOL_MANAGER`, and must verify the callback state and an explicit pending operation created by the permitted originating call. A museum of `IUnlockCallback` code is not authorization by itself.[163]

The batch natively consists of narrowly ordered operations. Do not provide arbitrary `(target, bytes, msg.value)[]` dispatch to a curator, hook subscriber or generic keeper. No oracle signature function may overwrite curated ranges or tick occupancy.

Conceptual interface only:

```solidity
struct PlannedPosition {
    bytes32 salt;
    int24 lower;
    int24 upper;
    uint128 liquidity;
}

struct Operation {
    PoolId poolId;
    uint64 epoch;
    bytes32 gridHash;
    bytes32 expectedPolicyDigest;
    PlannedPosition[] positions;
    uint256 minimumToken0Out;
    uint256 minimumToken1Out;
}
```

Limits: `positions.length <= K = 5`, curator snapshot `C <= 8` and exactly `2` used by the default demo. These are conservative design caps, **not measured gas ceilings or safety thresholds**. Gas and stack/design feasibility must be measured; if any cap is exceeded, refuse expansion rather than silently truncate source vectors.

## 3. Epoch and phase semantics

Exact labels: `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED`.

```solidity
struct EpochConfig {
    uint64 commitDuration;
    uint64 revealDuration;
    uint64 observationDuration;       // must be > 0
    uint64 fixedCloseCap;             // absolute positive timestamp, immutable/bound before COMMIT
    uint64 callbackGracePeriod;
    int24 tickSpacing;
    int24 centralHalfWidth;
    uint256 passiveAnchorWad;
    uint16 tickSecondsPackingSafety;
}

struct EpochState {
    Phase phase;
    uint64 epoch;
    int24 openingReferenceTick;
    uint64 openedAt;                 // setup/commit clock only; never an observation origin
    uint64 commitDeadline;
    uint64 revealDeadline;
    uint64 activationDeadline;        // fixed before COMMIT; bounds delayed application
    uint64 fixedCloseCap;             // positive absolute timestamp copied from immutable EpochConfig
    uint64 observationStartedAt;      // set only after successful ALLOCATION_APPLIED
    int24 startingTick;               // pool tick read in the applying transaction
    bytes32 allocationTxHash;
    uint64 allocationLogIndex;
    bytes32 activePositionSetHash;    // actual router-owned set at activation
    uint64 observationEndsAt;         // exclusive min(start+duration,fixedCloseCap)
    bytes32 gridHash;
    bytes32 rosterHash;
    bytes32 allocationHash;
    uint64 lastObservedAt;
    int24 lastTick;
    uint64 observationSwapCount;
    uint64[5] elapsedSeconds;
}
```

`passiveAnchorWad` is an optional explicit passive portion only when fixed in opening configuration; `0` means no weighted passive anchor. A missing/infeasible forecast does not imply a fallback position: only the exact prior whole position set explicitly fixed before COMMIT may remain unchanged, otherwise no application occurs.

Opening captures immutable snapshot identities and start tick/time, then only the valid order below changes phase. Ending/admission semantics:

- `IDLE -> COMMIT` performs epoch/grid/roster setup first: snapshot opening tick, `openedAt`, fixed commit/reveal/activation deadlines, positive `observationDuration`, immutable positive absolute `fixedCloseCap`, grid and roster hashes. Require `commitDeadline < revealDeadline < fixedCloseCap`; bind config, grid and epoch identities to the cap. The cap and all epoch config are immutable through the epoch. `openedAt` is setup metadata, never the observation origin.
- `COMMIT -> REVEAL` is allowed at or after the fixed `commitDeadline`. Commitments are immutable; no repeated overwrite.
- `REVEAL` locks the full snapshotted roster and valid reveal set at `revealDeadline`. Aggregate only valid q under [MATH.md §4.4–4.5](../MATH.md#45-missingness-inactivity-and-identity) weights. No valid `q`, zero valid weight, infeasible geometry/marks/probe/fit, or late/failed application means no applied forecast/no scored epoch; do not fabricate uniform q, `y`, score or duration. An unchanged prior whole position set is permitted only if explicitly fixed in immutable config before COMMIT; otherwise apply no position.
- A valid feasible operation may enter `ACTIVE` only through a successful authorized PoolManager/router apply. Before any application call require strictly `now < activationDeadline` and `now < fixedCloseCap`; checked `now + observationDuration` must not overflow and `observationEndsAt = min(now + observationDuration, fixedCloseCap)` must satisfy `observationEndsAt > now`. Reject a failed guard before successful application as no-applied-forecast/no-scored-epoch. Only after the bounded position operation succeeds record `ALLOCATION_APPLIED`, `observationStartedAt=now`, exclusive `observationEndsAt`, `startingTick`, transaction/log identity and hash of the actual active router-owned position set. Any later failure is atomic: no ACTIVE phase or observation origin. If same-timestamp callback follows apply it accrues zero. No-valid input may preserve prior/passive positions, not create an applied-forecast epoch.
- `ACTIVE -> CLOSING` at the exclusive `observationEndsAt=min(observationStartedAt+observationDuration,fixedCloseCap)` computed with checked addition. Since apply required positive duration and `now<fixedCloseCap`, require `observationEndsAt>observationStartedAt`; otherwise reject before `ALLOCATION_APPLIED` and never evaluate `tau/T`. A close flushes only to this end once; all close paths share the same immutable cap, phase/origin checks and current tick source.
- `CLOSING -> FINALIZED` is exactly once after an admitted callback or manual/permissionless fallback meeting grace rules. Unavailable marks/outstanding maturity fields are explicit; callback receipt without successful state application is insufficient.
- `FINALIZED -> IDLE` prepares the next epoch with role/config constraints. Deposits/redemptions outside declared terminal states are not permitted merely because application state UI looks “done.”

Deposits remain bounded to IDLE or FINALIZED; the proposed pro-rata exit is specified for every declared phase under [§7.1](#71-exit-algorithm-and-bounded-support-policy), but actual availability is not guaranteed and unsupported claims, source mismatch, insufficient funds or unprofiled K<=5 gas may revert/return unsupported.

State must be validated before external calls. All code-paths emitting `Finalized` require the exact poolID, epoch, current phase, `activeReceiptGeneration`, one time only. No curative timestamp may overwrite source observations.

## 4. Tick-time observation contract

`_afterSwap` may receive `sender`, `SwapParams`, `delta`, `hookData`, but only the hook callback's v4 `key`, pool ID, tick/time access and authenticated pool Manager sender are trusted for point-state. `hookData` is never selling a y or a curator weight. The function returns the expected selector and a delta of zero in this minimal mode, subject to compiling the exact pinned `BaseHook` interface. A self-built `IUnlockCallback` only for liquidity mutation does not turn that hook into a v4 `IHooks` callback.[16]

The allocation authority in [docs/ALLOCATION.md §2](ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission) defines the shared exact geometry. `floorToSpacing` uses mathematical floor for negative ticks; the tails align inward as `ceilToSpacing(TickMath.MIN_TICK,s)` and `floorToSpacing(TickMath.MAX_TICK,s)`. All five positions must be valid nonempty `[lower,upper)` intervals, aligned to s and within protocol TickMath limits; interior endpoints remain exactly `ref±h` and `ref±3h`. No outward clamp, reclamp, merge or hidden reassignment is allowed. Invalid geometry means no applied allocation. See §2 for the exact ranges and identity/salt rule.

Algorithm for the only scored occupancy path:

```text
# Setup in IDLE -> COMMIT; none of these are observation clocks.
require(observationDuration > 0 && fixedCloseCap > 0)
require(commitDeadline < revealDeadline && revealDeadline < fixedCloseCap)
# fixedCloseCap and all config/grid/epoch identity are immutable before COMMIT
observationStartedAt = null
observationEndsAt = null
startingTick = unavailable

# At reveal shut, lock exact roster/config and valid set S.
# No eligible S, infeasible allocation, or failed/late apply => no scored epoch.
# Before PoolManager/router applies positions:
now = checkedTimestamp(block.timestamp)
require(phase == REVEAL && validCohortLocked)
require(now < activationDeadline && now < fixedCloseCap)
endCandidate = checkedAdd(now, observationDuration)
endCandidate = min(endCandidate, fixedCloseCap)
require(endCandidate > now)
# On successful authorized router/PoolManager application only:
require(allocationBatchSucceeded)
observationStartedAt = now
observationEndsAt = endCandidate
startingTick = actualPoolTickAfterApplication
allocationTxHash/logIndex = actual successful apply identity
activePositionSetHash = hash(actual ordered router-owned position set)
lastObservedAt = observationStartedAt
lastTick = startingTick
phase = ACTIVE

# afterSwap; all close/manual/Reactive paths invoke the same bounded flush.
require(phase == ACTIVE && observationStartedAt is initialized)
effectiveNow = min(block.timestamp, observationEndsAt)
require(effectiveNow >= lastObservedAt)
if lastObservedAt < observationEndsAt:
    elapsed = effectiveNow - lastObservedAt
    elapsedSeconds[bin(lastTick)] += elapsed
    lastObservedAt = effectiveNow
if callback is afterSwap and block.timestamp < observationEndsAt:
    lastTick = protocolObservedCurrentTick
# At/after end, do not advance lastTick for this frozen epoch.
# Closing flushes the remaining partial interval once and freezes the total.
```

Do not encode an uninitialized timestamp as zero. `afterSwap` in COMMIT/REVEAL, before successful apply, outside `[observationStartedAt, observationEndsAt)`, after close, or after the deadline is rejected/no-op without any elapsed score. A swap at activation's same timestamp accrues zero and updates subsequent tick under transaction order. If no swaps happen, close flushes the whole valid interval from `startingTick`; this is a valid observation when both endpoint ticks/times exist. A gap in source observation evidence is `OBSERVATION_INCOMPLETE`, not backfilled. Any premarket forecast-quality experiment is separate and cannot assert applied-position economics. Application and each router settlement batch are atomic within one transaction; callback/swap/close transactions are not mutually atomic, and their chain order determines the state for the next interval. Transition to ACTIVE and `ALLOCATION_APPLIED` exists only after successful application and receipt identity; failed application leaves no observation start. Exact boundary rules remain half-open; tails are explicit fields.

## 5. Forecast input, weight and allocation protocol

Inputs and outcomes share no implicit source:

```solidity
struct Forecast {
    bytes32 commitment;
    uint256[5] qWad;
    bool revealed;
    bool valid;
    bool scored;
}

struct PolicyRecord {
    uint256[5] aggregateQWad;
    bytes32 gridHash;
    bytes32 rosterHash;
    bytes32 predictorScoreSetHash;
    bytes32 allocationHash;
    AggregateReason reason;
}
```

At reveal shut, if q is eligible but geometry, marks, probe, source amounts/claims or net token inventory cannot satisfy the proposed fit, return `ALLOCATION_INFEASIBLE`; preserve q unchanged and create no `ALLOCATION_APPLIED`, observation origin or scored epoch. Never shrink, merge, zero or reshape q. Never activate new/fallback positions from unresolved q. Only the exact prior whole position set explicitly fixed in immutable config before COMMIT may remain unchanged; otherwise apply nothing.

- At accepted open, authoritative curator order and cap are snapshotted. No network governance registrar can change mid-epoch roster, grid, bounds or score parameters used by a committed vector.
**Persistent-roster missingness policy** is canonical in [MATH.md §4.5](../MATH.md#45-missingness-inactivity-and-identity). Full-roster positive weights are committed at COMMIT and locked at reveal shut. Missing members have null score and unchanged stored weight; allocation normalizes only valid `q` using their current stored weights. Valid-member updates use the separate `B_i`, `W_S` formula; invalid/missing members are unchanged and the full roster stays sum one. Zero valid q is no eligible applied forecast/scored epoch. Cohort/config changes only take effect next generation. Reference implementation enhancements for 0/1/2 valid, consecutive missing and re-entry are future work, not current helper behavior.


- An intentional `passiveAnchorWad` position anchor, if nonzero, is fixed for the entire experiment and shown separately from probability floor and reference distribution.
- A planned allocation hash covers `PoolKey` identity, PoolId, ordered planned positions, amounts/ratios, approved limits and input digests. Some fees/costs only become known on execution and must be included in the resulting receipt, not silently omitted.

When invalid or missing q prevents application, preserve only the prior whole position set frozen in immutable config before COMMIT; otherwise leave no new position. Do not label it `PASSIVE_FALLBACK`. Any optional exit remains unbuilt and subject to the exact source and support gates in CONTRACTS §7.1.

### Observation activation and time fields

Opening snapshots config, exact grid and roster plus commit/reveal/activation deadlines and cap. `fixedCloseCap` is a positive absolute timestamp immutable and identity-bound before COMMIT; require `commitDeadline < revealDeadline < fixedCloseCap` and `observationDuration>0`. Before apply require strictly `now < activationDeadline` and `now < fixedCloseCap`; checked `end=min(now+observationDuration,fixedCloseCap)` must be `>now` before successful application. Else reject before `ALLOCATION_APPLIED`, leave origin unset and create no scored epoch. This does not alter any redemption claim or claim availability. Setup, COMMIT and REVEAL time are excluded; only successful post-reveal application starts ACTIVE observation.

## 6. Benchmark, valuation and HWM semantics

The actual inventory ledger and synthetic benchmark are separate. The actual portfolio contains measured token balances, actual router-owned positions and attributable claims, less explicit liabilities/reserves at one accounting boundary. A benchmark is not a spendable token balance, share entitlement or exit asset.

```text
passiveBenchmarkNAV = passiveBasketValue
  units: total common-quote atomic units
passiveBenchmarkNAVPerShare = floor(passiveBenchmarkNAV / passiveBenchmarkShares)
  units: common-quote atomic units per synthetic benchmark share
```

`passiveBasketValue` is the sum of independently converted token0/token1 basket amounts in quoteAtomic using the same valid contemporaneous common marks. Do not divide it twice or multiply a per-share value by actual supply. At one accepted inception require actual supply `S0>0`, positive funding in both token atomic units, valid common marks and identical actual/passive opening baskets. Set `syntheticBenchmarkShareSupply0=S0`; the initial actual and benchmark NAV/share are then equal. If funding, supply, mark identity or accepted inception is missing/invalid, benchmark/HWM/performance are unavailable, never zero.

Later exact token-atomic flows use the valid pre-flow benchmark NAV/share. Update actual vault shares and synthetic benchmark shares independently and once per flow; a TWR subperiod boundary does not issue or burn shares again. If a two-token withdrawal composition cannot be represented under the selected flow policy and rounding, comparator state becomes unavailable rather than approximated. Keep actual holdings, liabilities, actual shares, synthetic shares, total benchmark NAV and benchmark NAV/share as distinct fields.

Only fail-closed HWM availability semantics are stated: an HWM must be tied to the common accepted inception and exact flow/mark version. Missing, stale, nonpositive or incompatible marks, invalid inception or unknown flow leave comparator/HWM/performance/fee unavailable and cannot mutate HWM. Benchmark-only outperformance never qualifies. `rho=0` is the active base. No fee formula, ABI, fee mint, crystallization or HWM advancement rule is selected; a future nonzero-rho policy requires separate approval, implementation, tests and independent security review. These are proposed rules and planned vectors, not executed accounting behavior.

## 7. Economics and share contract

This is a two-token plus direct-core-position claim, not ERC-4626. The actual vault ledger and benchmark reference fields are distinct; total benchmark NAV and NAV/share have the units in §6.

### 7.1 Exit algorithm and bounded support policy

The selected v0.1 exit is proposed for all phases but is not implemented, integration-tested, gas-proven or guaranteed available. It does not require an oracle, score, forecast, benchmark, Reactive callback or operator close. Direct router-owned core positions are mandatory; no PositionManager/NFT or ERC-4626 alternative is selected. Exact selected pin/API source and behavior remain integration proof obligations.

At the atomic pre-exit snapshot define `B=sharesBurned`, `T=totalSharesImmediatelyBefore`, require `0<B<=T`, and enumerate only the authoritative ledger's actual router-owned positions in deterministic `(poolId,lower,upper,salt)` order, `K<=5`. For each position `i`, use `LiqBurn_i=LiqBefore_i` if `B=T`, otherwise `floor(B*LiqBefore_i/T)`. In token `j` atomic units, independently identify (a) actual reduction-only principal `PositionReductionOut_{i,j}` from the exact selected pinned `IPoolManager.modifyLiquidity` path, and (b) actual, source-attributable, collectible pre-exit position fee claim `AttributableFeeBefore_{i,j}` and its redemption `PositionFeePay_{i,j}=floor(B*AttributableFeeBefore_{i,j}/T)`. Define `PositionExitPay_j=Σ_i(PositionReductionOut_{i,j}+PositionFeePay_{i,j})`. The pinned source must prove the reduction-vs-fee decomposition and owner/key attribution; no ABI or API is invented or spliced from a different periphery example. If the pin cannot identify, collect and reconcile those legs exactly, atomic revert/unsupported.

Separately, for each token `j`, compute `NetCashClaim_j=preExitFreeCash_j+actuallyCollectedNonPositionClaim_j-namedObligations_j`, where obligations/reserves/settlement liabilities are explicitly enumerated, supported claims are already attributable and actually collected by the trusted router in the same transaction, and all amounts are in token-j atomic units. Then `CashClaimPay_j=floor(B*NetCashClaim_j/T)`. Pay both `PositionExitPay_j` and `CashClaimPay_j` in the same bounded unlock. Previously collected fees are pre-exit free cash once; in-flight current position fee collection and position principal are excluded from this cash leg. Excess collected position fee above `PositionFeePay` remains backing for nonredeemed holders and is not another transfer leg. Reconcile measured free cash before/after, position reductions, fee/nonposition claims, liabilities, transfers and authoritative ledger. Floor residues remain with nonredeemed holders. Any missing/uncallable claim, excess/unprofiled K gas, mismatched attribution, insufficient funds or failed settlement/transfer reverts the whole operation; no silent omission or future-share funding. Request binding, share burn/supply deduction and ledger update occur once only on successful atomic completion; reverted operations roll back with no double-spend. Minimum outputs, if requested, are per-token atomic lower bounds on combined actual transfer, not common-quote marks.

Planned arithmetic vectors only (not transactions): (1) T=100 shares; 1,000 token0 free-cash atoms; no positions or claims; B=50 pays 500 token0 cash atoms. (2) Same token, 1,000 pre-exit cash plus a position with exact B=50 reduction output of 500 token0 atoms: total payout is 500 cash + 500 `PositionExitPay` = 1,000 atoms. (3) Two tokens, T=100, B=25: token0 pre-exit free cash 1,000 + supported actually collected non-position claim 100 - named liability 100 = net 1,000; pay 250 token0 atoms. Token1 free cash 600 - named liability 100 = net 500; pay 125 token1 atoms. All values are atomic units and use floor. Unsupported/uncollectable claim, mismatch, insufficient payout funds, and unsettled last-holder residual are planned revert/unsupported cases.

When `B=T`, all positions must be fully removed and collected, all supported enumeratable claims/residual assets resolved, and all named obligations settled before shares may reach zero. Any omitted/unidentifiable/unsettled router-owned position, free-cash claim or liability means revert/unsupported, never claim an asset was “burned to zero.” Actual residual position/ledger state is written only after successful exit. This proposed path has no user-availability guarantee until exact pin/API attribution/settlement tests and worst-case K<=5 gas/stack profile pass before user funds.

### 7.2 Callback and phase transition atomicity


The authorized PoolManager unlock batch is atomic inside one transaction: either all intended reductions/collections/settle/take and the matching state acknowledgement succeed, or none does. A later Reactive callback, close request, or manual action is a distinct transaction, not atomic with earlier swaps or with each other. The transition to `ACTIVE` is committed only after the actual authorized allocation batch succeeds and records its receipt identity; a failed batch leaves no observation start or active receipt. Each afterSwap observes only when phase is `ACTIVE`, `observationStartedAt` is initialized, and the effective time lies in `[observationStartedAt, observationEndsAt)`. Close flushes the final partial interval once to the exclusive end; later/duplicate callbacks and manual close use the same origin, phase, deadline and idempotency checks. Never replace unset timestamps with zero or count time in `COMMIT`/`REVEAL`.


|---|---|
| `actualNav` | Token inventory and actual owned-position share valued under one captured common-quote/time mark before changes |
| `navPerShare` | `actualNav / totalShares` in a declared safe scale or `null` if no current admitted valuation exists |




```text
# Canonical benchmark, fee boundary and exit semantics are specified in MATH.md §6.2/§6.4/§6.5 and CONTRACTS.md §7.1. Do not duplicate fee/exit formulas here.



## 8. Reactive adapter contract (current API gate)

The actual selected library remnants are different from old UHI code. The current Omni-compatible candidate documentation examined by the reuse workstream carries `requestCallbackV_1_0(config)` and a four-field configuration with `chainId`, `recipient`, `gasLimit`, and `payload`; using `requestCallbackV_1_0` is a named future compilation test, not a used integration here.[7]

Own typed public intent:

```text
CompleteEpoch {
    version = "ENSEMBLELP_COMPLETION_V1"
    chainId = 1301
    recipient = designated ReactiveAdapter
    poolId = immutable key.id
    epoch = specific uint64
    expectedGridHash = committed opening grid
    expectedState = CLOSING
    nonce/requestKey = derived from source receipt + step identity
    permittedAction = FIRST_MATURITY_ONLY or CLOSE
}
```

The actual ABI and caller envelope are to be read against selected current official docs/library exact revision before coding. Originating request's event selector and topic/source limitations must be matched. Current flow uses later network messages; no bespoke `(chainId, address, payload)` from a browser is trusted unless the authenticated upstream chain/request path is also proven.[37]

A trust test must distinguish trusted **callback sender/proxy** from the associated callback contract and caller identity. Allowlisted proxy alone cannot authorize arbitrary epoch/action arbitrary payload. Signed raw caller with a plausible label still has to bind `chain`, destination, pool, epoch, operation and request identity. The Delphi/DeepRelo/原型 examples observed historically cannot prove current callback compatibility.

## 9. Evidence types and state labels

Every onchain transition earns a specific status only on observed proof:

```text
PLANNED
COMMITMENT_SUBMITTED
REVEALED
ALLOCATION_APPLIED
REACTIVE_REQUEST_SUBMITTED
REACTIVE_CALLBACK_RECEIVED
LOCAL_ACTION_APPLIED
LOCALLY_VERIFIED
FORK_VERIFIED
TESTNET_EXECUTED
EVIDENCE_INCOMPLETE
EXTERNAL_ADMISSION
```

`RECEIVED` is not `APPLIED`. `TESTNET_EXECUTED` needs actual named chain/contract/pool/receipt and state verification. `EXTERNAL_ADMISSION` is a standalone external API/platform condition; it is not scored or conflated with `THIRD_PARTY_VERIFIED`. Tests with available no key condition must return `BLOCKED/UNVERIFIED`, not `PASS`.

Canonical `EpochReceipt` (versioned):

```json
{
  "schema": "ensemble-lp.epoch-receipt.v1",
  "chainId": 1301,
  "evidenceState": "PLANNED",
  "poolId": "identifier required when instantiated; no fabricated zero ID as a product pool",
  "epoch": "0 — synthetic fixture reference, not live",
  "roster": ["curatorA", "curatorB"],
  "qVectors": {
    "A_initial": ["0.10", "0.20", "0.40", "0.20", "0.10"],
    "A_changed": ["0.10", "0.15", "0.50", "0.15", "0.10"],
    "B": ["0.10", "0.10", "0.20", "0.25", "0.35"]
  },
  "priorWeights": ["0.50", "0.50"],
  "expectedQBeforeChange": ["0.10", "0.15", "0.30", "0.225", "0.225"],
  "expectedQAfterChange": ["0.10", "0.125", "0.35", "0.20", "0.225"],
  "observation": null,
  "economicOutcome": null,
  "callbacks": [],
  "executionReceipts": [],
  "limitations": [
    "none of the product transaction fields has been instantiated",
    "null is unavailable, not numeric zero",
    "forecast score is not realized liquidity-provider return"
  ]
}
```

The `poolId` text above is a future-document placeholder, not a real zero-byte lookup result. Any real `poolId` is required to be computed exactly as `(Currency00, Currency1, fee flags/value, tickSpacing, hooksAddress)` per the canonical PoolKey rule from the pinned source.

### Error/results taxonomy

```text
INPUT       | validation of q, round, durations, amount, bounds or token identity
STATE       | wrong current phase, opening configuration or immutable domain
TIME        | too early, too late, stale quote, missing grace period or observation window
IDENTITY    | duplicate current identity/transaction/request/response/selector
AUTH        | wrong curator, callback proxy, hook, vault, router or PoolManager caller
OBSERVATION | missing interval, no available markout, replay failure or incomplete cumulative histogram
EXECUTION   | infeasible target, unchecked delta, min-out failure, selector mismatch or protocol revert
ORACLE      | absent feed/dead malformed identity, negative answer, stale/round mismatch, sequencer condition
UNAVAILABLE | API admission absent or external resource genuinely inaccessible
```

These categories are reasons/diagnostics, not all permitted mutation names. Define precise const Solidity custom errors at implementation. Do not replace an adverse authenticated admission with a generic IOException to smile about recovery.

## 10. Implementation ownership boundaries

Only one owner edits forecast/commitment types. Only one owns `EpochReceipt` schema. Separate future coding units may write a controller, library tests, UI or adapters, but cannot freely introduce `prediction`, `volatility`, `returnProbability`, `scores`, `allocations` as synonyms for the same field. Read [../CONTRIBUTING.md](../CONTRIBUTING.md). No `AGENTS.md` or `CLAUDE.md` is present. `skills/ensemblelp/SKILL.md` is explicit local guidance, not universal discovery.

See [../PLAN.md](../PLAN.md) for RED/GREEN sequencing and [../TESTING.md](../TESTING.md) for required boundary fixtures.

## Sources

[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[163] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/README.md
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
