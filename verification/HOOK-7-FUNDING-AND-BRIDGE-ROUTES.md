# HOOK-7 testnet funding and optional bridge routes

Observed at 2026-12-02T09:04:42Z through read-only public RPC. No transaction, bridge, faucet call, signing, wallet unlock, or credential use occurred.

## Current native balances

| Role | Address | Ethereum Sepolia `11155111` | Unichain Sepolia `1301` | Base Sepolia `84532` | Reactive Lasna `5318007` |
|---|---|---:|---:|---:|---:|
| Deployer | `0x503906a0743D146cb0202b7De09e1218bd05285d` | 2.5 ETH | 0 | 0 | 0 lREACT |
| Curator A | `0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC` | 1.56961 ETH | 0 | 0 | 0 lREACT |
| Curator B | `0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F` | 1.25 ETH | 0 | 0 | 0 lREACT |

All three Ethereum Sepolia roles are funded. Their nonces remained zero at the reads. Exact deployment and lifecycle gas budgets still come from the reviewed fork and live simulations; balances alone are not an execution gate.

**No bridge is needed for the current Ethereum Sepolia deployment.** Do not move these funds to another chain now. The deployment creates its own disposable 18/18-decimal test tokens, so no separately supplied USDC, WETH, or other ERC-20 is required for the accepted fixture path.

## Later optional routes, only if a separate chain is authorized

### Unichain Sepolia

The current Unichain documentation says Ethereum L1 ETH and supported assets can be bridged through Superbridge, with an explicit Unichain Sepolia route. This is a later operational funding choice, not an EnsembleLP protocol integration. Revalidate the route, destination address, amount, fees, and receipt before any small test transfer.

Official source: `https://docs.unichain.org/docs/technical-information/rpc-calls`

Retained capture: `verification/testnet-readiness/funding-routes/unichain.raw`, SHA-256 `805362f30e517fc2e38643544b4d4ca8e77eb31175807180534b7383614d0a15`.

### Base Sepolia

Base's current bridge documentation lists Superbridge and another standard-bridge provider supporting mainnet and Sepolia. Base also documents testnet faucets as an alternative that avoids bridging. Standard-bridge deposits do not wait for the withdrawal finalization window; withdrawals do. Third-party fast bridges have separate trust models.

Official sources:

- `https://docs.base.org/base-chain/network-information/ecosystem-bridges`
- `https://docs.base.org/get-started/get-funds`

Retained captures: `base-bridges.raw` SHA-256 `1dee3aa5c56c428cf509d9099a5df8647a21c5e4d91b763d6a06ae09119e1139`; `base-funds.raw` SHA-256 `98eb831d8652a6eb96ceadd703edaf1a01cd175474a863df17a09e81f846997a`.

### Reactive Lasna

Reactive Lasna uses lREACT, not bridged native Sepolia ETH. The current official Reactive page documents a faucet conversion from Sepolia ETH at 1 ETH to 100 lREACT, with a maximum of 5 ETH per transaction. That maximum is not a recommendation; any future request should use the smallest amount justified by a reviewed keeper deployment and callback budget.

The documented Ethereum Sepolia faucet address returned 776 runtime bytes, SHA-256 `873407a3732b034e94edc2a16c299158a4711dc4a1fb1d2adfc46adff8771b2b`. The Base Sepolia faucet returned 1,534 runtime bytes, SHA-256 `b9da04a64b51c5007ddc79ef286c6a37ca21d7e8fc821ca0c962ea7e4bf4de6f`. Nonempty code proves deployment presence only, not faucet solvency or future lREACT delivery.

Official source: `https://dev.reactive.network/reactive-mainnet`

Retained capture: `reactive.raw`, SHA-256 `a58b3cf98ce8b9da8c09f6413d2f24f7c2c2b392a862788e0fc93d2002b8b1e1`.

No Reactive keeper is approved or deployed. No lREACT is required for the current single-chain EnsembleLP deployment.

## Remaining non-funding requirements

- Final HOOK-6 integrated acceptance and deployment-runner implementation/reviews.
- Target-fork rehearsal and exact live read-only simulations before broadcast.
- Signed GitHub commit remains blocked until the user unlocks the local SSH signing key; no signing bypass is permitted.
- Project ID, late-entry eligibility, and actual submission path remain user/organizer gated.
- Root product license remains unselected; public source release and explorer source verification require separate approval.
