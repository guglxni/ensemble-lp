---
document: ensemble-lp-security
version: 0.1.0
state: threat model for the implemented protocol; testnet-deployed, not independently audited, unsuitable for live funds
---

# Security, failure handling and limits

## 1. Scope and trust model

The essential trust boundary contains more than the hook:

```text
curator keys and known allowances -> commit/reveal domain
PoolManager -> hook afterSwap trace -> observation/score/allocation
Hook -> router -> unlock callback -> actual owned position/token balances
External mark -> valuation/reference accounting
Reactive origin -> request/callback sender identity -> destination application
Wallet -> transaction/Permit2 signature -> RPC receipt -> actual protocol readback
Vault inventory -> authorized two-token exit; independent of optional callbacks/marks
```

V4 core audits are inputs to reuse diligence—not audits of the proposed application code, which does not exist.[222][223] All support from upstream `MIT`/`Apache`/`BSD` or restricted licenses must be tracked at exact file/source commit—never inferred from a `open source` phrase.

**Current disposition:** research specifications only, `rho=0`, synthetic/local test assets, no live user money, no automatic mainnet custodian claim, no verified project API credentials, no known deployed contracts or target-data authorization.

## 2. Meaning of caller, actor and owner authority

### Uniswap callers

- `beforeSwap`/`afterSwap` must trust only the configured actual PoolManager through `BaseHook`/equivalent verified code. Validate `key.toId()`, fixed `PoolKey`, hook-address low-bit flags and immutable versions. A correct permit string is not what makes an arbitrary pool legitimate.
- `EnsembleRouter.unlock()` authorizes only the intended Hook or Vault entrypoint and pending operation. Its paired `unlockCallback()` only accepts the real PoolManager.
- `PoolId`, `epoch`, action kind and `pendingOperationDigest` must match before any arbitrary dispatch can happen. In v0.1 there is **no generic target/call-data dispatch** to curators, keepers, models or callbacks.
- Core position ownership must be exact: source documents describe position lookup/updates hashed from owner+salt and aligned via `PositionInfoLibrary`. Verify code at pinned revision, then prove router address/salt math before assigning fees or claims.[234][163]
- `modifyLiquidity` and `collect` cannot be treated as equivalent. Removing liquidity/claiming collected fees/changing how deltas are settled are separately authorized behavior and inventory events.
- Hooks called by known external swappers must ignore any caller-supplied y/reward data pool counter or external price embedded in `hookData`. Last tick/time stored onchain is the only selected observation seam.

### Curators and governance

