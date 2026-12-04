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

Epoch 2 is open and the phase is Commit. These are the live hooks, not the finalized v1 hooks:

| Chain | Hook | Public swap router | Pool id | Commit deadline | Reveal deadline |
|---|---|---|---|---|---|
| Ethereum Sepolia | `0x4619f77908B6377a993F5E90B5dEf07F9Af48040` | `0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233` | `0xd9316b3b7001261752f85765d8e26b57978b4fb475740cee0ad4e3437f5b0919` | 2026-12-11 16:00:24 UTC | 2026-12-11 20:00:24 UTC |
| Base Sepolia | `0xb4904CF42970487C3fD53f7faA7546E6f2ecc040` | `0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7` | `0x25bd53b5116d92124328908bf47c898c76aa9187581f2696faa1ef2821f40843` | 2026-12-11 16:00:14 UTC | 2026-12-11 20:00:14 UTC |
| Unichain Sepolia | `0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040` | `0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7` | `0x1b0c71027e46625f012c9f8b75f3454728d6ce88cfacab64d034af225ad778fb` | 2026-12-11 16:00:17 UTC | 2026-12-11 20:00:17 UTC |

Base and Unichain share the public router address because that CREATE2 address was deployed on both chains. Activation is 2026-12-11 22:00:00 UTC and the fixed close cap is 2026-12-12 06:00:00 UTC on every lane.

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

Swaps count only after activate moves the epoch to ACTIVE. While the phase is still Commit, the swap control stays off. After activation, choose a direction and an amount, then Swap. If the token is not approved for the public router, the same button says Approve until that transaction is in a block, then Swap. The button stays disabled until the receipt succeeds.

There is no minimum output. A swap on a thin testnet pool can move the price a long way. The page refuses the swap when the pool has no liquidity, because that trade would run to the price limit.

## 7. What the page shows

The four windows are Commit, Reveal, Observe, and Close. The clock is the chain's block time, advanced from the block that was read, and the deadlines are in UTC.

The cohort lists wallets that the hook reports, up to 32, with committed, revealed, and score when the contract has them. Measured occupancy is the epoch score. It is not a profit figure.

The judge keeper is paused (Lasna RC `0x86B17Bf9eA1029dE5974f7e460dAcf5860100553`; Ethereum adapter `0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c`; Base and Unichain adapter `0x94b45f08B554e6522b75F8B0388f312981FeD7E7`) and has not closed or finalized epoch 2, which stays in Commit until 2026-12-11. A separate Unichain v1 proof callback-closed (`0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90`) and callback-finalized (`0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7`) hook `0xecAC20969ABf12542B1B5F28aF4931f3bE464040` epoch 2, but that proof is not fully attested because Lasna getCallbacks had not posted those results.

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
- One forecast per address per epoch.
- The addresses above are copied from `deployments/judge-demo.json`, `deployments/DEMO-DEPLOYMENTS-READY`, and each lane's `open-roster/deployment.json`. A missing field stays empty. No address was invented.
- The salt never leaves this browser except when you copy it.
