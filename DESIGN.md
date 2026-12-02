---
document: ensemble-lp-design
version: 0.1.0
state: proposed UI and evidence design; no application was rendered
---

# Design: make the mechanism visible without manufacturing success

## 1. Main message

**"Several uncertain curators shape one shared allocation; the system records what they predicted, where capital actually sat, and what the pool really did."**

The product must not look like a yield dashboard first. Calibration, inventory and automated completion are three distinct proofs. Typography/control names should carry those differences naturally so a smart-contract context is not needed to understand the consequence.

This is a text-first specification. Nothing has been implemented or rendered by a browser. No host UI, sponsor brand, logo or prize-shape endorsement is implied.

## 2. Shared example, consistent everywhere

Five bins: `far-below`, `below`, `center`, `above`, `far-above`.

| Named fixture forecast | 0 far-below | 1 below | 2 center | 3 above | 4 far-above |
|---|---:|---:|---:|---:|---:|
| A initial | 0.10 | 0.20 | 0.40 | 0.20 | 0.10 |
| A deliberately edited | 0.10 | 0.15 | 0.50 | 0.15 | 0.10 |
| B unchanged | 0.10 | 0.10 | 0.20 | 0.25 | 0.35 |
| Expected 50/50 ensemble before change | 0.10 | 0.15 | 0.30 | 0.225 | 0.225 |
| Expected 50/50 ensemble after change | 0.10 | 0.125 | 0.35 | 0.20 | 0.225 |

Only Alice's vector changes. Bob and all other inputs stay the same, and `priorWeights = [0.50, 0.50]`.

**Input event:** A replaces 40% centre with 50%, paying for the probability mass by moving 5% out of each of her adjacent bins.

**Expected mechanism outcome:** target centre mass moves from 30% to 35% with the equal starting weights.

**Unanswered on that screen:** was the resulting position created? How much price time followed? What capital/fees/gas/inventory were affected? Did either relative return index grow?

A preview must read `computed synthetic target; not a transaction`. Actual target versus actual v4 position is a later matched record from a mined `AllocationApplied` event.

## 3. Information architecture

### Panel A — Forecast and input quality

- Header: epoch, exact pool ID with copy action, reference tick, bin range/tickSpacing, windows current time, commit/reveal deadline and source config version.
- Each curator row has **all five** vector fields and add/removal fragments that preserve exact distribution mass. Show the submitted vector not only a pretty probability graph.
- Commit/reveal status, public wallet/identity, recorded prior influence, whether the input is valid current evidence and a digest copy. A curator label hides neither raw identity nor commitment.
- An explicit generator block: `Expiration/commit deadline`, `time horizon`, `gridHash`, redaction reminder for the unrevealed random salt.
- The “hash intent” output explains what the user is signing; no silent connect/sign/group form.
- Accessibility: editable text values beside visual controls, non-color validity indicators, keyboard focus and semantic invalid-field labels.

### Panel B — Actual shared allocation

Column and header contents are explicit versions:

```text
Target weighted q — mathematical probability mass
Actual selected ranges — exact lower and upper tick bounds
Actual managed liquidity — by position key and amount
Actual token0/token1 inventory — with decimals and unit meaning
Allocation execution — current request, transaction hash and readback state
Passive fallback — highlighted when it replaced no valid/infeasible forecast
```

**Never label target q 35% as 35% of tokens, fees, active liquidity or TVL.** q is a forecast distribution of future time occupancy. The adapter's target allocation may have its own mass/position representation and needs its own header/units; target weights/actual position ratios should not silently collapse into one unit. Exact tick/PoolKey/liquidity attributes come from actual v4 methods at build time.[16][76]

Show the selected PoolKey and quote base specifications at inspection, plus a link to its exact Pi code check. Pair labels are for humans; currency sorting uses the actual token addresses, no fluent textual renaming.

### Panel C — Observation timeline

Each sampled interval:

```text
[block/time range), previous tick, bin assigned, elapsed seconds,
event/receipt identity, post-swap tick, source, reconstruction status
```

Do not draw the tail probabilities away to make the center look nicer. Include zero-swap period coverage and show both finite-edge values. For pending time/missing data, draw a gap not a filled path.

