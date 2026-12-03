# Judge guide

EnsembleLP on the three public testnets. You connect an injected wallet, commit a five-bin forecast, reveal it, and swap. The same actions are on Ethereum Sepolia (chain 11155111), Base Sepolia (chain 84532), and Unichain Sepolia (chain 1301).

This is testnet software. It is not audited. A forecast score is not a return, and nothing here promises yield. The cohort cap is 32. There is no commit bond: a full cohort is an accepted testnet limitation.

The site at `https://ensemblelp-web.braveocean-fbf99499.centralindia.azurecontainerapps.io` still serves the synthetic studio. It changes only after merge, with:

```bash
RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh
```

## 1. Connect

Open the live epoch. Use Connect wallet. The page talks to an injected wallet (MetaMask, Rabby, or Brave). It does not use WalletConnect and it does not ask for a seed phrase.

## 2. Pick a chain

The chain switcher lists Ethereum Sepolia, Base Sepolia, and Unichain Sepolia. Each one offers the same commit, reveal, and swap controls. If the wallet is on another network, the next button is Switch to that chain.

A lane whose open-roster deployment file is not in this build is labeled **Not deployed yet**. Commit, reveal, and swap stay off on that lane. No address is filled in to make the button look live.

## 3. Get testnet ETH

You need a small amount of that chain's testnet ETH for gas. It has no market price.

- Ethereum Sepolia: [Alchemy](https://www.alchemy.com/faucets/ethereum-sepolia), [Google Cloud Web3](https://cloud.google.com/application/web3/faucet/ethereum/sepolia), or the [PoW faucet](https://sepolia-faucet.pk910.de/).
- Base Sepolia: [Coinbase Developer Platform](https://portal.cdp.coinbase.com/onchain-tools/faucet) or [Alchemy](https://www.alchemy.com/faucets/base-sepolia).
- Unichain Sepolia: [Superchain faucet](https://console.optimism.io/faucet) or [QuickNode](https://faucet.quicknode.com/unichain/sepolia).

Faucets rate-limit claims. Testnet ETH is not redeemable.

## 4. Commit

While the epoch phase is Commit, edit the five bins. Each bin is at least 0.000001 and the five must sum to 1. Even bins and Centre-heavy are ready-made forecasts. Commit forecast asks the wallet to sign.

The page stores the salt in this browser, keyed by chain, hook, epoch, and wallet. Copy it if you might reveal from somewhere else. Clearing site data makes that commitment unrevealing from this browser.

The commitment is the same preimage the v1 forecast library uses: chain, hook, pool, epoch, opening tick, grid hash, roster hash, your address, the five bins, and the salt. The bins are not written on chain until you reveal.

## 5. Reveal

When the phase is Reveal, the page fills the bins and salt it stored. Reveal forecast publishes them. If you committed in another browser, paste the salt. A mismatch reverts with a message that the bins and salt do not match the commitment.

If the commit window has ended and the contract still exposes the phase change, the button is Open the reveal window. After the reveal window, it can be Lock the cohort. Those calls are the permissionless phase steps. They are not a second forecast.

## 6. Swap

During the observation window, choose a direction and an amount, then Swap. If the token is not approved for the public router, the same button says Approve until that transaction is in a block, then Swap. The button stays disabled until the receipt succeeds.

There is no minimum output. A swap on a thin testnet pool can move the price a long way. The page refuses the swap when the pool has no liquidity, because that trade would run to the price limit.

## 7. What the page shows

The four windows are Commit, Reveal, Observe, and Close. The clock is the chain's block time, advanced from the block that was read, and the deadlines are in UTC.

The cohort lists wallets that the hook reports, up to 32, with committed, revealed, and score when the contract has them. Measured occupancy is the epoch score. It is not a profit figure.

The keeper panel shows a Reactive keeper only when `deployments/reactive` in the protocol worktree has a summary with both an adapter and a reactive contract for that chain. Today that record exists for Ethereum Sepolia only, and it watches the finalized v1 hook, not an open-roster hook. The recorded run paused that reactive contract. Base Sepolia and Unichain Sepolia say that no keeper record is on disk.

## 8. What not to use

These v1 hooks are finalized. The live page does not send commit or reveal to them:

| Chain | Finalized v1 hook |
|---|---|
| Ethereum Sepolia | `0xD519E52279248fa5D1e64B9201535C295fBB8040` |
| Base Sepolia | `0x26E1868D9A037C642DC85e9f96874Bb9858d4040` |
| Unichain Sepolia | `0xecAC20969ABf12542B1B5F28aF4931f3bE464040` |

The deployments view is that finalized evidence. The synthetic studio does arithmetic in the browser's API and does not touch a chain.

## 9. Limits

- Testnet only. No audit. No mainnet. No promised return.
- Cohort cap 32. No commit bond.
- One forecast per address per epoch, once the open-roster contracts are deployed.
- Addresses appear only after `docs/OPEN-ROSTER-SPEC.md`, `protocol/abi/open`, `deployments/<lane>/open-roster/deployment.json`, `deployments/<lane>/public-router/summary.json`, or `deployments/DEMO-DEPLOYMENTS-READY` exist in the open-roster worktree and the frontend sync is run. Until then the lane stays empty.
- The salt never leaves this browser except when you copy it.
