---
document: ensemble-lp-testing
version: 0.1.0
state: testing strategy; only explicitly listed documentation/reference tests have run
---

# Testing and falsification

## 1. Reality partition

| Layer | What it can prove | What it cannot prove |
|---|---|---|
| Documentation/reference `unittest` | Literal fixture arithmetic, scalar score/update conventions, parser/audit negative controls | Solidity, actual AMM balances, UI, network access, organizer admission or financial edge |
| Contract component/foundation harness tests | Local behavioral implementations and their own selected semantics | Compatibility with actual v4/core/periphery calls, onchain owner model or production safety |
| Real Uniswap local integration | Actual PoolKey/PoolId, mined hook flag callback, unlock, modify, settle/take and balance resolution using pinned upstream contracts | All network/oracle/callback timing or general MEV/regime behavior |
| Real Chainlink/local mocked-current-feed interface + recorded fork/mark proof | Adapter classifications plus selected chain/fork behavior at a pinned block | New current offchain field truth, future price availability, feed quality or safe unknown sequence |
| Reactive actual authenticated smoke flow | Actual callback origin/destination/selector/identity/funding delivery and eventually application success if shown | An `Origin` event producing a “callback” without actual successful destination state |
| Real TypeScript/frontend verification | Inputs, rendered state, wallet intent, error/no-record UI and interaction at captured viewport(s) | Pool semantic truth without matching backend contracts and RPC receipts |
| Offchain research/backtest | Comparison under declared data/model/excution assumptions measured on a true held-out interval | Causal observed execution improvement, coordinator-independent real world production LP results |
| Unichain Sepolia actual transaction | A named receipt and read-back state on chain ID 1301 at the executed timestamp | Mainnet economic risk, finality uncertainty in every state, event unknowns, regulatory status or predicted returns |
| Review and reproducible package | Scope-controlled integrity and whether instructions/tests run from fresh checkout | A proof of every mathematical optimality/novelty or external eligibility property |

**No end-to-end EnsembleLP contract execution or DeFi integration exists yet.** A documentation fixture with actual math outputs does not change this state.

## 2. Executed documentation-workspace checks

At the math/reference stage, this invocation was run from the workspace:

```bash
python -m unittest tools.tests.test_audit_docs -v
python -m unittest tools.tests.test_math_fixture -v
```

The returned results were **4/4 documentation-helper tests passed** and **5/5 math-reference tests passed**. These tested:

- outbound/external vs local-relative Markdown links in a synthetic directory;
- traversal and missing target rejection;
- malformed JSON block detection;
- overlong skill description rejection;
- forecast normalization/minimum mass negative control;
- weighted aggregation not reverting to an unweighted sum;
- proper Hedge loss sign and greater-score/greater-updated-weight ordering for equal starting weights;
- Brier arithmetic distinct from categorical logarithmic score;
- exact unit rounding as a documented integer control;
- exact common fixture invariants and higher-score update ordering.

The **actual corrected canonical fixture** SHA-256 is:

```text
3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93
```

The packaging verification record must recompute this hash after any future change and list the final test runtime/source hash scope. A copied statement of past counts is not current test evidence.

| NAV / benchmark / markout | Compare actual NAV/share only to synthetic benchmark NAV/share under the versioned same-flow benchmark. Markout is pool-perspective value(received)-value(paid), common later marks/decimals; it is diagnostic only, never NAV/fees. |


**Additional planned fixture vectors (not implemented):**

