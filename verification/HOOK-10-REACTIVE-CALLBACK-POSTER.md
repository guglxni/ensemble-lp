---
document: hook-10-reactive-callback-poster
date: 2026-12-04
---

# Who writes getCallbacks

Issue #6 stays open. At Lasna block 9,913,456, `getCallbacks` is still an empty array on both system contracts for the two Unichain proof transactions.

## Two system contracts

Sourcify exact-matches the Omni implementation `0xbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb` (match 57579646). `getCallbacks` reads `_callbacks`, and the only writer is `storeCallbacks`, which is `onlyOperators` and always emits `CallbackPosted`. The injected signer `0x038E06667e42782E571EaB20432b9237F9bD6B82` is `INJ_ADDR`. It can call `trigger`. `_operators` for that address is false. The owner `0x10be5Db673D1FEEA5d0D4C6d57A1098CDC007c89` is an operator. The three legacy validator roots, the documented callback sender `0xF7E866D726658F6C3F14B8EE537fe268a4D91DDb`, and the Unichain delivery signer `0xf9f61c1d3325e2d4abb55dd9e0db84f7a0d914b0` are not operators on `0x8888…8888`.

`CallbackPosted` on `0x8888…8888` is empty in the recent 2,000 blocks, around both proof transactions, around the docs example block 7,973,280, and in two later 1,000-block windows. The same topic on the legacy system contract `0x0000000000000000000000000000000000fffFfF` is not empty: 2 logs in the latest 2,000 blocks, 102 logs in blocks 7,900,000–7,920,000, 230 logs in blocks 9,500,000–9,510,000. Reactive mainnet shows the same split in its latest 5,000 blocks: 0 on `0x8888…8888`, 15 on the legacy contract.

The writer is `0x4e25a24af26e02073461f368150703ddbe844662`. It calls `storeCallbacks` (`0xdcbb2516`) on the legacy contract. It is not an operator on `0x8888…8888`, so it cannot write the Omni store. One posted record, reactive transaction `0x2e75cd865411cbc0fdd993c107211606995ed2b86d10f7cf25b7aa55ed4fe692`, returns a row from the legacy `getCallbacks` with empty `err` and returns `[]` from the Omni contract.

## Which callbacks get a row

In blocks 9,886,557–9,911,457 there were 24 `Callback(uint256,address,uint64,bytes)` logs. All 13 whose destination chain was Lasna (`5318007`), emitted by `0x001600cc00bdb4581b0000b0ff571d0050001500` inside a `trigger` to the legacy contract, had a legacy `getCallbacks` row and a `CallbackPosted` within 5,000 blocks. The observed lag on one of them was 13 blocks. All 11 whose destination was Ethereum Sepolia (`11155111`), emitted by `0x000c008800bb84b67900007562b8730074006d00`, still return `[]` on both contracts. Both emitters share one code hash.

The Unichain proof transactions are `trigger` calls to `0x8888…8888`. They emit `CallbackRequest`, not `Callback`. Destination receipts `0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90` and `0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7` are status success, selector `deliverCallback` (`0x8d1f0fa1`), sent by `0xf9f6…6b0`, who is an operator of the Unichain proxy `0x775c9B990ADe401060B78D0e98684eEf8d2466C1`. The documented sender `0xF7E866…` is not an operator of that proxy. Neither receipt contains `CallbackFailure`. The adapter moved ACTIVE to CLOSING, then CLOSING to FINALIZED. The proof reactive contract still owes 9,804,400,000,000,000 wei to the Omni system contract. `storeCallbacks` does not read that debt. The debt blocks a later `trigger`.

## Two attempts to reach the writer

`LasnaSelfCallbackProof` `0x5f2a27522254592ec00ec1E152e952A6E14Ad1C1` subscribed through `0x8888…8888`. Deployment `0xfbbe424c1302bf0ffe2f954a9a902a887e9899d462ab0b61176a0d4a97902f1d` at block 9,911,876. The cron reaction `0x4c22b9d62fd303a7ef01205cd4e9cfedb416d6d3f1bc36bec223a4ec69d6437d` at block 9,911,901 emitted `Callback` for chain 5318007, gas 1,000,000, and then unsubscribed. About 970 blocks later, `getCallbacks` on both contracts was still `[]`, and `calls` was still 0. An Omni-trigger `Callback` is not what the legacy writer stores. Reserves of 0.05 lREACT were deposited for this contract on each system contract (`0xc74290ddc7ed1d761095c18df235ce5f76738a3869946731ae6b73fab2da914a` and `0xed58e71793b32fbd5288e41530a5802c68be77d3c028f23e0fec4589721ab71c`).

`LegacyLasnaCallbackProof` `0x08769F77D691662749a7848aF8D6Ddafe3B00654` subscribed through the legacy contract. Deployment `0x596b8bb020e9c7a758063fdfe992fc610ece4b209f6418e24a49799ad911e59f` at block 9,912,978. No `Callback` log appeared from that block through 9,913,411. The Omni subscription above was triggered 25 blocks after it was created. A new legacy `subscribe` was not. `stop` `0xf31d45bc1805451f324fe0cab22470f7d0ea1a511521c196fe5c84e430da4117` unsubscribed it. `subscribed()` is false.

The judge keeper was not touched. The judge hooks were not touched. Deployer balances after these transactions: 9.403 lREACT on Lasna, 2.145 ETH on Ethereum Sepolia, 0.064 ETH on Base Sepolia, 0.108 ETH on Unichain Sepolia.

## Reads that are still empty

| Reactive transaction | Omni `getCallbacks` | Legacy `getCallbacks` |
|---|---|---|
| `0x26518f482475d3281bc2c2b5a7e8a682a598ed7f1b317513468ad3614ddff5df` | `[]` | `[]` |
| `0xa67bf8c156b204268be69714bd7458ff9faad17e84e627f62c03b7141b5ba191` | `[]` | `[]` |
| `0x4c22b9d62fd303a7ef01205cd4e9cfedb416d6d3f1bc36bec223a4ec69d6437d` | `[]` | `[]` |