**Source tab:** if source is `ONCHAIN`, provide exact hook counter/pool/log boundaries; `REPLAYED` shows an auditable derivation and attempts that failed; `SYNTHETIC` is a declared fixture. Never pass reconstructed data as live manual measurements.

### Panel D — Calibration with concrete score provenance

- Current relative logarithmic scores in nats, reference distribution, `eta`, `tau`, loss clip `D`, exact cutoffs and roster hash.
- Time-occupancy actual observed y and total time. “No trades, valid occupancy” and “missing observation” have separate messages.
- Current↔prior influence, exact input identities, expected score formulas, record state.
- Brier/terminal-price scores are not substituted into the primary chart. If studied add a labelled **different task** panel.
- If fixed-point quantization differs from offline Decimal, show its code/rounding policy—not rounded percentages hiding a failing WAD equation.

### Panel E — Vault economics and decision

Show raw component layers, not an invented aggregate APY:

| Group | Required visible fields |
|---|---|
| Actual inventory | token0/token1 balances, owned named position(s), collectable fees or unresolved fee attribution |
| Mark source | feed/base/quote/answer/decimals/round/freshness, independently captured sequencer state and timestamp |
| Actual per-share value | before and after identical external flows and realized transaction costs, with a shared mark |
| Reference(s) | HODL/matched flow index, optional passive LP index, defined capital/normalization and independence from actual token entitlements; no benchmark is an exit asset |
| Fee policy | `rho=0` initial disabled state, HWM state, any future minted fee shares and provenance under correct post-mint formula |
| Cost | actual inventory-borne vs external operator gas, slippage and declared unidentified/unavailable items |
| Execution | current phase, manual/reactive/blocked/succeeded state, timeout and response route |

The external Uniswap LP guide is a general alternative-workflow reference, not an EnsembleLP path. It does not define ownership or fee recipient for the selected direct router-owned core positions and cannot establish actual vault economics. Any non-core UI/API fee value must be separately sourced and reconciled to the exact router+bounds+salt position before it could be shown as an attributable component.[44][239]

### Panel F — Evidence and incident controls

- `Replay raw events`, `Compare fixture`, `Receipts`, `Inspect adapter`, and `Exit / Recovery` are separate controls.
- Any external wallet action says exactly what transaction/permit is proposed; simulation failure isn't a green badge.
- `callback received` and `contract state updated` have timeline nodes of their own.
- A failure injection channel used on a local/fork network reads "test fault injector"; it cannot represent a real missed oracle/network outage without the event.
- `Exit` presents actual proportional token0/token1 estimates/route under the controller, minimum amounts and limits. Where optional conversion into one token exists, transform is an explicit separate wallet-approved route, not hidden by an ERC-4626 badge.[320]
- Distinct copy/deep-link controls include actual committed/pool/epoch evidence once instantiated. URLs remain explicit and clipboard labels identify the actual fragment.

## 4. Event states and presentation

| Actual state | UI heading | User can reasonably understand |
|---|---|---|
| IDLE | Ready to open a new forecast period | Awaiting opening configuration/user signature |
| COMMIT | Commit anonymously held vector before window closes | Prediction commitment, not already deployed allocation |
| REVEAL | Reveal for aggregation | Some q are not admitted until validated; nonrevealed remain outside current portfolio normalization |
| ACTIVE | Aggregate allocation applied; observe until fixed end | Position exists only if actual apply receipt proven; measure source/raw logs |
| CLOSING | Epoch ended; completing inventory/marks/markouts | Pending callback is not false stop and not forced perfect price |
| FINALIZED | Completion record available | Doesn't mean profit, advantage or audited security |

Do not encode large protocol state with low-contrast colors only. Provide exact text status plus consistent simple icon/meaning. Rate limiting, RPC finality-unknown and API credential admission must each says why unavailable, not collapse into “error.”

Explicit supplementary status:`PASSIVE_FALLBACK`,`OBSERVATION_INCOMPLETE`,`VALUATION_UNAVAILABLE`,`AUTOMATION_PENDING`,`MANUAL_RECOVERY`,`AUTH_REJECTION`,`ALLOCATION_INFEASIBLE`,`SIGNED_NOT_SUBMITTED`,`FINALITY_UNKNOWN`.

