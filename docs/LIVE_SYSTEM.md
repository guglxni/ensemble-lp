# Live system

The judge-facing page is a wallet app on three testnets. Ethereum Sepolia (11155111), Base Sepolia (84532), and Unichain Sepolia (1301) share one chain switcher and the same actions: connect, read the open-roster epoch, commit, reveal, and swap.

The synthetic studio and the deployments view stay in the site. The studio does not send transactions. The deployments view is finalized v1 evidence.

## Addresses

Every live address the page will call is in `frontend/src/live/addresses.ts`, filled from `frontend/src/live/openRoster.generated.ts`.

`frontend/scripts/sync-open-roster.mjs` reads the open-roster worktree and writes that file. It looks at:

- `docs/OPEN-ROSTER-SPEC.md`
- `protocol/abi/open/*.json` for the hook ABI (a file that contains `commit`, `reveal`, and `getState`) and the public router ABI (a file with a non-view swap function)
- `deployments/<lane>/open-roster/deployment.json`
- `deployments/<lane>/public-router/summary.json`
- `deployments/DEMO-DEPLOYMENTS-READY` when that file or directory exists

A field that is not in those files stays null. The UI then says the lane is not deployed yet and does not invent a hook, router, pool, or token. The Base router `0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7` is used only when one of those files contains it.

The three finalized v1 hooks are listed in the same module so the page can refuse them. They are not live targets:

| Chain | v1 hook |
|---|---|
| Ethereum Sepolia | `0xD519E52279248fa5D1e64B9201535C295fBB8040` |
| Base Sepolia | `0x26E1868D9A037C642DC85e9f96874Bb9858d4040` |
| Unichain Sepolia | `0xecAC20969ABf12542B1B5F28aF4931f3bE464040` |

`buildCommit` and `buildReveal` return an error for those addresses before a wallet request is created. They also require the published ABI to expose `commit(bytes32)` and `reveal(uint256[5], bytes32)` or `reveal(uint256[], bytes32)`. A different signature is not guessed.

## Keeper

`frontend/scripts/sync-keepers.mjs` reads `deployments/reactive/**/summary.json` from the protocol worktree. A record is kept only when the summary has a keeper adapter address, a reactive contract address, a hook, and a chain id taken from a destination-chain field or from the summary's lane explorer.

The current record is Ethereum Sepolia only, from `run-02/summary.json`: adapter `0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e`, reactive contract `0x9b5E9c365F74FeA300e759F617f8e9d785BdD591`, hook `0xD519E52279248fa5D1e64B9201535C295fBB8040`, epoch 3, and a `pause-rc` transaction. The page says that keeper watches the finalized v1 hook and that the recorded run paused it. Base Sepolia and Unichain Sepolia have no keeper record.

## Wallet and chain reads

The app uses an injected connector only. `frontend/src/live/wagmi.ts` registers the three testnets and polls every 3 seconds. Public RPC URLs live in `frontend/src/live/chains.ts`, with `VITE_RPC_<chainId>` as an optional comma-separated override. No API key is required and none is committed.

A transaction button disables on click, submits only after `simulateContract`, and stays disabled until `waitForTransactionReceipt` reports success. Approve and swap are one button: approve while the allowance is short, swap after the allowance covers the amount.

Commitments use `ForecastValidation.commitment` (`ENSEMBLELP_OCCUPANCY_V1`). The salt is stored in `localStorage` for that chain, hook, epoch, and account.

## Hosted site

The Azure URL still serves the synthetic studio. This change does not redeploy it. After merge:

```bash
RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh
```

The hosted content-security policy allows `connect-src` to the public RPCs in `chains.ts` so the browser can read the three testnets. The container image has no keystore and no private key.

## Regenerate

From `frontend/`, after the open-roster worktree or the reactive summaries change:

```bash
node scripts/sync-open-roster.mjs
node scripts/sync-keepers.mjs
```

`ENSEMBLELP_OPEN_ROOT` and `ENSEMBLELP_REACTIVE_ROOT` override the default sibling paths.
