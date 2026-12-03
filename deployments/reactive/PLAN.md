# Reactive keeper testnet plan (issue #6)

Verified before any transaction was sent. Testnet only.

## Lane choice: Ethereum Sepolia (`11155111`)

| Criterion | Ethereum Sepolia | Base Sepolia | Unichain Sepolia |
|---|---|---|---|
| Deployer balance at start | ~2.46 ETH | ~0.02 ETH | ~0.02 ETH |
| Official Reactive faucet on the same chain | yes (`0x9b9BB25f1A81078C544C829c5EB7822d747Cf434`) | yes (`0x2afaFD298b23b62760711756088F75B7409f5967`) | no |
| Frozen spec reference lane / monitor commands | **yes** (spec section 10: "Ethereum Sepolia must complete this sequence before Unichain or Base") | later lane | later lane |
| Existing live lane with FINALIZED epoch 1 | yes | yes | yes |
| Block time | ~12 s (slower iteration) | ~2 s | ~1 s |

Ethereum Sepolia was chosen for funding headroom (the faucet payment, both reserves and ~30 transactions fit with no bridging), because the frozen spec and the monitor's reference commands are written for it, and because its gas price was ~10 wei so cost was not a constraint. The price is slower blocks, handled by the existing settle-delay/retry lessons.

## Address verification

| Item | Address | First-party source | On-chain check |
|---|---|---|---|
| Callback proxy (Ethereum Sepolia) | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` | https://dev.reactive.network/origins-and-destinations (Testnet Chains table, fetched 2026-12-03) | 218-byte ERC-1967 proxy, runtime SHA-256 `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3` equals the retained HOOK-7 capture; Reactive MCP `get_network_info` lists the same address |
| Faucet (Ethereum Sepolia) | `0x9b9BB25f1A81078C544C829c5EB7822d747Cf434` | https://dev.reactive.network/reactive-mainnet ("Get Testnet REACT") | 776-byte runtime, SHA-256 `873407a3732b034e94edc2a16c299158a4711dc4a1fb1d2adfc46adff8771b2b`; dispatches selector `0x27c78c42` = `request(address)` and has a payable receive path |
| Lasna system contract | `0x8888888888888888888888888888888888888888` | same page | 239-byte proxy, implementation has `depositTo(address)` |
| Cron100 emitter / topic0 | `0x0000000000000000000000000000000000fffFfF` / `0xb49937fb...3c70` | MCP `plan_rc`, docs `reactive-contracts#subscribing-to-cron-events` | emitter has 22,151 bytes of code; real ticks observed |

The runner re-checks the faucet and proxy runtime hashes and the system-contract size before it signs anything and refuses to continue on a mismatch.

## Reactive MCP read-only checks (retained in `verification/reactive-mcp/lasna-testnet/`)

- `get_network_info(lasna)`: `OK_NETWORK`, sequencer moving, Ethereum Sepolia proxy as above.
- `plan_rc` (Cron100 -> Ethereum Sepolia, `keepEpoch(...)`, gas 600000): `OK_PLAN`.
- `check_rc_source` with explicit kinds on the exact frozen sources (hashes in `verification/reactive-mcp/lasna-testnet/source-hashes.json`): RC `reactive` -> `OK_SOURCE`; adapter `callback` -> `OK_SOURCE`. Source SHA-256 values equal `verification/reactive-mcp/keeper/implementation/execution-summary.json`.

## Funding rule

0.05 ETH through the faucet (5 lREACT at the documented rate; the tool caps any purchase at 0.1 ETH, far below the faucet's documented 5 ETH maximum). Reserves: 2 lREACT for the RC at the system contract, 0.005 ETH for the adapter at the callback proxy. Request budget `MAX_REQUESTS = 20`.

## Order (frozen spec section 3.7 / 10)

validate an already-open epoch -> deploy RC -> deploy adapter(RC) -> `setCallback(adapter)` -> fund both -> wait for callbacks -> never call `requestClose`/`finalizeManual` on the callback path; any manual call is a labelled `fallback-*` stage after a documented failure.

The epoch is driven to ACTIVE before the RC is deployed (the spec requires an open, current, validated epoch) so Cron100 billing and request budget are not spent on the commit and reveal phases.

## Outcome

See `summary.json`, `verify.json`, `diagnosis/` and `../../verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md`: the pair deployed and armed, but the frozen `react()` filter rejects the real Cron100 log shape, so no callback was requested.

## Run 02 (after the user-approved `react()` filter correction)

New RC `0x9b5E9c365F74FeA300e759F617f8e9d785BdD591` (Lasna) and adapter `0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e` (Ethereum Sepolia) for epoch 3 of the same hook, funded from the remaining Lasna balance (no new faucet request: 1.0 lREACT RC reserve, 0.005 ETH adapter reserve), all retained under `run-02/`. The proxy and faucet runtime hashes were re-verified by the runner before any transaction. Real callbacks were delivered and `REQUEST_CLOSE` was applied by a callback; the `FINALIZE_MANUAL` callbacks failed for lack of gas under the frozen 600000 limit and the epoch was finalized by a labelled manual fallback. See `verification/HOOK-10-REACTIVE-TESTNET-FINDING-02.md`.
