# Strata
![Tests](https://github.com/Mattboss10/Strata/actions/workflows/test.yml/badge.svg)

A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle — an attempt at mitigating loss-versus-rebalancing (LVR) without hardcoding a single static fee.

**The honest finding, up front:** no fee-only mechanism fully covers LVR. Across the backtest in this repo, the best dynamic configuration recovers at most ~15% of realized LVR as fees — the rest is structural cost that a fee alone can't reach. What it does do is capture most of the LP protection of a permanently-high static fee while charging retail flow roughly 46% less on average. This is a fee-scheduling improvement, not an LVR solution.

Strata has two components:

- **`SignalOracle.sol`** — a round-based commit-reveal oracle. Participants stake ETH and commit to a hidden value, reveal it, and the contract aggregates revealed values into a reputation-weighted signal. A settler later posts the realized outcome; accurate reporters are rewarded from a slashed-stake pool, inaccurate and non-revealing reporters are slashed.
- **`LvrFeeHook.sol`** — a `beforeSwap`-only Uniswap v4 hook that reads the oracle's current signal and computes `fee = clamp(BASE_FEE + signal, MIN_FEE, MAX_FEE)`, applied via `OVERRIDE_FEE_FLAG`. If the signal is older than `MAX_SIGNAL_AGE`, the hook falls back to `BASE_FEE` rather than acting on stale data.

Fee bounds (in hundredths of a bip, matching Uniswap v4's fee units):

| Constant | Value | Percentage |
|---|---|---|
| `MIN_FEE` | 500 | 0.05% |
| `BASE_FEE` | 3000 | 0.30% |
| `MAX_FEE` | 10000 | 1.00% |

## Live on Sepolia

| Contract | Address |
|---|---|
| `SignalOracle` | [`0xa9b2237efefe732543008609af6647132296302a`](https://sepolia.etherscan.io/address/0xa9b2237efefe732543008609af6647132296302a) |
| `LvrFeeHook` | [`0x53b1b0a39eb0d674a2d8daa8d99c4ffa476bc080`](https://sepolia.etherscan.io/address/0x53b1b0a39eb0d674a2d8daa8d99c4ffa476bc080) |
| `MockERC20` (token0) | [`0xd46836eab8ed37c8a157e5668764b0549d9f2ff8`](https://sepolia.etherscan.io/address/0xd46836eab8ed37c8a157e5668764b0549d9f2ff8) |
| `MockERC20` (token1) | [`0x115f0e0648ccb0a6d936cfcec1445a9d7ec53c9b`](https://sepolia.etherscan.io/address/0x115f0e0648ccb0a6d936cfcec1445a9d7ec53c9b) |

These were exercised end-to-end through a full commit → reveal → aggregate → settle cycle. After settlement, `previewFee()` on `LvrFeeHook` moved from the base **3000** (0.30%) up to **4500** (0.45%), reflecting the oracle's revealed signal of 1500 added to `BASE_FEE`. The hook's `previewFee()` will currently read back `3000` if you check it — that's the staleness fallback correctly kicking in, since the demo signal is well past `MAX_SIGNAL_AGE` (1 hour) at this point; it isn't a contradiction, it's the safety mechanism working as designed.

## Architecture

Two contracts, deliberately decoupled:

- `SignalOracle` has no knowledge of the hook or the `PoolManager` — it only tracks commit/reveal/settle state and reputation. This removes any same-block manipulation vector between a swap and an oracle round; a round's cadence (commit window → reveal window → settlement) is measured in minutes/hours, far slower than a single transaction.
- `LvrFeeHook` only ever calls `getCurrentSignal()` (and `lastSignalUpdate()` for staleness) on the oracle. It implements `beforeSwap` only — every other `BaseHook` permission, including both `*ReturnDelta` flags, is disabled. The fee computation itself is a single storage read plus a clamp, on the order of ~2.5k gas beyond the base hook call overhead.

The additive fee formula (`BASE_FEE + signal`) is intentionally simple and explicitly not calibrated against real volatility data — see [Known Limitations](#known-limitations). The clamp to `[MIN_FEE, MAX_FEE]` is the part that's load-bearing for safety: whatever the signal says, the fee can never leave that band.

## Security

Hardening measures in `SignalOracle`:

1. **Pull-payment withdrawals** — `settle()` only credits a `pendingWithdrawals` balance; ETH is only ever sent out via an explicit `withdraw()` call, not pushed during settlement. Removes reentrancy and griefing-by-revert surface from settlement.
2. **Zero-participation liveness** — if a round aggregates with no revealed values, the aggregate carries forward the previous `latestSignal` instead of zeroing it out, so one empty round can't force the hook to `BASE_FEE` through a bad signal rather than the intended staleness path.
3. **Staleness fallback** — enforced in `LvrFeeHook`, not the oracle: if `lastSignalUpdate` is older than `MAX_SIGNAL_AGE`, the hook ignores the signal and charges `BASE_FEE`.
4. **Two-step settler rotation** — `proposeSettlerRotation()` (current settler only) followed by a separate `acceptSettlerRotation()` (new address only), so the settler role can't be handed to an address that can't act on it.
5. **Slash-pool redistribution with carryover** — stakes forfeited (non-reveal) or slashed (inaccurate reveal) in a round are redistributed pro-rata to that round's accurate reporters. If nobody was accurate, the pool rolls forward as `carryoverPool` into the next round rather than sitting stuck.
6. **10x sanity bound on settlement** — `settle()` reverts if the realized value posted by the settler is more than 10x the round's aggregate, bounding the damage a compromised or careless settler can do in one call.

Attack classes this design avoids:

- **Same-block signal manipulation** — impossible by construction, since the oracle has no hook/pool awareness and round timescales are minutes-to-hours, not one transaction.
- **Stuck-funds via zero accurate reporters** — the carryover mechanism above means a bad round doesn't permanently trap slashed stakes.

## Testing

```
forge test --no-match-contract LvrFeeHookForkTest
```

This runs 27 tests across 4 suites (Strata-specific: `SignalOracleTest` — 15 tests including two fuzz tests, one using `bound()` and one using `vm.assume()`; `SignalOracleInvariantTest` — 1 invariant; `LvrFeeHookTest` — 5 tests; plus `EasyPosmTest` — 6 tests, inherited from the v4-template scaffolding and not Strata-specific).

The invariant test (`invariant_solvency`) uses a handler-driven fuzzer to check the oracle can never become insolvent — that its ETH balance always covers outstanding `pendingWithdrawals` plus staked-but-unsettled funds — across **256 runs / 128,000 calls, with 0 violations**.

A separate fork test, excluded from the default run above because it needs a live RPC endpoint:

```bash
export SEPOLIA_RPC_URL="https://your-rpc-url-here"
forge test --match-contract LvrFeeHookForkTest --fork-url $SEPOLIA_RPC_URL -vv
```

This deploys the hook against the real, already-deployed Sepolia `PoolManager` (`0xE03A1074c86CFeDd5C142C4F04F1a1536e203543` — same address across chains via CREATE2) to catch integration issues static tests can't. Free public Sepolia RPC endpoints work fine; no paid key needed.

## Backtesting

`analysis/run_backtest.py` simulates a 90-day (2,160 hourly step) synthetic price path using a regime-switching GBM model (45% of steps in a stressed-volatility regime), and compares fees collected vs. realized LVR under a static-fee baseline against several dynamic-fee configurations (`fee = BASE_FEE_BPS + k · rolling_realized_vol`, for a few values of `k`).

Results from that run:

| Configuration | Fees collected | Realized LVR | Coverage |
|---|---|---|---|
| Static 30bps | $5,746 | $73,945 | 0.08x |
| Static 100bps | $10,957 | $74,161 | 0.15x |
| Dynamic k=0.3 | $8,933 | $74,079 | 0.12x |

For the dynamic k=0.3 configuration, the fee averaged 53.7bps overall (46.5bps in calm periods, 62.5bps in the stressed regime), ranging from a floor of 30.0bps to a ceiling of 84.3bps.

The takeaway mirrors the note at the top: dynamic fees land between the two static extremes on both axes — collecting more than a permanently-low fee and less than a permanently-high one, while covering only a fraction of total LVR either way. Realized LVR itself barely moves across configurations (~$74k regardless of fee schedule), consistent with the academic framing of LVR as a structural cost of providing liquidity against informed order flow, not something a fee schedule alone eliminates.

## Getting Started

Requires [Foundry](https://book.getfoundry.sh/) (stable channel — if you're on Foundry Nightly you may hit compatibility issues; run `foundryup` to update).

```bash
git clone <this-repo>
cd strata
git submodule update --init --recursive
forge build
forge test --no-match-contract LvrFeeHookForkTest
```

Submodules (`lib/forge-std`, `lib/uniswap-hooks`, `lib/hookmate`) are pinned to specific versions — `git submodule update --init --recursive` is required, not just `forge install`.

To run the full demo flow against a live network (e.g. Sepolia), execute the scripts in `script/` in order:

```bash
forge script script/10_DeployDemoTokens.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
forge script script/11_DeployOracleAndHook.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
forge script script/12_OracleCommit.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
# wait ~2 minutes for the commit window to close
forge script script/13_OracleReveal.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
# wait ~2 minutes for the reveal window to close
forge script script/14_AggregateAndSettle.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
forge script script/15_CreatePoolAndAddLiquidity.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
forge script script/16_Swap.s.sol --rpc-url <RPC_URL> --account <ACCOUNT> --broadcast
```

Scripts 10-16 are the Strata-specific flow (`01`-`03` are generic v4-template scaffolding scripts, not part of this demo). Script 14 logs `previewFee()` before and after settlement so you can see the fee move.

It's best not to store a private key in `.env` or pass it on the command line directly — use `cast wallet import <name> --interactive` to add it to Foundry's keystore, then reference it with `--account <name>` as shown above.

## Known Limitations

- The additive fee formula (`BASE_FEE + signal`) is a placeholder, not calibrated against real volatility or LVR data — only the `[MIN_FEE, MAX_FEE]` clamp is safety-critical; the formula's shape and coefficients are not.
- The oracle relies on a single trusted settler to post realized outcomes; there's no dispute mechanism or decentralized oracle network behind it.
- The `realizedValue / 10` accuracy tolerance and the 10x sanity bound are both fixed constants, not derived from any statistical model of expected variance.
- Backtesting uses synthetic (regime-switching GBM) price paths, not historical market data — results are directional, not a guarantee of real-world performance.
- No same-round manipulation exists between hook and oracle by design, but nothing in this repo prevents a participant from acting on both sides (i.e., trading against the pool while also participating in the oracle) — this trust boundary hasn't been formally analyzed.

## Partner Integrations

No partner integrations.

## Credits

Built for [Atrium Academy](https://atrium.academy/)'s Uniswap Hook Incubator.

This repository's scaffold is based on the Uniswap Foundation's [v4-template](https://github.com/uniswapfoundation/v4-template). All hook logic, oracle logic, tests, deployment scripts, and analysis code in this repository are original work.