These are **planned exact numerical cases only**. They are not current output counts or an assertion that the helper already implements them. Add fixedCloseCap negative fixture: now=100, duration=10, fixedCloseCap=100 gives end=100 and rejects before ALLOCATION_APPLIED; also test positive duration, checked-add overflow, strict activationDeadline/cap inequalities. Planned exit vectors: T=100, 1,000 same-token free-cash atoms, no positions, B=50 pays 500; identical token with 1,000 pre-exit cash plus a position whose exact half reduction returns 500 pays 500 cash + 500 position atoms = 1,000; two-token T=100 at B=25: token0 (1,000 free +100 collected claim -100 named obligation) pays 250, token1 (600 free -100 named obligation) pays 125. Unsupported/uncollectable claim, mismatch, insufficient funds, min-out rollback and last-holder unsettled residual revert. Benchmark scale controls: actual/passive opening baskets equal in both token atomic amounts and worth 100,000,000 quoteAtomic; with actual S0=100 and `syntheticBenchmarkShareSupply0=100`, both total NAVs are 100,000,000 and both NAV/share values are 1,000,000 quoteAtomic/share. If the same benchmark basket starts at 200 synthetic shares, total NAV remains 100,000,000 but NAV/share is 500,000; reject that inception. Two-token quote-unit fixture: legs worth 2,000,000 and 5,000,000 quoteAtomic sum to 7,000,000; S0=7 yields 1,000,000 quoteAtomic/share on both sides. These are planned math inputs, not transactions or measurements. Planned exact vectors: (i) zero valid reveals gives no q/scored epoch and stored weights unchanged; (ii) A-only at equal initial roster weights aggregates to `q_A` with aggregate-only weight one, while stored `(P_A,P_B)` remains `(0.5,0.5)` before valid update; (iii) A+B yields the existing Alice/Bob values unchanged; (iv) repeated A-only/missing-B epochs leave `P_B` exactly unchanged, and B re-entry starts with that stored weight. Add separate occupancy negatives for COMMIT, REVEAL and pre-apply intervals, uninitialized timestamps, failed/late apply, activation-block same-timestamp swap/close, late/duplicate close and valid no-swap end ticks. Add independent pool-perspective markout examples for both swap directions with later marks and 6/18-decimal scaling; add benchmark same-price deposit/withdraw with explicit synthetic-share units; add allocation quoteAtomic inverse/adverse orientation and heterogeneous decimals, one-sided inventory, old-position reduce/collect, fee claims, liabilities and residual-cash cases. These are **planned test vectors**, not executed fixture results.



These are **future files**. No functions get made 'complete' by copying incomplete chain boilerplate.

```text
src/
  EnsembleHook.sol                  # supervisor: exact pool/grid/epoch, minimal afterSwap
  EnsembleRouter.sol                # narrow direct-core unlock/position executor
  EnsembleVault.sol                 # shares, inventory, release paths, reference indices
  EnsembleValuation.sol             # configured Chainmark and sequencing validation
  ReactiveAdapter.sol               # authorized, deduplicated destination completion
  libraries/OccupancyMath.sol       # approximate log/exp flags + integer probability policy
  libraries/InventoryMath.sol       # exact tick/amount/core dependency policy
  types/EnsembleTypes.sol           # one shared definition owner

test/
  unit/ForecastValidation.t.sol
  unit/OccupancyMath.t.sol
  unit/PolicyAggregation.t.sol
  unit/ShareAccounting.t.sol
  unit/Valuation.t.sol
  unit/ReactiveCallback.t.sol
  integration/EnsembleLPV4.t.sol
  integration/Withdrawals.t.sol
  invariant/EnsembleInvariant.t.sol
  fuzz/BinBoundaries.t.sol
  fuzz/ScoreFixedPoint.t.sol
  mocks/                           # never deemed the real engine
```

### Shared types round-trip

Use `test/unit/FixtureTypes.t.sol` to check exact encoding type/array identity. Any JSON `null` remains null, not zero or empty bytes and not normalized to success. Use **all** actual constructors/parsers/serializers, not just an ideal decoder helper. Preserve negative values only in signed typed score/markout fields; positive price and probability overflow/nonfinite shape triggers explicit reject before signature/mutation.

**Negative control:** before trusting a validator, add an invalid or mutated record requiring rejection. Actual proof tolerance is not a whitespace check. Source mapping/citation IDs use their ledger entries rather than code comments from an unrelated report.

## 4. Mandatory unit behavior cases

### Forecast and aggregation (`INP-*`, `POL-*`)