- Identity is the actual authorized wallet **for this current pool/epoch/roster hash**, not a curator username that may be shared across links/evidence.
- D0 is bounded/allowlisted, not a proved permissionless anti-Sybil mechanism. `C ≤ 8` is an engineering bound, demo `C=2` and not a supported-path/gas claim until execution proves it.
- Curator address must be literal and well-formed. Never recover another curating identity from UI, arbitrary commitment or reveal calldata.
- Current valid-score weight updates happen only to qualifying current reveals; missing reveals stay unscored. Distinguish preserved raw historical influence from normalized influence among the current valid reveal cohort. The two-current-reveal fixture has exact normalized `w_A`, `w_B` of one total; other partial cases must document cohort normalization and reservation/gas constraints without silently penalizing non-participants in a hidden way.
- Roster changes must be serialized between epochs with explicit weights/admission policy, a new rosterHash and preserved evidence/version. A curator cannot leave/reenter to erase history or dilute another member via identity spam.
- Curator influence has an operational max through roster/caps/loss clipping. It is not unlimited voting rights, arbitrary wallet call authority or access to user withdrawal assets.
- Canonical missingness is the persistent full-roster `P_i` policy in [MATH.md §4.5](MATH.md#45-missingness-inactivity-and-identity): missing members retain exact stored weights; only valid members' q and score participate; only valid-member weights update. Test 0/1/2 valid, consecutive missing/re-entry and full-roster sum invariance.
- Any owner configuration actions (feed, keeper, cap, passive setting) happen only under declared allowed version/time period; a questionably trusted admin cannot choose a validator scheme or mark based on real outcomes.

### Automation callers

The callback proxy address, full event/selector/topic, `chainId`, intended recipient, pool, epoch, phase, `requestKey`, `permittedAction` and payload must all match. A known proxy with arbitrary payload is still arbitrary authority; tie the operation's digest to a currently open pool history. “Current library looks supported” isn't an unbounded event monitor.

Supplying `untrustedBytes` and an authentic caller must not resolve to a helpful but unauthorized intent. Adapter applies fixed-intent logic only. Callbacks cannot construct complementary “post duration” values or award an earlier prediction a retrospective history.

## 3. Availability and callback threat matrix

| Threat / evidence state | Required response | Failure if handled wrongly |
|---|---|---|
| No `afterSwap` calls because actual pool did not trade | If a successful `ALLOCATION_APPLIED` origin and valid start/end ticks exist, assign the full ACTIVE interval from `startingTick`; keep y valid | Confusing no swaps with missing observations or zero duration |
| Any afterSwap during COMMIT/REVEAL or before successful apply | No accrual; uninitialized timestamp remains unavailable, never zero | Leakage of preforecast/preallocation time into y |
| Missing valid q | No applied forecast or scored epoch; preserve only a prior whole position set fixed in immutable epoch config before COMMIT; otherwise apply no position | No synthetic zero score/fabricated occupancy | Exit remains separately proposed and may be unsupported/revert; no availability guarantee | `NO_APPLIED_FORECAST` |
| Expected actual swap events absent from onchain observer | `OBSERVATION_INCOMPLETE`; reconstruct offchain raw protocol evidence if legitimately exported, preserve origin | Fabricating tick time using close prices or what should have happened |
| Very late closure | Cap old histogram at fixed `endsAt`; preserve late interval outside old score | Using completion wall clock to extend/reweight result |
| Reactive callback never submitted or out of funding/gas | Expose pending state, wait declared grace, use allowed local/manual fallback | `Automation success` based on a poster's claim or endlessly locking user assets |
| Callback request valid but target reverted | `RECEIVED_FAILED_APPLICATION`, successful callback transport not `APPLIED` | Single receipt falsely presented as successful liquidation or fee charge |
| Wrong chain, proxy, contract, pool, epoch, action, payload or dedupe key | No economic or forecast mutation; emit rejection evidence | Identity replaced with a generic accepted callback signal |
| Duplicate callback | Idempotent already-applied receipt, no double fee/claim/observation | Multiplication of perimeter cash flows or fees |
| Manual fallback wins race with later callback | Later message explicitly already applied and no mutation; preserve both receipts | Reopen of finalized epoch without new generation |
| First delayed markout reference is unavailable | Keep only exact observation pending; optional signal marks missing explicitly | Filling value with latest spot, truncating old periods, or deducting imagined markout losses |
| RPC request/receipt unavailable | `FINALITY_UNKNOWN`, query/reconcile by submitted identity and chain; avoid double broadcast | Treating plausible revert/positive recognition as fully settled |
| Operator key unavailable | Block local operator-only path; use permitted manual withdraw/fallback | Inferring user asset control from server credentials or releasing signing-gate |

The current Reactive Omni candidate path uses a differently shaped current configuration/request method than older projects. Test its exact current interface and separately retain its rights gap before any network product integration.[7] Older UHI callbacks or hardcoded 0x system addresses are not portable semantics just because the network has the same name.

## 4. Oracle, denomination and valuation risks

**Chainlink's proposed role is independent external valuation and reference marks, not prediction, after-the-fact occupancy resolution, or current LP ownership.** Use official current feed-address selection on target network, checking pair meaning independently from project descriptions.[106]

Required independent guards:

- the target RPC chain matches 1301 in the candidate;
- expected contract matches exact official current `feedAddress` and pair/base/quote;
- ABI calls and RPC fields are actually returned with correct length/types, rather than a zero fallback being quietly decoded;
- `answer > 0`, present meaningful decimals, exact answer/base/quote unit conversion;
- `answeredInRound >= roundId`, not an outdated/incomplete round;
- `updatedAt <= observed current time` and `observedAt - updatedAt <= configuredFreshness`;
- `current priceSource`/`round timestamp`/`feed chain` and intended catchup time are all retained;
- independently identified L2 sequencer availability with applicable grace policy,[105]
- Expiry/failure blocks valuation-dependent fees/gated rebalances and leaves exit pricing mark-independent; the proposed exit still may revert/return unsupported for source, claim, funds or gas limits.

Do not infer active returns by choosing WETH/USDC pool spot rather than an ETH/USD-style feed because that mark looks better. Note when a stablecoin is common accounting quote versus depegged price—it isn't USD by name. Individual decimals, safety ranges and feed classifications are direct code paths, not presentation scalings.

If external pricing is stale after configured deadline, no performance/carry/incentive can be calculated from old *known* record. Safe action means stop associated calculation, not financial capital safety or price-insensitivity.

## 5. Incentive and market threats

### Endogenous observation/self-trading

A curator able to self-trade is also able to influence pool ticks and observed y. This is a genuine incentive problem and potentially intentionally gaming tick time/moving center. Commit/reveal cannot remove later flow influence; little choice of module addresses will do so either.

Needed controls/experiments:

- actual role/eligibility plus activity flags and bounded capital/influence rather than unlimited forecaster economic rewards;
- preserve blocker-style observation dimensions including moving into predicted bucket even if trade is unprofitable individually;
- with/without curator-flow pressure tests and identity-permuted null;
- compare polymorphic/co-curator trade vs fixed-passive null;
- never claim truthfulness from the log score properness or online update alone.

### Fee/volume/cost malpractice

A correct occupancy forecast does not predict volume, MEV costs or competitor position supply. Tick occupancy `%` doesn't mean “percent actively earning fees”; actual in-range period, total active liquidity and owned fee share must be measured. A defensive fee or oracle flag is not a guarantee against LVR or bad realized trading returns.[12][22]

### Reveal/commit manipulation

- Commit must bind the *opening reference grid*—a curator cannot reveal using a different grid that favors q eligibility.
- Default D0 commits are immutable; no late edits or overwrite based on interval behavior.
- Reveal can happen only in its defined window, with precise block timestamp ordering. Front-running a reveal isn't proof of privacy; all input data becomes public.
- One curator or an LLM service entering same q through many addresses cannot be declared independent or honest merely because weights are bounded.
- Missing reveals/evidence must not be replaced by median-of-other forecasters, last floor-normalized q or `0` score. The fallback and data state code makes this explicit.

### Aggregation and privacy

A weighted mixture of uncertainty forecasts is not a behavioral *robust optimizer* or consensus of rational LPs. Optional future gamma/concentration/density derivative formulas need economically matched evidence gates rather than becoming knobs at result time. Protocol parameter corruption includes changing epochs, `rosterHash`, `eta/tau/D`, basis of S and rounding rules mid-comparison.

## 6. Integer, rounding and invariants

Fixed-point math rules are not optional cleanups:

1. Use exact integer WAD vector length and application-known bounds; compile at exact configured compiler/evm dependencies.
2. Solidity `int24` tick behavior, spacing and `TickMath.MIN_TICK`/`MAX_TICK` require negative-floor care; no `assert` hides unsafe casting.
3. Time counters have overflow/cutoff/monotonic bounds. `uint64` packing/conversion and tiny interior grid endpoints need dedicated corner tests.
Do not create or fabricate a fixed proportional gas-fee estimate here: actual worst-case gas at `K=5`, token-transfer and PoolManager settlement cases must be measured on the eventual exact selected version before user funds. The position math describes proposal units/bounds, not a safe execution-cost budget.
5. Bounds/errors are rejected, not `min(uint256, ...)` coerced to a calibrated correct q, duration or fee.
6. Signed negative log score inputs, reference zero, missing y, clipped loss and high/low exponent domains are explicit numeric-test cases.
7. Any log/exp approximation must reproduce tested reference values within declared integer error; never “close enough” for lender denominator, minted fee shares or treasury transfer.
8. Weight normalization and probability normalization use the separately documented algorithms. Wrong unit precision or wrong Hedge sign must fail the regression suite.
9. Uniswap variants' settled deltas and ERC-20 balances are signed and actual. Floor/ceil direction must avoid inflating user entitlements and underestimating obligations.
10. No fee formula/ABI/mint or HWM transition is selected; `rho=0` is active. An unavailable NAV is not zero. Bounds/errors must reject unsafe denominators and overflow in any future explicitly approved accounting rule.

A unit-test faked by `vm.assume` or mock-only returning `true` is not a meaningful counterexample. A fuzz issue reproduce it with the recorded minimal vector and test target/launcher.

### 7. Risk-ranked inventory/control matrix

| Risk | Specific guard |
|---|---|
| Actual ERC20 balances misassigned | Router/vault account separately; calls authorized; inventory within epoch/token provenance |
| Owned fee growth vs global pool state | Attribute claims to exact `(poolId,router,lower,upper,salt)`; never use global fee growth as a local asset |
| Exit fee is counted twice | Separate actual `PositionReductionOut_{i,j}` from `PositionFeePay_{i,j}=floor(B*AttributableFeeBefore_{i,j}/T)`. Reconcile `PositionExitPay_j=Σ_i(PositionReductionOut_{i,j}+PositionFeePay_{i,j})` to exact pinned source output. Excess current fee stays for continuing holders; exclude in-flight principal/fee from pre-exit free cash; previously collected fees count as free cash once. If exact source cannot decompose/attribute, revert/unsupported. |

| Oracle and spot price mismatch | Keep mark source/time explicit; mark not chosen for narrative |
| Active pro-rata exit misses or double-counts a position | Reduce/collect every bounded recorded router-owned position in deterministic order, pre-exit share denominator; atomic revert on any error and read back remaining liquidity/cash/claims |
| Exit pays positions but omits idle cash/non-position claim | In one atomic flow pay actual position outputs and separately `floor(B*NetCashClaim_j/T)` per token from pre-exit free cash/actually collected attributable non-position claims less only named obligations; unsupported/uncollectable claim or insufficient funds reverts |
| Last shareholder leaves unenumerated core position/free-cash claim | B=T requires every position reduced/collected, supported residual assets and obligations settled; shares zero only after no omitted router-owned position/claim remains, else revert/unsupported |
| Observation applies at zero exclusive duration | Bind positive fixedCloseCap before COMMIT; require commit<reveal<fixedCloseCap, positive duration, strict now-before-both deadlines and checked end=min(now+duration,fixedCloseCap)>now before ALLOCATION_APPLIED |
| Depositor flow changes / inception scale mismatch | Require actual S0>0, identical actual/passive opening basket and syntheticBenchmarkShareSupply0=S0; total NAV is basket value, per-share NAV is basket value / synthetic shares; exact atomic flows use pre-flow passive NAV/share, no supply multiplier/duplicate transition, invalid marks => unavailable[316] |
| HODL benchmark doubles asset | Synthetic basket/shares/NAV/NAV-per-share are reference-only; none increases pool/token balance or withdrawal entitlement |
| Markout deducted from NAV twice | Keep signed-delta pool-perspective markout diagnostic separate from NAV/fees; reconcile inventory moves and fees, never subtract the same later-price movement twice |
| Repeated shareholder income fee | One `(epoch,generation)` crystallization guard; no HWM/fee mutation unless common-inception, exact flow/mark and separately approved fee-rule gates pass; `rho=0` remains base |
| Operator cost charged without outflow | Record real reimbursement/exposure path; operator-paid gas is reported separately from treasury inventory cost |
| **Risk perimeter:** the proposed exit is specified for all phases without oracle/score/callback dependency, but it is not implemented or guaranteed available. If `K>5`, required attributed claim is uncollectable, selected-source principal/fee accounting does not reconcile, or funds/settlement are insufficient, the whole transaction must revert or return explicit unsupported; do not silently omit. Gas/stack profiling at actual bounded K and exact pin is a prebuild user-funds gate. See [docs/CONTRACTS.md §7.1](docs/CONTRACTS.md#71-exit-algorithm-and-bounded-support-policy). |
| Limited periphery compatibility | Resolve exact owner/signature/position variant before moving quantities via PositionManager, universal router or LP API |

Two-token LP shares are **not automatically ERC-4626 compliant**. Use actual two-token deposits/exits or a separately specified one-asset conversion. Never claim that inventory units are a single asset because `totalAssets()`/`asset()` is convenient in a filename.[320]

## 8. External signatures and secret handling

- No public docs output must contain wallet private key, RPC URL credential, provider API key, reveal salts in local private directory or organizer Project ID-entered details without user approval. Project ID remains unknown here.
- `.env*`, `.ensemblelp-private/` and connected secrets are explicitly excluded. The wallet signer/interactive `cast wallet import` pathway belongs to the user's local operation. There must be no passphrases/key collection in agent sessions.
- Cache/tracing/broadcast outputs may still include addresses, nonces, permit payloads, cookies or user IP/profile. Redact only at explicit layer without pretending anonymized onchain curators are anonymous people.
- Sign actual EIP-712/permit domain with verified chain, contract, spender, amount, nonce and deadline. `/lp/approve` or check-approval can't be conflated with signature-authorizing arbitrary liquidity or inventory operation. Review exact returned typed data inputs from current provider rather than using the raw JSON as a wallet signed blob without authority.
- `provider x-api-key` belongs in a user-controlled local variable file; don't include a real token in shell history or rendered source/captures. Use environment variable names in reproducible commands and verify API keys after explicit user provisioning.
- Plaintext EvoVec fixtures and t1/t2 in code are explicitly public sandbox input; they are not secret salt and never reused for anything privileged.
- Arrays with `predSource/filepath` in raw evidence point to source pages and not home-folder file links containing secret tokens.

## 9. Risk-ranked build blockers

| Bounded two-token exit | If implemented, reduce every recorded owned position pro-rata and separately pay only source-proven position-reduction principal, attributable current-fee entitlement and pro-rata pre-exit free cash/supported non-position claims net of named obligations. The selected pinned direct-core path must reconcile atom units; no oracle/score/callback gate is proposed, but exact source/claim support and K<=5 gas are unverified, so no exit availability is claimed. | Silent claim omission, future-share funding, double-counted principal/fees/cash, or shares zero while assets/claims remain unsettled |
2. **CRITICAL — authorized close action/selector/domain and dedupe** across manual and Reactive, including callback received versus successful application.
3. **CRITICAL — per-share/mark bookkeeping and reference/cost perimeter**, including fee mint math and no double count or phantom liquidity.
4. **HIGH — fixed-point tick occupancy/q/log/exp implementation.** Real protocol floor/negative ticks, all endpoints and exact WAD residual logic before use.
5. **HIGH — hook selection/mining/additional setting hooks.amountDeltas/token owner semantics**, exact API revision and actual fork calls.
6. **HIGH — oracle pair/decimals/source current readiness and second chain Sequencer Status** before any valuation-dependent effect.
7. **HIGH — sponsor library license/compiler compatibility**, including license-unknown source adoption and `>=0.8.29` Omni interface versus core 0.8.26.
8. **MEDIUM — quiet consensus/endogenous forecast manipulation, time/count gaps, MEV, competing liquidity assumptions**, which require disclosure and market experiments not cosmetic patches.
9. **MEDIUM — evidence replay consistency/redaction/visual record mismatch**, where the danger is correctness communicated over the physical signal.
10. **PROCESS — product license choice, exact source dependency resolution, public repo creation, API admission, public/signing keys, deployment and event eligibility all still unapproved/unverified.**

No issue above is “fixed in this pack”; it's a specification target reviewed for completeness. The actual evidence of a fix must appear with a source hash and test output in the future project revision.

## Sources

[7] https://github.com/Manuel-dev01/darwin
[12] https://arxiv.org/abs/2208.06046
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[22] https://arxiv.org/abs/2607.06166
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[105] https://docs.chain.link/data-feeds/l2-sequencer-feeds
    > "Implement a grace period to prevent mass liquidations or unexpected disruptions."
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
[163] https://github.com/AtriumAcademy/UHI-Hook-Data/blob/main/README.md
[222] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/docs/security/audits/OpenZeppelin_audit_core.pdf
    > "The initialization of a pool can be front-run."
    > "Front-Running Pool's Initialization or Initial Deposit Can Lead to Draining Initial Liquidity"
[223] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/docs/security/audits/TrailOfBits_audit_core.pdf
    > "Security assessment projects are time-boxed and often reliant on information that may be provided by a client, its affiliates, or its partners."
[234] https://github.com/Uniswap/v4-core/blob/main/src/libraries/Position.sol
    > "// positionKey = keccak256(abi.encodePacked(owner, tickLower, tickUpper, salt))"
[316] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
