# Protocol dependency notices

The EnsembleLP root/product license remains **UNSELECTED**. This file does not relicense any dependency.

- `lib/v4-core` is pinned to `Uniswap/v4-core@bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`. Its original license texts and per-file SPDX notices are retained. `PoolManager.sol` is BUSL-1.1; the current use is a local, non-production compile/test harness. No production-use grant is inferred.
- `lib/forge-std` is pinned to `foundry-rs/forge-std@15b2df92a05d4d2f76a06653872fefb287e0e01c`; its MIT and Apache-2.0 notices are retained.
- Recursive v4-core dependency revisions are recorded in `dependencies.lock.json`; their own license notices remain in their checkouts.

No v4-periphery, Reactive, Chainlink, SDK, API credential, wallet key, deployment, or external publication is included.