- Zero/4/6/8 bin length, wrong `K=5`, missing vector, invalid type, subfloor/zero/negative q, sum over/under WAD, consensus mass duplicated, wrong order, huge integer and `uint256` overflow boundary.
- Wrong salt, pool, epoch, chain, hook, reference tick, roster, digest, curator, commitment, signature domain, chain prefix and permit/spender.
- Duplicate curators, repeated commitments, duplicate reveals, opening an already open epoch, illegal phase moves, premature reveal/allocation, edited old commitment after commitment.
- One curator reveals intent correctly but vector mass/residual/abi word encoding mismatches. Error is caught, not converted to “default good forecast”.
- Same q from two independent curator IDs: maintained as separate reports but graph should warn that “equal views” is not independent evidence.
- No valid inputs, only invalid reveals, non-scoring missing reveals, late real reveal, one of two missing, all valid with nonzero passiveAnchorWad:
  - legacy score affected only as explicit existing history allows;
  - missing reveal stays unscored;
  - uniform/reference/prior behavior exactly the precommitted rule;
  - no current keeper choice replaces q;
  - final influence exactly WAD-capable integer sum.
- **Mutation negative control:** `exp(+eta * loss)` causes correct higher/lower property to fail. It does not establish a product profit test; it catches a sign error.
- Bounded `C=8` exact caps and over-cap `9` input. Per-callback loops still O(1) in curator count, gas estimates identified as real execution not variables presumed free.
- Quantized residue at every candidate magnitude: use Python `Decimal` + Solidity exact seconds/nat boundaries and common canonical largest-remainder or cumulative-WAD functions. Wrong ordering/reserve and wrong index tie fail.

### Tick-time occupancy (`OBS-*`)

| Synthetic ordered ticks/times | Required expected elapsed-time outcome |
|---|---|
| Open in `center`, never swaps | Entire `T` in center, y_center = 1 |
| Start below, at t1 cross to center | `[open,t1)` in below, rest in center; do not attribute first period to the post-swap center |
| Multiple contiguous swaps in the same block/second | Zero duration before first same-time tick, final lastTick determines later occupancy; no time lost |
| Exact lower boundary tick | Lower/interior half-open rule used once, not rounded into the neighboring bin by UI |
| Move below finite grid | Far-below records entire outside-pool-range tail; no negative array token |
| Move above finite grid | Far-above receives those durations; no discarded residual mass |
| Active transaction exactly at closing/after closing | Seconds capped at first deadline; no next-epoch leakage |
| Opening and valid reopen | Snapshot setup/grid at opening, then independently set observation start only on successful applied allocation; fresh generation, prior evidence unchanged |
| Callback with arbitrary sender `hookData.y = fake` | The supplied y cannot bypass real hook/pool observation |

The minimum Oracle's incoming price value is not interchangeable with tick seconds. If the required earlier raw event is missing, a later close can not infer the previous tick. Return `OBSERVATION_INCOMPLETE` and record the base/gap separately.

### Planned exact allocation geometry/probe/fit tests (unexecuted)

Use [docs/ALLOCATION.md §2–4](docs/ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission): negative floor-to-spacing, inward ceil(MIN)/floor(MAX), exact endpoints, `[lower,upper)` exclusivity, nonempty/aligned/protocol bounds, no outward reclamp/merge, unsupported near-edge grid, five deterministic salts and duplicate `(router,lower,upper,salt)` rejection. Verify active-set hash binds ordered rows and actual liquidity.

At `CProbeAtomic=10^quoteDecimals`, test deterministic max integer LProbe per row from actual floor-rounded token amounts; zero LProbe/value, valid one-sided amount, decimals/marks/scales and invalid marks. Test exact L floor formula, checked product, five positive q bins, lambdaMin, uint128-derived finite lambdaDomainUpper, feasible/infeasible minimum, midpoint/final-unit maximality, overflow, both per-token net available bounds, liabilities/reserves, residuals and full allocation rollback. Compare the named adapter and every position fee/reduce/collect result to selected pinned v4 sources. None has run; no gas/performance claim.

### Real v4 position/inventory behavior

Use real pinned v4-core/periphery API—not only a fake `modifyLiquidity` call counter. In a local fixture chosen by the exact compatibility manifest:

1. Deploy actual contracts and mine the correct hook address low-bit permission flags.
2. Initialize a fixed PoolKey and compute the actual PoolId. Assert the prior known static-fee vs flags distinction.
3. Perform direct-core router mint/increase/reduce/remove operations in a single locked batch and reconcile signed currency deltas including `keccak(abi.encodePacked(owner, salt))` position identity. This matching owner coupling is protocol behavior, not a payout ledger shortcut.[234]
4. Separate `collect fees` from `remove principal` and verify residual position ownership remains identified after each.
5. Intermediate swap intentionally emits `Swap`; start event/log comparison at `PoolManager` address, selected pool ID, known source constant method signature and raw parameters—not arbitrary log count.
6. Create token0/token1 imbalance, out-of-range, one-sided inventory/dust and zero-value ranges; assert bounded revert/passive fallback rather than destructor token loss.
7. Force wrong unlock caller, wrong callback caller, different `PoolKey`, modified lower/upper bounds and uncaught delta settlement; require failure.
8. Test ordinary ERC20, a `Currency(address(0))` native-path case if selected, transfer-fee/nonstandard currency explicitly as unsupported/unsupported-tests—not quietly ally as plain amount.
9. Verify no `ERC6909` claim/take inventory counts twice or stays orphaned. If not enabled, assert paths reject claims rather than losing them as an invisible asset class.
10. Prove token0/token1 human-decimal sizes, fee unit/value, core `fee` flag bit and foo `minTick`/`maxTick` endpoint encoding roundtrip through the actual external libraries at exact pins.

### Shares, actual NAV, passive reference and fee (`ECO-*`)

For each named toy scenario record independently:

- pre-flow token0/token1 balances;
- actual managed-position gross-and-net amounts attributable to the permitted owner/salt;
- actual accrued fees and settled deltas;
- gas paid by user, inventory and operator separately;
- exact token decimals, quote mark and `quoteAtomic` conversion; actual C0/C1 source (post reduce/collect where rebalancing), free cash/fee claims, liabilities/reserves and residual cash;
- actual shares, NAV/share and separately flow-matched synthetic benchmark basket/shares/NAV/share;
- outstanding shares and valid actual NAV/share before/after change;
- set actual NAV/share only under valid common-quote marks and explicit assets/liabilities;
- assign initial synthetic benchmark shares exactly S0 and tie HWM to that same accepted inception and exact flow/mark version;
- benchmark NAV total is passiveBasketValue, per-share is that total divided once by synthetic shares; a flow TWR slice cannot duplicate the supply transition;
- fee/ HWM mutation remains unavailable unless a separately approved policy exists; rho=0 base.



**Exit evidence/invariants (planned, unexecuted):** future tests must distinguish `PositionReductionOut_{i,j}` (actual reduction principal) from `PositionFeePay_{i,j}=floor(B*AttributableFeeBefore_{i,j}/T)` (attributable current position fee), and reconcile the combined `PositionExitPay_j=Σ_i(PositionReductionOut_{i,j}+PositionFeePay_{i,j})`. The exact selected pinned direct-core source must provide and prove the decomposition; no invented ABI or unrelated sample path. In addition, test the separate pre-exit free-cash/non-position-claim payout leg, no double count, exact B=T closure and atomic rollback. Unsupported/uncollectable claims, insufficient funds, attribution/decomposition mismatch or gas failure must revert/unsupported, never silently omit assets. No implementation or live availability claim exists.

### Shares, NAV/HWM and passive benchmark: planned tests only

Future implementation must record actual opening total NAV, actual `S0` supply, identical passive basket amounts in both token atomic units, valid common marks, and `syntheticBenchmarkShareSupply0=S0`. Assert total `passiveBenchmarkNAV=passiveBasketValue` in quoteAtomic and `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` in quoteAtomic per synthetic share. Include equal-scale control and rejected wrong-scale (200 benchmark shares versus S0=100); quote-token decimal fixture and exact flow atom amounts; same-price deposit/withdraw, late entry/partial exit, rounding residue, missing/stale/nonpositive marks as unavailable; no duplicated supply transition in TWR. These are future vectors only, not measurements; no HWM fee formula/ABI is selected and `rho=0` remains active.

