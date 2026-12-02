---
document: ensemble-lp-draft-project-idea
version: 0.1.0
state: draft local text only; not submitted, no verified character limit
---

# Draft Project Idea fields

> Local drafting aid only. This has not been pasted, posted or accepted. Actual form fields, remaining time, late registration/application route and character limits remain unverified. The project ID below was supplied by the project owner; it has not been checked against an organizer system from this repository.

## Project ID

```text
HK-UHI11-1317
```

Event and theme: UHI11, Active Management and Curation.

## Project Name

```text
EnsembleLP
```

## Project Description (proposed; not a product/performance claim)

```text
EnsembleLP is a proposed Uniswap v4 mechanism that turns multiple curators' forward-looking uncertainty into one shared liquidity allocation. Instead of receiving arbitrary calldata or assigning separate return-ranked strategy sleeves, admitted curators commit to probability distributions over five fixed tick-occupancy bins, then reveal them before a deadline. The period's prediction target is how much time the pool price will spend in each bin, not merely its closing price.

A relative logarithmic score compares each revealed distribution with the realized time-weighted occupancy histogram. Bounded exponential-weight updates translate calibration history into future influence. The system aggregates current valid forecasts and converts their shared distribution into ordinary static-fee v4 concentrated-liquidity positions through an authenticated router, subject to explicit inventory, tick-alignment, slippage and no-trade limits. Missing forecasts and infeasible allocations use a declared fallback rather than keeper-chosen ranges.

An afterSwap hook accrues elapsed time in the previously occupied tick bin, including the final no-swap interval before epoch close. Raw pool events, exact position identities, ownership, token balances, fee claims and settlement deltas are retained for reproducible evidence. Forecast calibration is never presented as LP profit.

The vault separately records actual two-token inventory, fees, cash-flow-matched passive-HODL reference returns, high-water marks and execution costs. Its shares represent an explicit two-token LP-inventory redemption claim—not automatic ERC-4626 single-asset compliance. Optional Chainlink data can supply checked external valuation marks; it is not the occupancy oracle. A current Reactive Network callback may schedule a later epoch close if live compatibility is verified, with an explicit manual/permitted recovery path and replay protection. Stale valuation data must not create a fee or block the designed proportional asset exit.

The initial evaluation would use one pool, five fixed bins, two synthetic curators and deterministic local/fork fixtures before any testnet transaction. The interface would make the causal chain visible: committed forecast, deterministic aggregate, actual v4 position update, measured occupancy, bounded influence update, separate economic accounting and auditable failure states. No superior yield, LVR elimination, current sponsor-prize eligibility or strategy-proofness is assumed.
```

## Deliberate shared synthetic input (if a supporting explanation is allowed)

```text
Bins: far-below, below, center, above, far-above
Alice initial: [0.10, 0.20, 0.40, 0.20, 0.10]
Alice deliberate change: [0.10, 0.15, 0.50, 0.15, 0.10]
Bob unchanged: [0.10, 0.10, 0.20, 0.25, 0.35]
Equal starting curator weights: [0.50, 0.50]
Expected target center mass: 0.30 -> 0.35
```

The code fixture labels these as mathematical inputs/outputs, not observed addresses, commitments, actual LP balances or a backtest result. Only Alice is edited. Under the current candidate allocator, these are reference-capital target weights, not guaranteed exact token/LP amounts after actual v4 fitting and inventory constraints. See [ALLOCATION.md](ALLOCATION.md).

## Corrections to historical form/memo, never a silent rewrite

- Two-token LP vault share ≠ ERC-4626 single-ERC20-underlying compliance unless a genuinely separate converter/wrapper is specified, implemented and verified. The updated current proposal deliberately preserves the actual two-token LP asset claims and redemption route[320].
- You cannot reuse old Reactive Network APIs / System Contract addresses from historic UHI code by assumption. Current Omni candidate request shape `requestCallbackV_1_0(config)` is different and remains an integration candidate with license/compiler/chain risks[8].
- Current Uniswap developer LP host is read as `https://liquidity.api.uniswap.org` with no version prefix, and current documented create-position field contains a discrete `1301`. It is a capability observation, not an API key, successful call or supported custom router-owned position/EnsembleLP service[45][58].
- Feature additions remain strictly utility-mapped rather than implied by sponsor brand. [ENTRY-GATE.md](ENTRY-GATE.md) is the missing-event-facts gate.
- Abstract/product safe feature language versus proven code/real test outcome; the updated draft carefully frames required implementation as future work. All empirical LP performance of the mechanism remains unvalidated.

## Intended review before any submission

1. Verify latest actual allowed text length and current form path/required fields.
2. User reviews the real mechanism and honest builder status; no past tar event references mislabled current.
3. Confirm the supplied Project ID `HK-UHI11-1317` against the organizer's current update and registration rules before any submission action.
4. 'Any test integration status copied later comes from exact onchain / test receipts and true current docs, never this draft's planned list.
5. Take any actual submission action separately. No invisible high-watermark/performance fee or active autonomous brand assertion from local fixtures.

## Sources

[8] https://github.com/KaushalGoud/curator-vault
[45] https://developers.uniswap.org/docs/api-reference/create_position
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
