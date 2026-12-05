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

## Reactive keeper runner

`python3 -m tools.testnet_live.reactive_lane` exercises the Reactive keeper (issue #6) on top of an existing live lane: it funds Lasna
through the official faucet, resets and reopens a new epoch, drives it to ACTIVE, deploys the Lasna RC and the lane adapter in the
frozen order, and waits for Reactive callbacks without ever calling `requestClose`/`finalizeManual` itself.

```bash
python3 -m tools.testnet_live.reactive_lane --fork       # lane side on an Anvil fork (proxy impersonated, no Lasna)
python3 -m tools.testnet_live.reactive_lane --live       # resumable; state in deployments/reactive/state.json
python3 -m tools.testnet_live.reactive_lane --collect    # callback events + receipts from both chains
python3 -m tools.testnet_live.reactive_lane --fallback   # LABELLED manual close/finalize after a documented callback failure
python3 -m tools.testnet_live.reactive_lane --finish     # pause the RC (stops Cron100 billing) and remove the epoch's positions
python3 -m tools.testnet_live.reactive_lane --summary    # write deployments/reactive/summary.json
python3 -m tools.testnet_live.reactive_lane --verify     # receipts + finalized-head check -> verify.json
python3 -m unittest tools.testnet_live.test_reactive_lane -v
```

It refuses to send value unless the faucet and callback-proxy runtime hashes match the reviewed constants, caps a faucet purchase at
0.1 ETH, and checks the chain ID before every signature. Outcome of the first run: `deployments/reactive/` and
`verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md`.

### Ethereum Sepolia callback proof

The first Ethereum trial used a filter that rejected Lasna’s deployed Cron100 log shape. The second received a close callback and ran out of gas during finalization. The current keeper handles the observed log shape and requests 2,550,000 gas. Use a fresh journal on the archived v1 Ethereum pool. The runner selects the hook from the retained finalized lane summary. The public judge epoch has a separate hook and schedule. The optional recovery flag retires a fully expired, unobserved COMMIT epoch through the hook’s normal reveal and cohort-lock transitions before starting the fresh epoch.

```bash
python3 -u -m tools.testnet_live.reactive_lane --lane ethereum-sepolia --run proof-eth-canonical --live --recover-expired-commit
python3 -m tools.testnet_live.reactive_lane --lane ethereum-sepolia --run proof-eth-canonical --pause
python3 -m tools.testnet_live.reactive_lane --lane ethereum-sepolia --run proof-eth-canonical --collect
python3 -m tools.testnet_live.reactive_lane --lane ethereum-sepolia --run proof-eth-canonical --verify-callbacks
python3 -m tools.testnet_live.reactive_lane --lane ethereum-sepolia --run proof-eth-canonical --summary
node frontend/scripts/sync-keepers.mjs --retain-ethereum-proof
```

Wait for both chains’ finalized heads to cover the transactions before running verification. The deployments page needs two successful, finalized Lasna requests matched to the destination adapter’s finalized `REQUEST_CLOSE` and `FINALIZE_MANUAL` receipts for the same hook, epoch and configuration. The targeted verifier writes `callback-verify.json` alongside the full journal. The retention command publishes only the paired evidence to `deployments/reactive/ethereum-callback-proof.json` and regenerates the frontend data. Preserve the journal if any stage fails. Manual fallback finishes the epoch without proving the automation. Lasna result posting is a separate check.

### Unichain readiness and Lasna post-back

```bash
python3 -m tools.testnet_live.funding --lane unichain-sepolia --lane lasna --lane base-sepolia --lane arbitrum-sepolia
python3 -m tools.testnet_live.reactive_lane --lane unichain-sepolia --preflight
python3 -m tools.testnet_live.reactive_lane --lane unichain-sepolia --run "$APPROVED_PROOF_RUN" --postback
```

The funding tool reads public balances without unlocking a wallet. Its admission floors include the Unichain callback adapter reserve and the Base test USDC needed for two one-unit canaries. Use current gas estimates for the actual transaction budget. The keeper preflight checks the archived proof lane and its live provider bindings in a temporary journal. Run the post-back read after `--verify-callbacks`. It records the finalized Lasna block, observed time and number of system-contract result entries per request. Entries require separate matching to the destination receipts before they establish corroboration. The public judge epoch uses separate contracts.

