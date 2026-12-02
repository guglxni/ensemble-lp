# EnsembleLP protocol

Actual Solidity/Foundry workspace for the Uniswap v4 hook track.

## Current state

- Exact v4-core and forge-std commits are locked in `dependencies.lock.json`.
- Solc `0.8.26`, Cancun, via-IR and Foundry `1.5.0-stable` are configured.
- `test/Toolchain.t.sol` compiles the pinned core and deploys its real `PoolManager` locally.
- No EnsembleLP hook, router, vault, deployment, wallet transaction, testnet receipt, or hackathon submission exists yet.

## Local verification

```sh
cd protocol
forge test --match-path test/Toolchain.t.sol -vvv
forge build --sizes
```

No root Git repository is initialized. Dependency checkouts have their own Git metadata for exact revision verification. Do not commit, publish, deploy, sign, broadcast, or submit without separate user authorization.
