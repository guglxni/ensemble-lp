---
document: hook-10-reactive-proof-unichain
date: 2026-12-04
---

# Judge subscription and Unichain callback proof

The three judge epochs were read back as COMMIT, epoch 2, with the config hashes in `deployments/judge-demo.json`, and were not shortened. One Lasna keeper serves all three.

| Role | Address |
|---|---|
| Judge RC (Lasna) | `0x86B17Bf9eA1029dE5974f7e460dAcf5860100553` |
| Ethereum Sepolia adapter | `0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c` |
| Base Sepolia adapter | `0x94b45f08B554e6522b75F8B0388f312981FeD7E7` |
| Unichain Sepolia adapter | `0x94b45f08B554e6522b75F8B0388f312981FeD7E7` |

The two L2 adapters share an address because both chains deployed from deployer nonce 43. Their immutables differ. Journal: `deployments/reactive/judge-subscribe/`.

The constructor subscribes at once. After the adapters were armed, `pause()` was sent (`0x1aa7b77ff770046b985abfbdd6e862b18e434ca9e4ffc24b7be0693281c255bc`, success). `subscribed()` is false and the system reserve is still 1.465 lREACT. Leaving Cron100 on through the commit window would bill every tick until that reserve was gone, before 2026-12-11. The pause keeps the reserve for a resume at the close window. The judge epochs were still COMMIT epoch 2 after the pause.

## Proof epoch

Unichain Sepolia v1 hook `0xecAC20969ABf12542B1B5F28aF4931f3bE464040`, epoch 2, not a judge epoch. RC `0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA`, adapter `0x72d24CE6aA0d10A19aaE8296F5979fbc837bfc70`. No manual finalize transaction is in the journal.

| Step | Destination receipt | Gas used | Status | Result |
|---|---|---:|---|---|
| Callback close | `0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90` | 168,057 | success | `EpochKeepApplied REQUEST_CLOSE`, ACTIVE to CLOSING |
| Callback finalize | `0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7` | 587,676 | success | `EpochKeepApplied FINALIZE_MANUAL`, CLOSING to FINALIZED |

`proxyCallbackFailures` is empty. Both request keys are consumed. The hook read back as FINALIZED. Reactive request transactions: close `0x26518f482475d3281bc2c2b5a7e8a682a598ed7f1b317513468ad3614ddff5df`, finalize `0xa67bf8c156b204268be69714bd7458ff9faad17e84e627f62c03b7141b5ba191`.

`getCallbacks` on `0x8888888888888888888888888888888888888888` was polled for 40 minutes (2026-12-04 00:12–00:53 UTC) for reactive transactions `0x26518f482475d3281bc2c2b5a7e8a682a598ed7f1b317513468ad3614ddff5df` and `0xa67bf8c156b204268be69714bd7458ff9faad17e84e627f62c03b7141b5ba191`. Both calls returned `[]` on every read. An empty array means the result has not been posted yet, not that `err` is empty. The destination receipts succeeded. The Lasna post-back had not arrived, so #6 stays open.

A later read at Lasna block 9,907,734 (2026-12-04 04:46:35 UTC) is in `verification/HOOK-10-REACTIVE-CALLBACK-POSTBACK.md`. Both calls were still `[]`. `CallbackPosted`, the event `storeCallbacks` emits, has no logs from block 7,900,000 through block 9,907,545.

## Base v1 side effect

A first proof attempt on the Base v1 hook reset it to IDLE (`0xbc22e64ccf39639a6622b9636c404523ec40bfc10d857b02a0a54264d80f57b3`) and then `openNextEpoch` reverted `InvalidTimeConfig` before a second transaction was mined. That attempt also sent 0.05 ETH to the Base faucet (`0xfbbcc5c9d0e43da830e798a00d600ec6958ed07a876c175ba5e83a8b16fdf95a`). The Base deployer balance was 0.013754 ETH, below the 0.03 ETH floor. One L1 bridge deposit of exactly 0.05 ETH was sent to the Base standard bridge (`0x8604a01ee2890130221c03a4849d110d7663c21278a0f1f12e11a755a1afd974`, status success). The Base balance rose to 0.063754 ETH. Ethereum Sepolia remained 2.145 ETH. The Base v1 hook was left IDLE. No other transaction was sent.