## 5. Visual direction as text requirements

- Dense, calm technical console, not casino gamification. Neutral dark or light theme with a readable high-contrast primary surface. If product has theme variables, use them; don't invent a separate sponsorship brand system.
- Accent A for Alice/influence, B for Bob/influence, actual y as a clearly distinct neutral-or-bracket color. Pair with labels, line styles/patterns and a legend. A strong yellow should be “notice”, not “positive APY”.
- Use spacious grouping around forecast→allocation→truth→economics. Avoid a summary chart with meaningless combined “Score” gauges.
- Time and identity/tranche cells use tabular numerics; user-editable q values have valid decimal text not rounded chart percentages only.
- Desktop/wide and mobile must be exercised once code exists; no unsupported viewport claim in screenshots.
- For tiny textual probability vectors provide plain `Copy q`, `Copy ABI digest`, `Copy transaction ID`, accurate copy notifications and `External explorer` only using a generated actual chain identifier/tx.

## 6. Minimal future screens

1. Curator forecast grid, commit and opened grid reference.
2. Combined allocation + exact actual range/execution table.
3. Tick-time observation/replay board.
4. Calibration event and historical score/influence table.
5. Inventory/flow-return/reference/maturity panel.
6. Stale mark / missing callback case; operator recovery and controlled exit.
7. Replayable EpochReceipt download/manifest with transaction hashes and evidence limitations.

These screens are not seven separate products. Build one continuous vertical loop first, then underlying diagnostics under expandable expert panels. Feature and sponsor logos may appear only at a live evaluated, causal integration not as decoration or unverified organizer honors. Documentation paths are under [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## 7. Copy that is and is not acceptable

| Use | Avoid |
|---|---|
| "Alice's centre occupancy forecast is now 50% rather than 40%." | "Alice predicts a 50% yield." |
| "Target centre allocation moved from 30% to 35%; apply status: [observed/pending]." | "AI engineered a 35% net profit." |
| "Pool price spent X seconds in bin; see actual tick/time intervals." | "The strategy was economic X% of the time." (unless unit is explicitly measured and named) |
| "A's current relative log score was higher than B's." | "A outperformed the market." |
| "Current actual NAV/mark may be unavailable." | "Portfolio health: normal because feed request succeeded." |
| "An authenticated callback triggered the local close; receipt ready." | "Reactive atomically settled the earlier swap." |
| "Two-token shares, explicit actual inventory redemption." | "ERC-4626 single-asset LP vault."[320] |
| "Observed locally / observed testnet / not measured." | "Production-safe, audited, guaranteed." |

## 8. Completed versus future

This file contains planned product presentation. The computed numerical reference currently available is the [math fixture](./research/integrator/math-fixture.json). No video script, screenshot, HTML UI or time-in-chain outcome is presented as an executed EnsembleLP interaction. The design-led outline and run checks, instructions for test-fault visibility and actual performed steps are in [docs/DEMO.md](docs/DEMO.md), [../TESTING.md](TESTING.md) and [EVIDENCE.md](docs/EVIDENCE.md).

The generated Sources block remains untouched; visible [320] still carries the old malformed ERC URL. Parent renderer must regenerate it from the corrected master record before delivery.

[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[239] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/PositionManager.sol
    > "function modifyLiquidities(bytes calldata unlockData, uint256 deadline)"
    > ") internal virtual onlyIfApproved(msgSender(), tokenId) {"
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aec0af98ad061ab8928dc15d/ERCS/erc-4626.md
    > "Tokenized Vaults with a single underlying EIP-20 token."

## Sources

[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[44] https://developers.uniswap.org/docs/api-reference/claim_fees
[59] https://developers.uniswap.org/docs/liquidity/overview
    > "Filling is a fundamentally different activity from LP provisioning."
[76] https://developers.uniswap.org/docs/protocols/v4/guides/state-view
    > "Use StateLibrary within onchain contracts and use StateView with an RPC for frontends and analytics."
[239] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/PositionManager.sol
    > "function modifyLiquidities(bytes calldata unlockData, uint256 deadline)"
    > ") internal virtual onlyIfApproved(msgSender(), tokenId) {"
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