## 5. Real Reactive and Chainlink tests

### Current Reactive adapter

Begin with interface/read/ABI verification. Current inspected repo path is `Reactive-Network/reactive-lib-omni`; API command itself `requestCallbackV_1_0(config)` is a named gate, not an already-run ephemeral script.[7] Its lack of a visible root license and current source requirement `>= 0.8.29` contrast with the core 0.8.26 candidate. The honest possible outcomes are:

- use only a separately authored minimal exact ABI/controller with rights-independent factual interfaces, after legal review;
- obtain a permissible/current dependency and resolve a compatibility profile;
- use a permissionless/operator completion path and demonstrate that operational status rather than claim automatic ingestion.

Required actual dynamic fixture classes:

- topic/slot schema satisfied, expected origin emitter only;
- normal origin event × normal callback for correct chain/recipient/selector/payload/nonce;
- wrong source emitter, wrong handler selector topic, owner-scoped event mutation, gas/funding failure, origin reorganization/duplicate delivery, replay across next epoch;
- receiver trusted callback proxy correct, wrong, and correct proxy + untrusted target/epoch combination. Each case must reject; merely checking proxy is insufficient authority.
- correct callback receipt but unsuccessful target call should not mark `APPLIED`. Test returned true / safe no-op difference.
- correct call is duplicated and dedupe holds.
- missing event, missing callback, late callback past grace, own receipt times out; verify the designated manual/permissionless path and cannot advance impossible early time.
- old library caller conventions tested as compatibility-contrast examples; not silently transplanted into new Omni fields.

Record source/destination chain names, contract addresses, typed configuration, request transaction, eventual callback receipt, actual read-back and gap semantics. A boasted AMM/TWAP intrinsic mathematical safeguard does not authenticate this sender.

### Chainlink fresh valuation

Use the actual selected current address and documented pair in official current addresses before testnet/fork execution.[106]

- `latestRoundData`: correctly sized `roundId`, `answer`, `startedAt`, `updatedAt`, `answeredInRound`; actual decimals queried and incorporated.
- Expired : updatedAt older than exact bound, stale but positive vs fresh negative all distinct.
- Missing/self-claimed ABI/desc mismatch, `answeredInRound < roundId`, different feed/inverse quote, wrong decimal zeros fail.
- Incorrect assumption that address of a correctly named feed means current service readiness: probe actual exact network/version chain and record returned evidence.
- Independent sequencer availability field and grace counterpolicy tested with a faithful adapter, not just mocked price NaN.
- Unsupported `USDC/ETH` vs `ETH/USD` pair/direction and conversion require reject. The actual base/quote and token decimals are compared before multiplying without unit conversion.
- Emergency exit test uses actual proportional position/token output and never relies on fresh external mark.
- Oracle price mismatch with pool spot tests rendering both with source/time rather than silently replacing one mark to show active profit.

## 6. API and interface test sequence

These are gated future cases, not current API integrations:

1. Authenticate using user-controlled stored provider key, never carry key in docs/screenshot/CLI history.
2. Confirm the current official Quoter/protocol version/network route can be returned for the proposed supported network. A Trading Stack docs chain list not including Sepolia is not promising Sepolia execution.[90]
3. Build an actual sample trade or LP payload through exact provider guide known `x-api-key` header/endpoint; use a production-looking example only with real user-owned Identifier and explicit fixture label. `liquidity.api.uniswap.org/lp/approve` or `lp/check_approval` are not position mint calls by themselves; `/lp/create` is the distinct later operation.[59][45]
4. Save an authorized request/response proof with **redacted headers/signature appropriate to disclosure**, exact schema version, pool/caller identity, returned typed data, simulation and broadcast/readback separately.
5. For Permit2 fields (`permitData`, `domainSeparator`, `permit2Signature` or whatever current endpoint actually returns), obtain only exact owner signature over the known domain. Design no synthetic dummy wallet signature as proof of actual LP create.
6. Verify that a default generic PositionManager transaction is not treated as a direct router-owned custom policy position. If mismatched, declare provider workflow not applicable to that operation.
7. Offer failed-key/API timeout/offline/admission path as unavailable price/transaction-construction help, not as protocol-incomplete market state. Base component can use exact raw Uniswap contracts instead.
8. Verify optional `v4-sdk` call and raw StateView results at an identical block/position. SDK path reference indicates device/network access alone is not test coverage.[81][76]

