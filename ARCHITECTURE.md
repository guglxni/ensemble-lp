---
document: ensemble-lp-architecture
version: 0.1.0
date: 2026-11-19
state: architecture of the implemented protocol (see README status table and verification/ for acceptance records)
---

# Architecture

## 1. System intent

EnsembleLP must make one causal path auditable:

```text
       private local q + salt                bounded past influence
 curator input interfaces          score/weight policy
                  \                       /
                    commit / reveal + domain validation
                                  |
                     deterministic ensemble allocation
                                  |
                +-----------------+-------------------+
                |                                     |
        Uniswap v4 PoolManager                  separate evaluation
        fixed ordinary-pool mode                   and treasury logic
                |                                     |
          position amounts/passive inventory       upstream trades,
          settle/take/collect attribution            actual inventory,
                |                                     fees and cash flows
                +-----------------+-------------------+
                                  |
              afterSwap tick-time observer / raw protocol receipts
```

The observation and close chronology is defined in [§4](#4-epoch-state-and-timelines) and [MATH.md §3](MATH.md#3-bins-represent-time-occupancy-not-terminal-price). A versioned receipt records the `ALLOCATION_APPLIED` origin fields, actual position set, exclusive observation interval, occupancy and execution events separately. `openedAt` is setup metadata, not scoring start. Score/weight eligibility requires valid cohort, successful allocation application and complete valid occupancy; no-applied-forecast/no-scored branches are explicit.

V4 settle/take ensures fully settled deltas inside one unlock call. Raw data does not imply that a later callback is atomic with any earlier observation, and presence of an unlock callback alone does not create a trusted curator-policy path.[66][163]

## 2. Planned deployment topology

| Location | Product responsibility | Evidence source | Trust boundary |
|---|---|---|---|
| Unichain Sepolia, chain ID `1301` | PoolManager/core positions, minimal hook, vault/withdrawals, executor/inventory, valuation adapter, close/finalize | Contracts, raw v4 logs and receipts, known StateView calls | Correct PoolKey/PoolId, route caller, callback identity, tick bounds, external price source |
| Browser/TypeScript local adapter | Display state; produce typed intent/signature requests; calculate numerical hints via pinned SDKs; user signs only reviewed data | Local typed values and wallet RPC receipt | UI is not an oracle; browser can display stale/missing states |
| Local/offchain Python research reference | Reproduce fixed inputs, reference-domain score, fixture and historical-evaluation ecosystem comparison | Versioned data snapshot and numerical trace | Not a trusted production oracle and no LLM-generated main-path positions |
| Reactive contracts/service | Receive chosen origin event, execute current subscription and request subsequent callback on the designated destination | Origin/transaction/callback receipts plus gas/funding limits | Distinct origin chain, Reactive chain, destination chain, callback-proxy and recipient identity |
| Public RPC | Chain read/transaction transport | Captured known method results; chain ID and contract identity | Cannot by itself validate correct pool history or semantic price/feed meaning |
| REST Trading/LP API, if actually enabled | Auxiliary trade or transaction creation depending on verified exact fields | Saved authenticated call shape/response, API key lifecycle, signed payload and chain receipt | Provider admission and receiver signatures distinct; provider cannot settle custom policy |
| Raw-event replay and baseline report | Derive y independently; cross-check optional API/subgraph data | Full event history, bounds, final tick/times, versioned replay metadata | Never silently fill missing protocol observations or convert them to PASS |

The Uniswap deployment reference reports chain ID 1301 and a StateView address for Unichain Sepolia. They are verified configuration candidates, not EnsembleLP deployment addresses.[69][76] Formal chain ID/EVM compatibility at build time remains a fork/runtime gate before using compiled 0.8.26 v4 artifacts.

## 3. Planned on-chain contracts and responsibilities

Hierarchy is deliberately small. Names below are **future file targets**, not present source files or user hosts' global instruction proxies.

| Planned source | Responsibility | Does not own |
|---|---|---|
| `src/EnsembleHook.sol` | Hook permission declaration; capture/validate commitments/reveals; epoch/grid/phase state; `afterSwap` occupancy accounting; close authorization; policy execution request | Unkeyed arbitrary routers/curators; user token withdraw rule; reported LP return; dynamic fee routing |
| `src/EnsembleRouter.sol` | Fixed-pool v4 `unlock` entrypoint; one narrow callback action; modify/remove/collect/settle/take ordering; locked to hook/vault roles; inventory acknowledgement | Forecaster editor powers or choice of reward winners; unrestricted batch selector strings |
| `src/EnsembleVault.sol` | Accounting shares; proportional two-token deposit/exit; recognized actual balance and fee ownership; benchmark/cost/fee indices; allowance/role checks | A claimed ERC-4626 dual-token adapter; discretionary treasury movement; forceable non-zero NAV |
| `src/EnsembleValuation.sol` | Read configured Chainlink feed and applicable L2 availability; classify `VALID`, `STALE`, `NONPOSITIVE`, `ROUND_MISMATCH`, `SEQUENCER_UNAVAILABLE` | Any prediction/trend input; exemption of withdrawal from inventory policies |
| `src/ReactiveAdapter.sol` | Current typed callback recipient for permitted selector, chain and payload; dedupe epoch/request key; manual operator distinction | “atomic” multistage execution or authorization of arbitrary encoded commands |
| `src/libraries/OccupancyMath.sol` | Fixed-point vector and time math; bounded log approximation; clipping/weight normalization; exact unit domain guards | Assumed convexity or general economic optimal behavior |
| `src/libraries/InventoryMath.sol` | Tick/amount conversions using selected exact core/periphery APIs at validated pins; deterministic range target construction and dust/rounding plans | Unsafe converting or rounding arbitrary tokens into a valid state |
| `script/` | Deterministic mock-pool/test exercises; exact transaction version, caller and state; gated public/testnet deployment | `curl`-url credential disclosure or untrusted default private keys |
| `test/` | Unit, integration, invariant/fuzz and main-failure suites | A faithful mock being presented as true Uniswap or live host integration |

### Direct core positions rather than PositionManager in v0.1

Inside `PoolManager.unlock` only the paired `unlockCallback` is causally/atomically coupled. The router—not the vault's individual depositors—calls `modifyLiquidity`. Corresponding core position identity is a function of **router address + salt**, matching the selected v4 source; inventory accounting must store this exact key/set of keys rather than pretend PositionManager owns them.[234][163]

Chosen allocation positions are normal static-fee v4 positions. Custom `AFTER_SWAP_RETURNS_DELTA_FLAG` and liquidity gating are not enabled. A deviation to PositionManager must be a new reviewed decision keyed to a concrete integration benefit and indemnify exactly collect/burn/position owners. A hook can observe a standard pool's path; trade/internal position ownership is not the same access surface.[16]

## 4. Epoch state and timelines

Allowed values: `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED`.

```text
               one fixed PoolKey/PoolId + opening grid
 IDLE ------------------------------------------------> COMMIT
                                                           |
                                              required commit window end
                                                           v
                                                        REVEAL
                                                           |
                        revealed valid q    bounded aggregation + direct v4 batch
                                                           v
                                                    ACTIVE measurement
                                                           |
                           postSwap record up to observation endsAt only
                                                           v
                                                        CLOSING
                               |                                      |
                current, authenticated callback         bounded fallback expiry
                               |                                      |
                               +--------------------------------------+
                                                           v
                         one finalization/cost/valuation/valuation-failure record
                                                           v
                                                       FINALIZED
```

Rollbacks or unordered phase jumps are rejected. Hash commitments refer to all potentially mutable resolution parameters (`poolId`, epoch, referenceTick, gridHash, chain ID, hook ID, curator identity, q and salt). Time is supplied by `block.timestamp`; sequence order, block number, same-block occupancy order and call addresses are recorded as actual evidence fields, not replaced by timestamps alone. `openedAt` is setup metadata only.

### Observation starts after applied allocation

Epoch/grid setup and COMMIT/REVEAL precede the outcome window. Reveal cutoff locks the full roster and valid cohort. Only successful authorized direct-router/PoolManager application may record `ALLOCATION_APPLIED` and set `observationStartedAt`; its transaction records the starting pool tick, tx/log identity, and actual active router-owned position-set identity. The predeclared activation deadline caps delayed application; after it, no retroactive activation. No eligible valid q, infeasible allocation, or failed application produces a no-applied-forecast/no-scored-epoch branch, never fabricated uniform q/y or scored time.

Only `ACTIVE` callbacks accrue over `[observationStartedAt,observationEndsAt)`. Positive `observationDuration` and immutable positive absolute `fixedCloseCap` are bound before COMMIT into config/grid/epoch identity; require `commitDeadline<revealDeadline<fixedCloseCap`, and before apply strict `now<activationDeadline` and `now<fixedCloseCap`. Compute exclusive end exactly as checked `min(now+observationDuration,fixedCloseCap)`; if `end<=now`, reject before successful application: no ALLOCATION_APPLIED, observationStartedAt or scored epoch. `COMMIT`, `REVEAL`, and pre-apply elapsed time are excluded. `afterSwap` records the old tick over elapsed time; exact start/end, close flushing, origin checks, zero-swap completeness, and same-block ordering follow [MATH.md §3](MATH.md#3-bins-represent-time-occupancy-not-terminal-price) and [docs/CONTRACTS.md §3–4](docs/CONTRACTS.md#3-epoch-and-phase-semantics). Uninitialized time is unavailable, not timestamp zero. An application/swap/close in one block has zero same-timestamp duration; chain transaction order determines which actual active set begins subsequent intervals. Close/manual/Reactive paths share the same deadline cap and idempotently freeze the final partial interval once. Any forecast-only premarket experiment must be named separately and cannot assert applied-position economics.



## 5. Position allocation pipeline

All steps are deterministic with same-pool, same-grid, same-input rounding and checked conservative requirements:

1. Sort and validate the opening grid under token0/token1 ordering; hash it. Never reorder assets by friendly UI display names.
2. Normalize valid q to a fixed-point sum with predeclared residual handling. Reject length/nonfinite representation/overflow/underfloor at adapter level; a Solidity fixed-point argument cannot represent a nonfinite IEEE number.
3. Combine available valid input forecasts with their nonnegative score-derived weights and the explicitly configured passive action anchor; its value is fixed pre-COMMIT. Past uniform demonstrator weights are fixture inputs only.
4. Use exact proposed v0 five-bin ranges, inward tail alignment, salts and integer fitting from [docs/ALLOCATION.md §2–4](docs/ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission). Each positive WAD q entry is a target weight only; use `L_i=floor(LProbe_i*lambdaWad*qWad_i/1e36)` and finite protocol-liquidity-domain binary search. Actual per-token amounts must come from the named semantic pinned-source adapter. Invalid geometry, marks, amounts, claims, positive-bin liquidity or budgets are `ALLOCATION_INFEASIBLE`, without reshape/fabricated fallback.
5. In one authorized bounded direct-core unlock, reduce/collect replacement positions and reconcile actual tokens/fees, subtract explicit obligations/reserves, then fit only measured two-token balances. No swaps are implicit. Record residual cash. Any exact pinned API/attribution mismatch reverts without observation origin.
6. Preserve actual ranges and target q on the receipt. Do not report mathematical q mass as identical to active `liquidity` or both-asset **volumes**.
7. Update economic inventory independently from forecast score. Gas consumed, direct settlement and affiliation with a curator's forecast fields remain separate variables.

V4's fixed-point price and amount formulas form the path to solve step 4; hooks can create their own registration/order requirements but should not replace current tick and amount arithmetic with hand-derived floating-point calculations.[76][231]

## 6. Observation and calibration data path

The `afterSwap` hook takes the previous recorded tick and last timestamp, computes elapsed seconds, maps it into the *hash-bound* commit grid, then updates tick/time to the actual callback inputs. The aggregate loop is bounded by a small immutable `K = 5`; curator loops are never part of each swap. `afterSwap` cannot write outcome using the new current tick before accruing elapsed old-tick seconds.

`ALLOCATION_APPLIED` exists only after a successful authorized router/PoolManager transaction; it binds the selected policy input and actual resulting position set. A failed/infeasible application does not apply synthetic fallback q or start an observation.

Actual y is:

```text
for each bin k: seconds_k = sum of applicable half-open ACTIVE intervals
                      y_k = seconds_k / total eligible elapsed seconds

No eligible applied forecast, no valid occupancy end, or failed/infeasible/late application:
    observation = unavailable/no-applied-forecast
    score = null; do not synthesize q, y, or duration

```

All interval evidence retains `openingReferenceTick`, `lastTick`, `lastObservedAt`, array with low/high pairs and `gridHash`. A raw Swap event yields post-swap tick and `sqrtPriceX96`; the previous tick/time needed for occupancy must be retained separately rather than inferred from a current price.

The active allocation must use the exact five aligned ranges, position identity, actual pinned-source amount conversion, `CProbeAtomic=10^quoteDecimals`, positive `LProbe_i`, and bounded integer lambda fit in [docs/ALLOCATION.md §§2–4](docs/ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission). `qWad` remains target weights only. Any unsupported geometry/mark/probe/claim, zero-valued probe, positive row unable to receive positive liquidity, overflow or budget failure returns `ALLOCATION_INFEASIBLE` with no application/observation. Only a whole prior set explicitly frozen before COMMIT may remain unchanged in the no-application branch. No application or gas result is claimed.

**Exit and benchmark invariants:** the all-phase proposed exit pays position reduction outputs and a separate pro-rata pre-exit free-cash/collectable-claim entitlement per token; see [docs/CONTRACTS.md §7.1](docs/CONTRACTS.md#71-exit-algorithm-and-bounded-support-policy). At benchmark inception use actual S0, identical actual/passive baskets and valid marks; total benchmark NAV is passiveBasketValue while NAV/share divides that value once by synthetic shares. Deposits/redemptions use exact actual token atomic flows against pre-flow benchmark NAV/share and do not duplicate the TWR supply change. Keep actual holdings, liabilities, actual shares, synthetic benchmark shares, total benchmark NAV and NAV/share distinct. These are proposals and future test obligations only; no product behavior exists.

## 7. Vault inventory and valuation ledger

Predominantly, the vault is a three-window accounting design: **opening inventory**, **transaction batch deltas**, **ending inventory**. Starting/ending nonzero deltas from the v4 position and cleared ERC20 assets are compared to actual prices and explicit shares.

| Asset group | Included in protocol NAV | Important exclusion |
|---|---|---|
| Router/vault ERC-20 balances by token recognized | Yes, actual contractual account | Do not count virtual/passive reference tokens as another wallet balance |
| Owned usize/v4 position principal | Yes, derived with exact current range/tick math and rounding policy | No assumptions that nominal q percent is the current economic mass |
| Claimable fees/unclaimed growth | Yes when asset ownership is actually attributable to authorised position keys | No globally applicable pool fee growth is treated as local owned fees |
| ERC-6909 claims or inactive settled inventory | Only if actually accepted into this implementation and reconciled | Never as a claim and a token balance for the same item |
| External oracle prices | Mark only; no asset “creation” | Stale/incorrect feed must not choose price favorable to strategy |
| HODL/HWM/index quantities | Reference comparators | Not assets and not separately withdrawable treasury |
| Gas/slippage/negative swap costs | Actual execution cost at matching accounting perimeter | Do not deduct adverse selection twice if already priced into NAV and markouts |

Use `quoteAtomic` and the exact `IPinnedV4AmountAdapter.amountsForLiquidityAtSqrtPrice` semantic boundary from [docs/ALLOCATION.md §3](docs/ALLOCATION.md#3-quoteatomic-actual-inventory-and-exact-probe); the adapter name is not an existing ABI. Never add raw token atoms across decimal bases. Apply `quoteAtomic` through checked full-precision mulDiv/down semantics exactly as defined in [docs/ALLOCATION.md §3](docs/ALLOCATION.md#3-candidate-range-to-inventory-computation-at-a-fixed-reference). If the requested marks, decimal metadata, quote scales or checked products are unsupported/infeasible, emit `ALLOCATION_INFEASIBLE`; no amounts are inferred from q alone.

Shares for controlled pro-rata two-token assets and core positions define a different interface from ERC-4626's single underlying token. The product uses an explicit dual-token admission/redeem model; oracle-mediated single-asset transformation via exact stock/slippage/compliance checks is an optional separate future path, not a silent wrapper decision.[320]

At accepted inception, require actual supply `S0>0`, positive funding in both token atomic units, valid contemporaneous common marks, and identical actual/passive opening two-token baskets; set `syntheticBenchmarkShareSupply0=S0`. Then `passiveBenchmarkNAV=passiveBasketValue` is total quoteAtomic, while `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share. The matched basket and share count make actual and benchmark opening NAV/share equal. Later exact token-atomic flows use valid pre-flow benchmark NAV/share and update actual/synthetic supplies separately once per flow; TWR segmentation does not repeat a transition. Missing/stale/nonpositive/incompatible marks, invalid inception or unknown flow leave comparator/HWM/performance/fee unavailable, never zero, and cannot mutate HWM. Benchmark-only outperformance never qualifies. `rho=0` active; no fee formula/ABI/mint/HWM advancement rule is selected.

## 8. Pricing and Reactive execution path

A current feed adapter independently returns:

```text
roundId, answeredInRound, answer with its real decimals, updatedAt,
feedAddress/base/quote identity, observedAt, allowed staleness, availability signal
```

Validation fails closed for fee-related policy if round boundaries, freshness, positive answer or source identity are not satisfactory. One current feed may satisfy one pair only. The UI must annotate every quote with base/quote currency and decimals rather than write generic “oracle price”.[104][105]

Reactive service sequencing is a **later authorized action**:

1. Origin on Unichain Sepolia emits domain-bound `MarkoutObserved(...)` or `EpochCloseRequested(...)`.
2. The chosen subscription observes the specific contract/epoch/topic—no wildcard observer selecting arbitrary callback destinations.
3. The Reactive-side module authenticates sender/topic/schema and decides if a permitted callback is required, without inventing missing expected events.
4. It calls the current requested callback configuration documented for the actual activation, rather than a `vmOnly`/old callback ABI guestimate.
5. The destination adapter obtains the trusted sender/proxy address **from its configured source**, authenticates the exact operation signature, chain/epoch/domain deadline, payload and dedupe key.
6. Receipt and semantic application are recorded independently. A callback that arrives but reverts can not make the step VERIFIED.
7. If expiry elapses, enter the manual/permissionless transition path. Future callbacks become no-op idempotent acknowledgments after an already closed record; never charge the same exit twice.

Available callback flow depends on funding selected gas and API-funded gas-account bounds; define those values/failure records before execution. Market/liveness strategies are not claimed safe merely because Unichain Sepolia uses a known rollup architecture.[94]

## 9. External app/API path

`MergedPreEvmInput` and typed route bodies are UI-selection objects only. They do not directly swallow arbitrary LP/executor calldata.

For any optional Trading Stack deposit-input conversion:

1. Build exact source/destination token, amount, Uniswap pool version flags, priority and slippage/timing from a declared user request.
2. Obtain actual provider API admission through the user's selected key process. Do not request a secret in chat or documents.
3. Receive inspectable route quote/actions/signatures/typed data. Verify target chain ID and declared fee/priority fields; execute no unsigned privileged effect.
4. User signs an exact domain-safe intent through their wallet. Respond with `CREATED`, `SIMULATION_FAILED`, `SIGNED_NOT_SUBMITTED`, `SUBMITTED`, `CONFIRMED`, `REVERTED`, `FINALITY_UNKNOWN` as appropriate.
5. Only a read-back receipt plus actual pool token inventory changes demonstrates effect.

An internationally available provider route list is not Unichain Sepolia support proof; the researcher explicitly did not verify Unichain on an official supported-chains page. Keep optional conversion disabled until a genuine supported response proves the pair/pool/version path configured.[90]

Remote LP endpoints are available as documented future API targets. The current reference exposes a Unix `deadline` timestamp, typed permit signing and claim/increase/decrease owner semantics; record every request body, returned `requestId`/calldata and its execution separately. They need a dedicated signing/allowance test with actual sender/approver adapters. They are not the base knowledge path for direct router-owned hook positions.[59][45]

## 10. Canonical receipt identity and evidence hierarchy

`receiptId = keccak256(abi.encode(domain, chainId, poolId, epoch, gridHash, proposalDigest, receiptSequenceVersion))`.

A transaction blocker/future manual override may refer to the same epoch; `receiptId` is not replaced by incoming callback ID. Store independent transaction and call hashes in a merits/transport-block. Redact secrets where any comments include wallet/RPC information. Event binding, source snapshot hashes and final `VERIFIED_LOCAL`/`TESTNET` labels are separate fields.

Evidence precedence for observable application truth:

1. Canonical contract code/hash and authorized contract states/read receipts.
2. Actual raw protocol/hook events with previous/current tick and time evidence.
3. Correct replay of those raw events under an agreed deterministic function.
4. User-signed observed API flow/current external oracle evidence.
5. Optional subgraph or provider dashboard check.
6. Human documentation narrative.
7. Rendered chart/UI interpretation.

The latter cannot silently replace a mismatch in an earlier layer. Replayed identical swaps against a counterfactual allocation are labeled accounting-only; changed liquidity depth may change execution.[22][23]

## 11. Failure-state semantics

| Failure / evidence state | Aggregate/allocation | Valuation-dependent accounting | Proposed user exit | Display status |
|---|---|---|---|---|
| No valid q | No applied forecast/scored epoch; only prior whole set fixed before COMMIT may remain | No synthetic zero score; valuation/HWM remains separate | Not gated on q but unbuilt, may revert/unsupported | `NO_APPLIED_FORECAST` |
| Hook observation gap | No retroactive score | Dependent performance unavailable | Does not depend on occupancy, but not availability-guaranteed | `OBSERVATION_INCOMPLETE` |
| Stale mark | Freeze quote-dependent rebalance | Comparator/HWM/fee unavailable and unchanged | Mark-independent proposal, but may fail other support gates | `VALUATION_UNAVAILABLE` |
| Missing callback | Close pending/manual policy only | No fee mutation by callback status | No callback dependency stated; support and gas unproven | `AUTOMATION_PENDING` |


| Wrong callback caller/domain/epoch | No mutation | No mutation | Unaffected except required review | `AUTH_REJECTION` plus no receipt claimed |
| Duplicate close/callback | Idempotent no change | No second fee/cost credit | Idempotent/not doubled | `ALREADY_APPLIED` |
| Infeasible target amounts/tick rounding/dust | Preserve q; do not reshape it or create fallback positions. Return `ALLOCATION_INFEASIBLE` and no observation/application. Only the exact preconfigured prior whole position set may remain unchanged. | No valuation fee/HWM mutation | Proposed exit remains separate and subject to §7.1 gates | `ALLOCATION_INFEASIBLE` |
| Depositor cancellation/signature refused | No simulated broadcast | No asset mutation | No mint for canceled action | `SIGNED_NOT_SUBMITTED` |
| RPC uncertainty | No guessed effect | No invented NAV change | retry via known identifier/idempotent reads | `FINALITY_UNKNOWN` |

## 12. Out-of-scope on purpose

No mainnet operation, user keys, public API key claimed custody, distributed full optimizer, deep private FHE/coprocessor compute, stable APY calculation, cross-chain pool routing, position staking reward guarantee, unsolicited treasury trade/tax/legal claim or front running of newly predicted outcomes is included. If README, code or form language conflicts with that boundary, the documented constrained product must be corrected before it is presented as finished.

## Sources

[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[22] https://arxiv.org/abs/2607.06166
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[23] https://github.com/guglxni/STRATUM
[45] https://developers.uniswap.org/docs/api-reference/create_position
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[66] https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting
    > "After returning execution context back to `PoolManager`, the core contract checks that balances are resolved - nothing is owed to or from the `PoolManager`."
[69] https://developers.uniswap.org/docs/protocols/v4/deployments
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[90] https://developers.uniswap.org/docs/trading/swapping-api/supported-chains
[94] https://developers.uniswap.org/docs/unichain/technical-information/network-information
[104] https://docs.chain.link/data-feeds/api-reference
    > ": Timestamp of when the round was updated"
[105] https://docs.chain.link/data-feeds/l2-sequencer-feeds
    > "Implement a grace period to prevent mass liquidations or unexpected disruptions."
[163] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/README.md
[231] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
[234] https://github.com/Uniswap/v4-core/blob/main/src/libraries/Position.sol
    > "// positionKey = keccak256(abi.encodePacked(owner, tickLower, tickUpper, salt))"
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
