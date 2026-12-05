# Live system

The judge-facing page is a wallet app on three testnets. Ethereum Sepolia (11155111), Base Sepolia (84532), and Unichain Sepolia (1301) share one chain switcher and the same actions: connect, read the open-roster epoch, commit, reveal, and swap.

The forecast studio and the live epoch are the same page. They read the open-roster hook on the chain you select. A transaction is sent only after the connected wallet confirms it. The deployments view is finalized v1 evidence.

## Addresses

Every live address the page will call is in `frontend/src/live/addresses.ts`, filled from `frontend/src/live/openRoster.generated.ts`.

`frontend/scripts/sync-open-roster.mjs` reads the open-roster worktree and writes that file. It looks at:

- `docs/OPEN-ROSTER-SPEC.md`
- `protocol/abi/open/*.json` for the hook ABI (a file that contains `commit`, `reveal`, and `getState`) and the public router ABI (a file with a non-view swap function)
- `deployments/<lane>/open-roster/deployment.json`
- `deployments/<lane>/public-router/summary.json`
- `deployments/DEMO-DEPLOYMENTS-READY` when that file or directory exists

The bound judge epoch is epoch 2, phase Commit. Swaps count only after activate moves that epoch to ACTIVE.

| Chain | Hook | Public swap router | Pool id | Commit | Reveal |
|---|---|---|---|---|---|
| Ethereum Sepolia | `0x4619f77908B6377a993F5E90B5dEf07F9Af48040` | `0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233` | `0xd9316b3b7001261752f85765d8e26b57978b4fb475740cee0ad4e3437f5b0919` | 2026-12-11 16:00:24 UTC | 2026-12-11 20:00:24 UTC |
| Base Sepolia | `0xb4904CF42970487C3fD53f7faA7546E6f2ecc040` | `0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7` | `0x25bd53b5116d92124328908bf47c898c76aa9187581f2696faa1ef2821f40843` | 2026-12-11 16:00:14 UTC | 2026-12-11 20:00:14 UTC |
| Unichain Sepolia | `0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040` | `0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7` | `0x1b0c71027e46625f012c9f8b75f3454728d6ce88cfacab64d034af225ad778fb` | 2026-12-11 16:00:17 UTC | 2026-12-11 20:00:17 UTC |

Those values match `deployments/judge-demo.json` and `deployments/DEMO-DEPLOYMENTS-READY`. The public router `0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7` is bound on Base because `deployments/base-sepolia/public-router/summary.json` names it, and on Unichain because that lane's open-roster deployment json names the same CREATE2 address. A field that is not in those files stays null. No address was invented.

The three finalized v1 hooks are listed in the same module so the page can refuse them. They are not live targets:

| Chain | v1 hook |
|---|---|
| Ethereum Sepolia | `0xD519E52279248fa5D1e64B9201535C295fBB8040` |
| Base Sepolia | `0x26E1868D9A037C642DC85e9f96874Bb9858d4040` |
| Unichain Sepolia | `0xecAC20969ABf12542B1B5F28aF4931f3bE464040` |

`buildCommit` and `buildReveal` return an error for those addresses before a wallet request is created. They also require the published ABI to expose `commit(bytes32)` and `reveal(uint256[5], bytes32)` or `reveal(uint256[], bytes32)`. A different signature is not guessed.

## Keeper

`frontend/scripts/sync-keepers.mjs` reads `deployments/reactive/**/summary.json` from the protocol worktree. A record is kept only when the summary has a keeper adapter address, a reactive contract address, a hook, and a chain id taken from a destination-chain field or from the summary's lane explorer.

The judge keeper is `deployments/reactive/judge-hooks/summary.json`: Lasna RC `0x86B17Bf9eA1029dE5974f7e460dAcf5860100553` (paused), Ethereum Sepolia adapter `0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c` for hook `0x4619f77908B6377a993F5E90B5dEf07F9Af48040`, and Base and Unichain adapter `0x94b45f08B554e6522b75F8B0388f312981FeD7E7` for hooks `0xb4904CF42970487C3fD53f7faA7546E6f2ecc040` and `0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040`. The pause did not close or finalize epoch 2. `proof-uni/state.json` records a separate Unichain v1 callback close and finalize for hook `0xecAC20969ABf12542B1B5F28aF4931f3bE464040` epoch 2. That file has no getCallbacks posting, so the proof is not fully attested and is shown only on the v1 lane.

On Ethereum Sepolia, Reactive closed and finalized v1 epoch 5 on hook `0xD519E52279248fa5D1e64B9201535C295fBB8040`. The retained proof matches the two finalized Lasna requests to the two finalized destination receipts. The finalization receipt used 1,786,948 gas against the configured 2,550,000 limit. The proof keeper was paused after the run. Lasna result posting remains unverified. [Ethereum callback evidence](../deployments/reactive/ethereum-callback-proof.json)

## Wallet and chain reads

The app uses an injected connector only. `frontend/src/live/wagmi.ts` registers the three testnets and polls every 3 seconds. Public RPC URLs live in `frontend/src/live/chains.ts`, with `VITE_RPC_<chainId>` as an optional comma-separated override. No API key is required and none is committed.

A transaction button disables on click, submits only after `simulateContract`, and stays disabled until `waitForTransactionReceipt` reports success. Approve and swap are one button: approve while the allowance is short, swap after the allowance covers the amount.

Commitments use `ForecastValidation.commitment` (`ENSEMBLELP_OCCUPANCY_V1`). The salt is stored in `localStorage` for that chain, hook, epoch, and account.

## Hosted site

The hosted site serves this page from the existing Azure Container App. Redeploy that app only with:

```bash
RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh
```

Do not create a new resource group. The hosted content-security policy allows `connect-src` to the public RPCs in `chains.ts` so the browser can read the three testnets. The container image has no keystore and no private key.

## Regenerate

From `frontend/`, after the open-roster worktree or the reactive summaries change:

```bash
node scripts/sync-open-roster.mjs
node scripts/sync-keepers.mjs
```

`ENSEMBLELP_OPEN_ROOT` and `ENSEMBLELP_REACTIVE_ROOT` override the default sibling paths.