## 7. Research falsification metrics

Compute only from declared datasets, at the same pool and time unit:

- Occupancy coverage/error including tails, timestamp ordering, quantization errors and interval non-overlap.
- Distributional calibration: correct time-occupancy q/y log score first; optional Brier panel or terminal-bin score must be named separate endpoint.
- Current curator influence Δ, concentration, roster membership effects and influence sensitivity to expected missing/gamed inputs.
- Time in **actually owned** range versus time in globally observed range; competing flow/fee share must be measured, not assumed.
- Actual per-share returns with fees, inventory price effects, direct swaps, slippage/gas, including operator-paid costs line items.
- Buy-and-hold, fixed-range/full-range, equal-weight and ordinary volatility/cost-aware baseline using matched capital and external-flow treatment.
- Markout at explicit `h1,h2,h3`, with unavailable and attribution differences displayed rather than adjusted away.
- Performance repeated with pre-seeded identity permutation/null. Never optimize both model and same test rows then call the result held out.
- Preserve failed result “input score clarifies prediction, but it did not improve the specified economic return that was evaluated.” Negative evidence permits simplifying or dropping optimization premise.

## 8. UI/demonstration acceptance

Only once a UI is built:

- exercise exact commit/reveal/allocation/measurement/close sequence using either owned local reality or exact public network;
- check real DOM/resize at mobile and desktop targets without zero-height/collapsed charts/overflowing probability text; no static screenshot sufficiency claim;
- keyboard operation/focus/contrast semantics, wallet rejection and signer unavailable states;
- explicit user-only consequential action, `CONNECTION_REQUIRED` for actual API key unknown; secure secrets storage is not simulated auth;
- actual wallet/RPC transaction progress and readback; no outgoing fictional explorer links;
A test suite must exercise the proposed exit once implemented: verify exact token deltas, unsupported claims and rollback. This documentation pack contains no safe-exit implementation and does not guarantee a withdrawal can succeed under stale oracle/callback failures or K<=5 constraints.
- capture errors and warnings separately. A nonfatal deprecated SDK warning does not become exact reason unknown without some actual observation.

The ordinary product may take local-only deployment; inventing public hosting or forcing mainnet isn't necessary for the mechanism. Official event requirements, allowed submission paths and possible required public assets remain separate entry gates.

## 9. Exact future full gate

When implementation is authorized and dependencies exist, the documented gate must be derived from the actual toolchain help and repository version:

```bash
forge fmt --check
forge build
forge test -vv
```

plus the actual relevant UI/package lock's equivalent full test, replay and archive checks. The commands are presently **planned**, not a command run or proof that installed versions exist. Capture real failure/exit count; do not pipe away failing exit codes. Include test collection—the zero-test case is a harness failure, not green behavior.

See [PLAN.md](PLAN.md) for RED–GREEN task order and [SECURITY.md](SECURITY.md) for independent adversarial threat cases. The final [verification/AUDIT.md](verification/AUDIT.md) is authoritative for what this documentation run actually executes.

## Sources

[7] https://github.com/Manuel-dev01/darwin
[45] https://developers.uniswap.org/docs/api-reference/create_position
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[81] https://developers.uniswap.org/docs/sdks/v4/guides/managing-liquidity/position-fetching
[90] https://developers.uniswap.org/docs/trading/swapping-api/supported-chains
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
[234] https://github.com/Uniswap/v4-core/blob/main/src/libraries/Position.sol
    > "// positionKey = keccak256(abi.encodePacked(owner, tickLower, tickUpper, salt))"
