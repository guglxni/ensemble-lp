---
document: hook-10-reactive-callback-postback
date: 2026-12-04
---

# Lasna callback post-back

Issue #6 stays open. `getCallbacks` on `0x8888888888888888888888888888888888888888` is still empty for both Unichain proof transactions. A later read found that this is not because nobody posts callback results.

The later read is `verification/HOOK-10-REACTIVE-CALLBACK-POSTER.md`. `storeCallbacks` on the Omni system contract is `onlyOperators`, and that contract has no `CallbackPosted` logs in the windows checked. The signer `0x4e25a24af26e02073461f368150703ddbe844662` does post results, on the legacy system contract `0x0000000000000000000000000000000000fffFfF`, and only for legacy triggers whose destination chain is Lasna. Cross-chain deliveries, including the Unichain proof, are not in that store. Empty `err` was not observed for these two transactions.

The sections below are the earlier Omni-contract read. They remain accurate for `0x8888…8888`. They are not accurate for the legacy contract.

## Reads at block 9,907,734

Lasna block 9,907,734, timestamp 2026-12-04 04:46:35 UTC. `getCallbacks(uint256)` on `0x8888888888888888888888888888888888888888` returned `[]` for both reactive transactions. The raw return is a 32-byte offset and a zero length.

| Reactive transaction | Lasna block | Block time (UTC) | `getCallbacks` |
|---|---:|---|---|
| `0x26518f482475d3281bc2c2b5a7e8a682a598ed7f1b317513468ad3614ddff5df` | 9,891,901 | 2026-12-03 23:55:11 | `[]` |
| `0xa67bf8c156b204268be69714bd7458ff9faad17e84e627f62c03b7141b5ba191` | 9,892,001 | 2026-12-03 23:57:06 | `[]` |

`rnk_getCallBackLogs` takes one decimal `uint64` block number. Block 9,891,901 has one callback log. Block 9,892,001 has 14, including the finalize request. Both of our logs are `CallbackRequest`: chain 1301, reactive contract `0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA`, adapter `0x72d24CE6aA0d10A19aaE8296F5979fbc837bfc70`, gas limit 2,550,000. Each reactive transaction calls `trigger` (`0xcebbda8d`) with a 900,000 gas cap, from the injected signer `0x038E06667e42782E571EaB20432b9237F9bD6B82`.

The destination receipts are unchanged and successful. Close `0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90` used 168,057 gas. Finalize `0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7` used 587,676 gas. Both were sent to the Unichain Sepolia callback proxy.

## Why the array is empty

The system-contract implementation `0xbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb` is a Sourcify exact match (match 57579646, verified 2026-10-29). `getCallbacks` reads storage that `storeCallbacks` writes. `storeCallbacks` is `onlyOperators` and emits `CallbackPosted(uint256,address,uint256,uint256,uint256,uint256,bytes)`.

That event has no logs on `0x8888…8888` from block 7,900,000 (2026-11-09 06:26:30 UTC) through block 9,907,545. The same topic on the legacy system contract is not empty. See the later read. There is still no empty-`err` record for these two transactions on either contract.

The injected signer is `INJ_ADDR` and `_operators` for that address is false. The owner `0x10be5Db673D1FEEA5d0D4C6d57A1098CDC007c89` is an operator. The reactive transactions are valid `trigger` calls. They are not `storeCallbacks` calls, and that signer cannot make one.

The proof reactive contract owes 9,804,400,000,000,000 wei to the system contract and has no reserves. `trigger` reverts `InDebt` while that debt remains, so this contract will not start another callback until it is funded. `storeCallbacks` does not read that debt. The two requests under test were already accepted: each emitted `CallbackRequest`, and both destination calls succeeded. The 2,550,000 gas limit is above the documented 100,000 minimum, so the requests were not dropped for gas.

## Left in place

Unichain Sepolia v1 hook `0xecAC20969ABf12542B1B5F28aF4931f3bE464040` is still `FINALIZED`, epoch 2. Another epoch was not opened. A new request would wait on the same operator write. The judge keeper `0x86B17Bf9eA1029dE5974f7e460dAcf5860100553` is still paused, `subscribed()` is false, and its system reserve is 1.4655741 lREACT.

Evidence: `deployments/reactive/callback-postback/read-2026-12-04.json`.

The Economy page says validators write `getCallbacks` after delivery, and an empty array means the result is not recorded yet. The RNK RPC Methods page documents `rnk_getCallBackLogs`.
