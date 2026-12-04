---
document: hook-10-reactive-official-docs-2026-12-04
date: 2026-12-04
source: published docs, not the Reactive MCP
---

# Official Reactive rules used for the later subscription

No Reactive Network MCP namespace is connected in this session. `https://docs.reactive.network` redirects to `https://dev.reactive.network`. The pages below were read from that site on 2026-12-04. `/tmp/ensemblelp-reactive-network-brief.md` was not present.

## One contract, several destinations

The Origins page says a single reactive contract can subscribe to events from multiple origin chains and can send callbacks to one or more destination chains, with the destination chosen in Solidity. Subscriptions are equality matches only. One `subscribe()` call is one criteria set. Watching several combinations means calling `subscribe()` once per combination. The Economy page says one reactive transaction can request several callbacks: `getCallbacks` returns an array.

`EnsembleEpochReactive` does not use that. Its constructor stores one destination, one hook, and one epoch, subscribes once to Cron100, and calls `requestCallbackV_1_0` once. Deploying this bytecode is one RC per destination. A single RC for three destinations would be a different contract.

## Testnet callback proxies

From the Testnet Chains table on Origins & Destinations. Each address was then read on that chain's RPC. All three proxies are 218 bytes with runtime SHA-256 `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3`.

| Chain | Chain ID | Callback proxy | `_extraGas` | `_maxChargeGas` | `_gasPriceCoeffPer1000` |
|---|---:|---|---:|---:|---:|
| Ethereum Sepolia | 11155111 | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` | 150,000 | 50,000 | 1,100 |
| Base Sepolia | 84532 | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` | 80,000 | 50,000 | 1,100 |
| Unichain Sepolia | 1301 | `0x775c9B990ADe401060B78D0e98684eEf8d2466C1` | 80,000 | 50,000 | 1,100 |
| Reactive Lasna | 5318007 | `0x8888888888888888888888888888888888888888` (system contract) | 100,000 | 50,000 | 1,000 |

The same `0x476F44…3585` address is the Robinhood mainnet proxy (chain 4663) in the Mainnet table. It is the Base Sepolia proxy only on chain 84532. Mainnet and testnet are not mixed.

## Fee model

`fee = p_base * C * (g_used + K)`, with `p_base` the greater of `tx.gasprice` and `block.basefee`, `C = _gasPriceCoeffPer1000 / 1000`, `g_used` the gas consumed, and `K = _extraGas`. `_maxChargeGas` does not enter the fee. It caps the gas available to settle payment. The proxy withholds `_extraGas + _maxChargeGas` before the recipient call and reverts `InsufficientGas` if the callback gas limit does not cover that. The callback minimum is 100,000. The docs state no callback maximum. The 900,000 cap is for the reactive transaction, not the callback. A failed callback is still charged. The fee uses gas used, not the limit.

`2,550,000` is above the minimum. The withhold is 200,000 on Ethereum Sepolia and 130,000 on Base Sepolia and Unichain Sepolia, so the same limit forwards more gas on the L2s than on the chain where the 2,003,515 whole-path minimum was measured.

## Faucet

Ethereum Sepolia `0x9b9BB25f1A81078C544C829c5EB7822d747Cf434` and Base Sepolia `0x2afaFD298b23b62760711756088F75B7409f5967`, both `request(address)`, 1 ETH to 100 lREACT, maximum 5 ETH per transaction. Unichain Sepolia has no faucet on that page.
