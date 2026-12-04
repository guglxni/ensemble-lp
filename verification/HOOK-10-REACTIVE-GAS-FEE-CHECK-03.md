---
document: hook-10-reactive-gas-fee-check-03
date: 2026-12-04
decision: keep CALLBACK_GAS_LIMIT at 2_550_000
---

# Fee-model check before run 03

Read-only, before any run-03 transaction. Ethereum Sepolia RPC `https://ethereum-sepolia-rpc.publicnode.com`. Lasna RPC `https://lasna-rpc.rnk.dev/`.

## What the contracts charge

Callback proxy `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` (Ethereum Sepolia):

| Parameter | Value |
|---|---:|
| `_extraGas` (K) | 150,000 |
| `_maxChargeGas` | 50,000 |
| `_gasPriceCoeffPer1000` (C = value/1000) | 1,100 |

The proxy withholds `_extraGas + _maxChargeGas` = **200,000** before the adapter call and reverts `InsufficientGas` if the callback gas limit does not cover that withhold. `_maxChargeGas` caps the gas used to settle payment. It is not a cap on the callback gas limit. The fee is `p_base * C * (g_used + K)` on gas **used**, not on the limit. At the observed base fee of 53 wei and gas price of 56 wei, a ~1.8M-gas finalize is on the order of 1e-7 ETH. The 0.005 ETH adapter reserve covers that, including a large price spike.

Lasna system contract `0x8888888888888888888888888888888888888888` (this prices `react()`, not the destination callback):

| Parameter | Value |
|---|---:|
| `_extraGas` | 100,000 |
| `_maxChargeGas` | 50,000 |
| `_gasPriceCoeffPer1000` | 1,000 |

`react()` stays under the documented 900,000 reactive-transaction cap (run 02 used about 65k-90k). The callback gas limit is not an input to that charge.

## Why 2,550,000 is not rejected or under-margined

- Documented callback minimum is 100,000. The system implementation has no callback-gas maximum constant. 2,550,000 is under the EIP-7825 per-transaction cap (16,777,216) and under the Sepolia block gas limit read at the same time (200,000,000).
- With the live withhold of 200,000, a 2,550,000 callback forwards about 2,350,000 gas to the adapter. The measured adapter frame for this finalize is 1,736,968. 25% over that frame is 2,171,210, which the forwarded gas clears.
- The whole proxy path, measured on the live node with epoch 3's pre-finalize state reconstructed, needs a callback limit of 2,003,515 (`verification/reactive-gas-fix/prefinalize-state-simulation.json`, resolution 500). 2,550,000 is 27.3% above that. The proxy parameters used for that measurement are unchanged (150,000 / 50,000 / 1,100).
- A smaller limit is not required by the fee model. Raising the limit does not raise the fee of a successful finalize, because the fee uses gas consumed.

`CALLBACK_GAS_LIMIT` stays **2,550,000**. Run 03 deploys a new RC and adapter with that constant. The 600,000 pair from run 02 is not reused.

## Hook can open the next epoch

Hook `0xD519E52279248fa5D1e64B9201535C295fBB8040` read back as phase FINALIZED, epoch 3. `centerPosition(3)` liquidity is 0. Router `0x810fa240b2a644da1e5a8bc6C9C06136E94ef164` `fiveRangeAllocationActive(3)` is false. Owner is the deployer `0x503906a0743D146cb0202b7De09e1218bd05285d`. `resetEpoch` then `openEpoch` is allowed. No new hook is deployed.

## Balances before spending

| Account | Chain | Balance |
|---|---|---:|
| deployer `0x5039…285d` | Ethereum Sepolia | 2.199999033559529420 ETH (nonce 68) |
| deployer | Lasna | 2.039226099997892261 lREACT (nonce 8) |
| curator A `0x3d13…d3fC` | Ethereum Sepolia | 1.559609996670113321 ETH |
| curator B `0xD20a…Ef1F` | Ethereum Sepolia | 1.239999996823111638 ETH |

Lasna balance is above the runner's reuse threshold (0.8 lREACT), so no faucet conversion is sent. Sepolia stays above 1.5 ETH.

## Old RC reserves

Paused RC `0x9b5E9c365F74FeA300e759F617f8e9d785BdD591` has 0 lREACT in its own balance, `subscribed = false`, and **0.8480977 lREACT** of system-contract reserves. The system implementation exposes `depositTo` and `reserves` and does not expose a withdraw. The RC has no function that pulls reserves back. Those reserves are left in place.
