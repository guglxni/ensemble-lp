# Testnet lane runner

`python3 -m tools.testnet_live.lane` runs the **complete EnsembleLP core lifecycle** against a *canonical* Uniswap v4
`PoolManager` on a public test network. It drives the staged Foundry script
[`protocol/script/TestnetDemo.s.sol`](../../protocol/script/TestnetDemo.s.sol) and waits for real block timestamps
between phases.

| Stage | What happens on chain |
|---|---|
| `library-*` (5) | Explicit deployment of the linked libraries, in dependency order |
| `core` | Two disposable mintable tokens, `EnsembleRouter`, `EnsembleScoring` |
| `hook` | Mine an `AFTER_SWAP`-only salt, deploy `EnsembleHook` through the CREATE2 proxy, wire the Router, deploy the swap helper |
| `open-commit` | Initialise the pool, open epoch 1, both curators commit |
| `reveal` / `lock` | Owner starts reveal, both curators reveal, cohort locks |
| `apply` | Deterministic five-range plan applied atomically as direct v4-core positions; observation starts |
| `swap-one` / `swap-two` | Two opposite-direction swaps through the real pool; the hook records occupancy |
| `close` / `finalize` | Exclusive-end flush, then relative log score and Hedge weight update |
| `remove` | Five positions removed and verified empty |

## Modes

```bash
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --fork     # rehearse on an owned Anvil fork
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --live     # real testnet transactions
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --verify   # receipts + finalized-head check
```

Lanes: `ethereum-sepolia`, `unichain-sepolia`, `base-sepolia`. Each lane gets its own fresh deployment; nothing is
shared across chains.

## Safety model

- **Allow-list of test networks.** The runner aborts if the RPC reports any other chain ID, if the canonical
  PoolManager or CREATE2 factory has no code, or if a role balance is below the preflight minimum.
- **No secrets in the repo, logs or command lines.** Signing uses the encrypted Foundry keystores listed in
  `verification/testnet-wallets.json`. Passwords are read from the macOS Keychain into `0600` files inside a `0700`
  temp directory and deleted when the run ends.
- **Fork first.** `--fork` executes the identical code path (same keystore signing, same script) on a local Anvil fork.
- **Resumable.** Progress is journaled in `deployments/<lane>/live/state.json`; a re-run skips completed stages.
- **Testnet only.** Tokens are mintable mocks, price marks are owner-supplied demo inputs, and the swap helper is a
  minimal unlock-callback router. None of this is production liquidity or an oracle.

## Verification

`--verify` re-reads every recorded transaction, requires status success, and requires the receipt's block to be at or
below the freshly queried `finalized` head with an unchanged block hash. It writes `deployments/<lane>/live/verify.json`.

## Tests

```bash
python3 -m unittest tools.testnet_live.test_lane -v
```

## Vault deposit and exit

This runner does not deploy `EnsembleVault`. Cash-only deposit, partial exit, and full exit are staged in
[`protocol/script/TestnetVault.s.sol`](../../protocol/script/TestnetVault.s.sol). The lane source does not call that
script. A broadcast of it was deliberately not run: the deployer key is in use on other chains. Public-testnet
receipts for that path are still required before the vault testnet issue can close.
