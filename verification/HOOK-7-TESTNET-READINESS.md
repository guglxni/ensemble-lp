# HOOK-7 Unichain Sepolia testnet readiness

**Verdict: READ-ONLY EXTERNAL PREREQUISITES CONFIRMED; EXECUTION REMAINS BLOCKED.** Canonical Uniswap v4 contracts, chain 1301, current gas limit, CREATE2 deployment support, token contracts, and official faucet routes were checked against current first-party sources and read-only RPC. No transaction, signing, faucet claim, wallet operation, deployment, credential use, Forge/Anvil execution, Git operation, publication, or submission occurred.

Report observations run through **2026-12-01T20:11:16Z**. Owned raw captures are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook7-testnet-readiness-kimi/`; that scratch location is temporary, so the material observations are reproduced below.

## 1. Hard local gate

The accepted production protocol through HOOK-5B and the approved core-only local demo are not the same as final acceptance of the integrated HOOK-6 Vault demo. The latest retained integrated-demo repair, `verification/HOOK-6-VAULT-DEMO-TOOLING-REPAIR-01.md:3-8,111-118`, says `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW` and still requires fresh independent specification review followed by quality/security review. `demo/vault/final-verification-summary.json:58-62` likewise records both reviews as pending. I found no later final integrated HOOK-6 acceptance artifact in `verification/`.

Therefore this is a conditional deployment plan, not authorization to broadcast. **Final integrated HOOK-6 acceptance on the exact frozen bytes remains the first hard gate.** The core-only approval in `verification/HOOK-6-DEMO-REVIEW-04.md` does not close it.

## 2. Official network and canonical deployments

Unichain's current network page specifies Unichain Sepolia chain ID **1301**, public RPC **https://sepolia.unichain.org**, native currency **ETH**, and explorer **https://sepolia.uniscan.xyz/**. The public RPC is marked not for production use.[9] The EVM page documents a one-second block time, **60,000,000** block gas limit, and **5,000,000** block gas target, and explicitly says to query the latest block because values can change.[10]

### Read-only RPC observations

All calls went to the official public RPC above. Raw requests and responses are retained in `rpc-readonly-capture.json`.

| Observation | Actual result | Retrieval time (UTC) |
|---|---|---|
| `eth_chainId` | `0x515` = **1301** | 2026-12-01T20:04:00.800221Z |
| `eth_blockNumber` | **69,303,015** (`0x4217ae7`) | 2026-12-01T20:04:03.425940Z |
| Latest block hash | `0x3d0ae185476fffc3a5520e6c5ba26f0ecc3d81b0c2c6969f975e87d1e93d4a35` | 2026-12-01T20:04:04.564521Z |
| Latest block timestamp | **2026-12-01T20:04:03Z** | Same block call |
| Latest block `gasLimit` / `gasUsed` | **60,000,000 / 344,819** gas | Same block call |
| `eth_gasPrice` | **1,500,000 wei** | 2026-12-01T20:04:05.745459Z |

The observed 60 million gas limit agrees with the current documentation. This is a point-in-time network observation, not a deployment gas estimate or a guarantee of future limits.

### Official address plus runtime-code readback

The current Uniswap v4 deployment page lists the PoolManager, StateView, current unversioned Universal Router, legacy Universal Router 2.1.2, and Permit2 entries for chain 1301[1]. The hook guide names the usual Foundry CREATE2 deployer and requires mining and deploying with the same flags, creation code, constructor arguments, factory, and salt[13]. WETH9 and Circle USDC are also listed on the official Unichain contract/token pages[8][19].

Every address below came from those official pages first, then returned nonempty runtime code from `eth_getCode(..., "latest")`. Hashes below are **SHA-256 of raw runtime bytes**, not explorer verification claims.

| Contract | Official address | Runtime bytes | Runtime SHA-256 |
|---|---|---:|---|
| PoolManager | `0x00B036B58a818B1BC34d502D3fE730Db729e62AC` | 24,009 | `dc7b333a7ca911e1db87cf24c9bfde8dbe35170e39a6b8a22cf17e1a14210938` |
| StateView | `0xc199F1072a74D4e905ABa1A84d9a45E2546B6222` | 3,531 | `3ccbfdb47f30a2ebf20df296d92a3a0c563302fa48c754f8808a98828a9d246c` |
| Universal Router, current unversioned row | `0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d` | 19,540 | `8b501aac0c52893b7caff8df78fee30a22f45be46ef0854f76b581f731d2efac` |
| Universal Router 2.1.2 | `0xDf38F24fE153761634Be942F9d859f3DBA857E95` | 24,380 | `5be4d180f34b22faa674d2d38141da30aee456f43c45ed30fb0746f864a536a9` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `0ad19652947bd83000f18d722a9c8ca34fbb0ee38aaff79aca13f1c5c297eeda` |
| WETH9 | `0x4200000000000000000000000000000000000006` | 2,865 | `b7f1451d79ae09d8b103e0634a5b9e6b7ffeaa472632537fff439a0cfe4388d2` |
| Circle USDC | `0x31d0220469e10c4E71834a79b1f276d740d3768F` | 1,798 | `bba62345c507b53a90beb5dadd2d9bb875a38642725d0dae83973ad8927d6271` |
| CREATE2 Deployer Proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |

The CREATE2 proxy's observed runtime hash equals the factory hash recorded in the local integrated-demo evidence, but the local Hook salt and address are **not reusable**: chain-specific manager, Router, Scoring, tokens, owner, curators, linked bytecode, and constructor arguments change the initcode and PoolId.

**Router selection caution:** the v4 deployment page has a newer unversioned Universal Router row and a separate 2.1.2 row, while the general Unichain contract-address page still presents the 2.1.2 address as Universal Router.[1][8] Re-read the v4 deployment page immediately before execution, select the then-current unversioned row deliberately, and record the exact router version and command encoding. Do not silently substitute the legacy address.

## 3. Faucet readiness

The official Unichain faucet page links Superchain for ETH, Circle for USDC, QuickNode for ETH, and thirdweb for ETH.[11] The following are read-only page observations; no address was entered and no claim was attempted.

| Official route | Asset | Current displayed route and requirements | Readiness assessment |
|---|---|---|---|
| [14] | Unichain Sepolia ETH | Latest page capture lists Unichain Sepolia, requires sign-in, and displays **0.01 test ETH every 24 hours**; onchain identity can increase the amount.[14] | Route displayed. Sign-in and actual eligibility/claim success remain untested. |
| [15] | Unichain Sepolia USDC | Unichain Sepolia appears in the live network selector. Circle says the public faucet needs no account and currently allows **20 USDC every 2 hours per address and blockchain**; reCAPTCHA applies.[15] | Available route for canonical USDC only; not needed for the exact 18/18 custom-token fixture. |
| [16] | Unichain Sepolia ETH | Base drip requires no QuickNode account or X post, but requires verification and a **small mainnet balance** on the claiming wallet. Cooldown is **12 hours per wallet per network**; the exact base amount appears only after entering an address.[16] | Potential blocker for a fresh test wallet. Amount and eligibility are unknown. |
| [17] | Unichain Sepolia ETH | Page displays **0.01 ETH/day** but also displayed `Checking Faucet` at capture time.[17] | Route exists; live availability and any later interactive checks were not proven. |

There is a documentation mismatch for Circle: the Unichain page says one USDC drip per network every hour, while Circle's current live page says 20 USDC every two hours per address and blockchain.[11][15] Use the provider's current displayed restriction at execution time and retain a fresh capture. Optimism also warns generally that faucet authentication varies and faucets can run out of funds.[18]

**Funding conclusion:** test ETH is still required for gas. No wallet balance or eligibility was checked. Superchain/thirdweb are the shortest displayed ETH routes, with QuickNode conditional on its mainnet-balance rule. None is a guaranteed successful claim.

## 4. Token decision

Read-only `decimals()`, `name()`, and `symbol()` calls returned:

- WETH9: `Wrapped Ether`, `WETH`, **18 decimals**.
- Circle USDC: `USDC`, `USDC`, **6 decimals**. Circle independently lists the same Unichain Sepolia address and warns that testnet tokens have no financial value.[19]

**Custom test ERC20s are needed to reproduce the current local topology exactly.** That topology uses two publicly mintable 18-decimal `MockERC20` fixtures. Canonical USDC/WETH would introduce a 6/18 mixed-decimal path and a different funding path; mixed-decimal behavior is expressly outside the canonical integrated demo. Choosing those canonical tokens therefore requires new local coverage and acceptance before Hook mining.

For the shortest testnet-only replay, deploy two explicitly labelled disposable 18-decimal test tokens using the existing local fixture artifact, sort their addresses numerically into `currency0`/`currency1`, and freeze their constructor arguments before mining. Their unrestricted mint is **testnet-only** and must never be represented or deployed as a production asset. Any new controlled-mint token implementation is a new artifact requiring its own local review, not a drop-in accepted fixture.

## 5. Exact deployment mapping from the current local topology

The local integrated runner deploys 16 runtimes, including six libraries and a new local PoolManager (`tools/vault_demo/local_vault_demo.py:1879-1908`). Testnet must preserve the protocol graph but **omit the new PoolManager** and bind to canonical `0x00B036B58a818B1BC34d502D3fE730Db729e62AC`. It must also replace local-only read/swap/claim fixtures as described below.

### 5.1 Libraries and explicit linkage

Deploy these six libraries in this order, with one named deployment stage and receipt for each:

| Order | Library | Direct library dependency in current integrated-demo graph |
|---:|---|---|
| 1 | `ForecastValidation` | None |
| 2 | `FiveRangeAllocationExecution` | None |
| 3 | `DirectExitExecution` | None |
| 4 | `DirectExitLegacy` | `FiveRangeAllocationExecution`, one creation/runtime link |
| 5 | `DirectExitEvidenceLib` | None |
| 6 | `DirectExitComparatorMath` | None |

Current downstream link expectations, which must be recomputed from the actual frozen artifacts rather than treated as permanent constants, are:

| Contract | Current explicit links |
|---|---|
| `EnsembleRouter` | 10 total: `DirectExitEvidenceLib` x1, `DirectExitExecution` x3, `DirectExitLegacy` x4, `FiveRangeAllocationExecution` x2 |
| `EnsembleScoring` | `ForecastValidation` x2 |
| `EnsembleHook` | `ForecastValidation` x2 |
| `EnsembleVault` | 3 total: `DirectExitComparatorMath` x1, `DirectExitEvidenceLib` x2 |

Pass already deployed library addresses explicitly to every later creation and script invocation. An auto-deployed library during another contract's stage is a failed deployment plan, not an acceptable shortcut.

### 5.2 Ordered contract sequence and constructor/wiring inputs

| Step | Action | Exact argument shape and binding |
|---:|---|---|
| 1 | Deploy the six libraries | No constructor arguments; capture each address and use the dependency order above. |
| 2 | Deploy test TokenA and TokenB | Local fixture shapes are `(name, symbol, 18)`. Freeze actual testnet names/symbols before mining; sort the resulting addresses into `token0 < token1`. |
| 3 | Deploy `EnsembleRouter` | `(manager_, owner_) = (canonical PoolManager, reviewed owner address)`. Both are immutable and must be nonzero. |
| 4 | Deploy canonical `EnsembleScoring` | No constructor arguments; link `ForecastValidation`. This is the real scoring runtime, not a mock or an unverified ABI-compatible substitute. |
| 5 | Mine and deploy `EnsembleHook` through CREATE2 | `(manager_, router_, scoring_, currency0_, currency1_, fee_, tickSpacing_, owner_, curators, weights) = (canonical PoolManager, Router, Scoring, token0, token1, 3000, 60, owner, [curatorA, curatorB], [500000000000000000, 500000000000000000])`. Use the exact linked creation code plus ABI constructor encoding and factory `0x4e59b44847b379578588920cA78FbF26c0B4956C`. |
| 6 | Wire Hook | Owner calls `Router.setHook(hook)`. It is one-time and checks Hook manager/router identity. |
| 7 | Deploy `EnsembleVault` | `(router_, hook_, quoteDecimals_) = (Router, Hook, 18)`. Its constructor reads and binds Router, Hook, PoolId, token order, and token decimals. |
| 8 | Wire Vault | Owner calls `Router.setVault(vault)`. It is one-time and checks Router/Hook/PoolId/token identity. |
| 9 | Initialize the fixed pool | While Hook is IDLE, owner calls `Hook.initializePool(TickMath.getSqrtPriceAtTick(-120))`. The immutable `PoolKey` is `(currency0, currency1, 3000, 60, Hook)`. Read back actual slot0 and require opening tick `-120`; then derive opening grid from actual slot0, not a caller-supplied tick. |

For step 5, require `uint160(predictedHook) & Hooks.ALL_HOOK_MASK == Hooks.AFTER_SWAP_FLAG` (`0x40`), predicted address code empty, deployed address exactly equal to prediction, and all other permission/return-delta bits false. Recompute `PoolId` from the deployed Hook's exact `PoolKey`; do not import the local PoolId.

Actual owner, curator, token, Router, Scoring, Hook, Vault, salt, initcode hash, and PoolId values are currently **unselected** and must be written into the frozen testnet manifest before execution. Changing any Hook constructor input or linked byte requires a fresh mine.

### 5.3 Roles, positions, marks, and swaps

- The Hook owner controls initialization and epoch administration; the same reviewed owner must perform the one-time Router Hook/Vault wiring. `Vault.configureExitSupport` also authorizes through `hook.owner()` (`protocol/src/EnsembleVault.sol:259-301`).
- The two curator addresses commit/reveal; their initial weights are equal WAD/2 values. Record all role addresses and read them back.
- Positions remain **direct v4-core positions owned by EnsembleRouter**, keyed by Router address, tick bounds, and deterministic salt. Do not deploy or substitute PositionManager for these positions.
- Owner-supplied marks remain unauthenticated demo inputs, not oracle evidence. Do not add a valuation/oracle adapter as part of this shortest path.
- Replace `LocalSwapRouter` with the deliberately selected canonical Universal Router for actual testnet swaps. Encode and simulate the exact Universal Router commands directly; no SDK or API integration is added. Universal Router is for swaps only, not for owning EnsembleLP positions.

## 6. Local-only fixtures that must not become production deployments

| Local artifact/input | Testnet treatment | Production boundary |
|---|---|---|
| Newly deployed local `PoolManager` | Omit; use canonical PoolManager | Never deploy a substitute manager for this topology |
| Publicly mintable `MockERC20` TokenA/TokenB | Disposable, explicitly labelled test tokens only | Never production assets or value-bearing pool tokens |
| `LocalSwapRouter` | Replace with canonical Universal Router | Not a production swap integration |
| `LocalVaultStateReader` | Omit; use canonical StateView for offchain reads and StateLibrary onchain | Script-only fixture |
| `LocalVaultClaimSource` | Omit unless a separately reviewed test claim is intentionally required | Not a production claim adapter; never configure it as a real claim source |
| Unlocked Anvil owner/curator accounts | Replace with reviewed testnet identities | Never use unlocked local accounts as public-chain roles |
| Owner marks such as `local-anvil-owner-marks-v1` | If reused, label as unauthenticated test input | Not authenticated pricing or economic evidence |

No test adversary, mock scoring module, synthetic backend response, or local evidence annotation is a deployment dependency.

## 7. Required dry-run, evidence, explorer verification, and readback

### Before any broadcast

1. Freeze the finally accepted source/artifact manifest, dependency pins, compiler settings, library addresses, all constructor arguments, roles, token order, and Universal Router selection.
2. Reconfirm chain ID, latest block gas limit, canonical runtime code, CREATE2 proxy code, and predicted Hook vacancy at a recorded block.
3. Rehearse the complete ordered sequence on a fresh target-chain fork using the canonical PoolManager state. Then simulate each intended live transaction with exact sender and calldata using read-only calls and gas estimation immediately before broadcast. Include the CREATE2 factory call, both one-time wiring calls, Vault construction, pool initialization, direct-core position operation, and Universal Router swap.
4. Require all simulations to succeed with the expected state diffs and events. Treat `eth_estimateGas` and receipt `gasUsed` as diagnostics only; they do not replace the local `gasleft()` operation-gas gate.
5. Stop on any source/hash drift, unexpected library deployment, wrong link/immutable, occupied Hook address, existing/conflicting PoolId, wrong token decimals/order, or role mismatch.

### Evidence to capture for every stage

- Frozen artifact name, exact SHA-256, creation/runtime `linkReferences`, and `immutableReferences`.
- Exact creation input, linked library map, ABI constructor arguments, sender, nonce where applicable, transaction hash, receipt status, block hash/number, contract address, and gas used.
- CREATE2 factory, salt, initcode hash, predicted address, permission bits, and factory calldata.
- Raw deployment-time and final `eth_getCode` results; reconstruct linked runtime and mask only artifact-declared immutable spans. Independently derive every immutable value from authenticated constructor/deployment identity.
- Router manager/owner/Hook/Vault; Hook manager/Router/Scoring/owner/PoolKey/PoolId; Vault Router/Hook/PoolId/tokens/decimals/quote decimals; canonical Scoring runtime and its ForecastValidation links.
- Pool slot0/opening tick, actual Router-owned position reads by owner/salt, token balances/allowances, canonical events, Hook swap events, and Universal Router receipts.
- Explicit unavailable states for owner marks, economic performance, production security, and any unexecuted scenario.

### Explorer source verification

Uniscan Sepolia supports contract source viewing and verification, and the current official deployment guide says Etherscan API V2 keys work for Unichain Sepolia.[20][21] After deployment, verify every EnsembleLP contract and library using the frozen Standard JSON inputs: Solc `0.8.26`, Cancun, via-IR, optimizer 200, exact constructor arguments, and explicit library addresses. The guide recommends verification during deployment because compilation parameters are then known.[20]

Explorer success is additive evidence, not a substitute for raw runtime reconstruction. Read back the verified source/settings and compare them with the frozen inputs. No explorer API key was requested or checked. Source verification publishes source and requires the separate publication/license approval; the root product license remains unselected.

## 8. Known / unknown table

| Item | State |
|---|---|
| Chain 1301, official RPC, ETH gas token, Uniscan explorer | **Known** from current official docs and RPC[9] |
| Current block gas limit | **Known at captured block:** 60,000,000; recheck at execution[10] |
| Canonical PoolManager and StateView | **Known and nonempty code observed** at the addresses above[1] |
| CREATE2 proxy | **Known and 69-byte runtime observed** at the official guide's address[13] |
| Universal Router | **Two official rows observed; current unversioned versus legacy selection must be reconfirmed**[1] |
| Canonical WETH/USDC | **Known, code and decimals observed; not fixture-equivalent**[8][19] |
| Faucet routes | **Known; claims, wallet eligibility, and future availability unknown**[11] |
| Final integrated HOOK-6 acceptance | **Not found; hard blocker** |
| Testnet-specific runner | **Missing.** Existing Vault runner is deliberately local-only and rejects external RPC/credentials; a separately reviewed runner is required |
| Owner/curator/test-token addresses and constructor metadata | **Unknown/unselected** |
| Hook salt/address/initcode/PoolId and Vault address | **Unknown until frozen testnet inputs and mining** |
| Target-chain deployment success, actual gas, pool vacancy, swap execution | **Unknown until fork rehearsal, live simulation, and authorized execution** |
| Canonical scoring runtime on chain 1301 | **Not deployed/verified by this audit** |
| Production oracle/marks, production security, economic outcome | **Unavailable and outside this readiness claim** |
| Explorer API credential and source-publication/license approval | **Unknown/not granted** |

## 9. Blockers and shortest safe execution checklist

### Current blockers

1. **P0 local acceptance:** close final integrated HOOK-6 specification and quality/security reviews on one frozen artifact set.
2. **P0 execution tooling:** build and review a testnet-specific runner; do not reuse the local-only runner as though it supported public RPC or signing.
3. **P0 funding:** obtain test ETH only after authorization and through a currently available official route; no claim has been tested.
4. **P0 frozen identities:** select owner, curators, test tokens, token metadata, and Universal Router version before mining.
5. **P0 target proof:** complete fresh fork rehearsal and exact live simulations; local Anvil success is not target-chain proof.
6. **P1 verification permission:** arrange explorer verification and separate source-publication/license approval without exposing credentials.

### Future authorized execution order

- [ ] Confirm the final HOOK-6 acceptance artifact and exact hashes; stop if absent or stale.
- [ ] Re-read all official sources and repeat the read-only RPC/code/gas checks at a fresh block.
- [ ] Freeze the reviewed testnet manifest and artifact graph; confirm runtime sizes and Cancun compatibility through the rehearsal rather than inference.
- [ ] Fund the reviewed test deployer with test ETH; capture only public balance/route evidence, never credentials.
- [ ] Deploy the six libraries explicitly in dependency order and authenticate each receipt/runtime.
- [ ] Deploy and sort the two disposable 18-decimal test tokens; do not deploy a PoolManager.
- [ ] Deploy Router with canonical PoolManager/owner, then canonical Scoring with explicit ForecastValidation links.
- [ ] Mine and simulate the AFTER_SWAP-only Hook using the exact final linked initcode and CREATE2 proxy; deploy only after every predicate passes.
- [ ] Call and read back `setHook`; deploy Vault; call and read back `setVault`.
- [ ] Simulate and initialize the exact fixed pool at tick `-120`; read back PoolKey, PoolId, and slot0 before opening an epoch.
- [ ] Execute the accepted lifecycle with Router-owned direct-core positions and canonical Universal Router swaps; omit all local-only fixtures and optional SDK/API work.
- [ ] Capture receipts, raw readbacks, linked runtimes, immutables, roles, events, balances, and limitations; then verify explorer source and independently compare every result with the frozen manifest.
- [ ] Report testnet execution only for actual successful receipts. Keep production security, oracle authenticity, economic performance, publication, and submission as separate unclaimed gates.

## 10. Retrieval ledger

| Source ID | Retrieval time (UTC) | Owned capture |
|---:|---|---|
| [1] | 2026-12-01T20:00:38.381213Z | `uniswap-v4-deployments.txt` |
| [8] | 2026-12-01T20:00:50.509519Z | `uniswap-contract-addresses.txt` |
| [9] | 2026-12-01T20:01:09.489827Z | `network-information-current.txt` |
| [10] | 2026-12-01T20:01:10.331967Z | `evm-equivalence-current.txt` |
| [11] | 2026-12-01T20:01:11.363929Z | `faucets-current.txt` |
| [13] | 2026-12-01T20:02:48.140018Z | `hook-deployment.txt` |
| [14] | 2026-12-01T20:07:22.914200Z | `faucet-browser-capture.json`, `superchain-browser.txt` |
| [15] | 2026-12-01T20:07:25.159495Z | `faucet-browser-capture.json`, `circle-browser.txt` |
| [16] | 2026-12-01T20:07:26.834380Z | `faucet-browser-capture.json`, `quicknode-browser.txt` |
| [17] | 2026-12-01T20:07:28.402225Z | `faucet-browser-capture.json`, `thirdweb-browser.txt` |
| [18] | 2026-12-01T20:02:51.589881Z | `optimism-faucets.txt` |
| [19] | 2026-12-01T20:02:56.365517Z | `circle-usdc-addresses.txt` |
| [20] | 2026-12-01T20:07:58.486534Z | `deploy-contract-guide.txt` |
| [21] | 2026-12-01T20:07:59.244426Z | `block-explorers.txt` |

## Sources

[1] https://developers.uniswap.org/docs/protocols/v4/deployments
    > "### Unichain Sepolia: 1301

| Contract                                                                                                     | Address                                                                                                                             |
| ------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| [PoolManager](https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol)                              | [`0x00b036b58a818b1bc34d502d3fe730db729e62ac`](https://sepolia.uniscan.xyz/address/0x00b036b58a818b1bc34d502d3fe730db729e62ac#code) |
| [Universal Router](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol)       | [`0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d`](https://sepolia.uniscan.xyz/address/0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d#code) |
| [Universal Router 2.1.2](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol) | [`0xDf38F24fE153761634Be942F9d859f3DBA857E95`](https://sepolia.uniscan.xyz/address/0xDf38F24fE153761634Be942F9d859f3DBA857E95)      |
| [PositionManager](https://github.com/Uniswap/v4-periphery/blob/main/src/PositionManager.sol)                 | [`0xf969aee60879c54baaed9f3ed26147db216fd664`](https://sepolia.uniscan.xyz/address/0xf969aee60879c54baaed9f3ed26147db216fd664#code) |
| [StateView](https://github.com/Uniswap/v4-periphery/blob/main/src/lens/StateView.sol)                        | [`0xc199f1072a74d4e905aba1a84d9a45e2546b6222`](https://sepolia.uniscan.xyz/address/0xc199f1072a74d4e905aba1a84d9a45e2546b6222#code) |"
[8] https://developers.uniswap.org/docs/unichain/technical-information/contract-addresses
    > "| WETH9            | Unichain Sepolia | [0x4200000000000000000000000000000000000006](https://sepolia.uniscan.xyz/address/0x4200000000000000000000000000000000000006) |"
[9] https://developers.uniswap.org/docs/unichain/technical-information/network-information
    > "## Unichain Sepolia Testnet

| **Chain Name**         | Unichain Sepolia                                                                      |
| ---------------------- | ------------------------------------------------------------------------------------- |
| **Chain ID**           | 1301                                                                                  |
| **Public RPC URL**     | [https://sepolia.unichain.org](https://sepolia.unichain.org) (Not for production use) |
| **Currency Symbol**    | ETH                                                                                   |
| **Block Explorer**     | [https://sepolia.uniscan.xyz/](https://sepolia.uniscan.xyz/)                          |"
[10] https://developers.uniswap.org/docs/unichain/technical-information/evm-equivalence
    > "| Block time in seconds          | 1          | 2          | 12             |
| Block gas limit                | 60,000,000 | 40,000,000 | 60,000,000     |
| Block gas target               | 5,000,000  | 20,000,000 | 30,000,000     |"
    > "These values can change through network upgrades and chain configuration updates. To read the current values, query the latest block with `eth_getBlockByNumber`: the block gas limit is in `gasLimit`, and on OP Stack chains the EIP-1559 denominator and elasticity are encoded in `extraData`."
[11] https://developers.uniswap.org/docs/unichain/tools/faucets
    > "The [Superchain Faucet](https://console.optimism.io/faucet) provides testnet ETH for Unichain Sepolia. Check the faucet for the current claim amount and frequency."
    > "[Circle](https://faucet.circle.com/) offers an easy-to-use Unichain testnet faucet. You can use it to claim Unichain Sepolia testnet USDC for free (one drip per network every hour)."
    > "[QuickNode Faucet](https://faucet.quicknode.com/unichain/sepolia) offers an easy-to-use multi-chain faucet that supports Unichain testnet. You can use it to claim Unichain Sepolia testnet ETH for free (one drip per network every 12 hours)."
    > "[thirdweb](https://thirdweb.com/unichain-sepolia-testnet) offers an easy-to-use Unichain testnet faucet. You can use it to claim Unichain Sepolia testnet ETH for free (one drip per network every 24 hours)."
[13] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment
    > "Mine the address by finding a `salt` that produces a hook address with the desired `flags`, use the Foundry deterministic deployer when deploying via Foundry script. For most chains, CREATE2\_DEPLOYER contract address is [0x4e59b44847b379578588920ca78fbf26c0b4956c](https://book.getfoundry.sh/guides/deterministic-deployments-using-create2#getting-started)."
    > "Deploy the hook using CREATE2 with the `salt`, and compare the deployed address with the address mined:"
[14] https://console.optimism.io/faucet
    > "Sign in to use the faucet"
    > "Anyone can claim 0.01 test ETH every 24 hours, or verify your onchain identity for more tokens."
    > "OP Sepolia

Base Sepolia

Unichain Sepolia"
[15] https://faucet.circle.com
    > "This Faucet is public and permissionless for anyone to use. There's no account required, and it can provide free access to testnet USDC and EURC on all supported blockchains."
    > "Developers can request 20 USDC on testnet every 2 hours, per address, and per blockchain."
    > "Sui Testnet
Unichain Sepolia
Worldchain Sepolia"
[16] https://faucet.quicknode.com/unichain/sepolia
    > "The base drip is free and requires no Quicknode account or post on X. We do require a small mainnet balance on the wallet you are using to claim. This is to prevent abuse and spam. Optional bonuses increase the amount but are never required."
    > "You can claim ETH once every 12 hours per network, and the exact base amount for Unichain Sepolia is shown on the next step, once you have entered a wallet address."
[17] https://thirdweb.com/unichain-sepolia-testnet
    > "Get free ETH fast and reliably. 0.01 ETH/day."
[18] https://docs.optimism.io/app-developers/tools-sdks/faucets
    > "Different faucets use different authentication methods, so you may have to try a few before you find one that works for you."
    > "Faucets can occasionally also run out of ETH, so if you're having trouble getting ETH from a faucet, try another one."
[19] https://developers.circle.com/stablecoins/usdc-contract-addresses
    > "| Unichain Sepolia | [`0x31d0220469e10c4E71834a79b1f276d740d3768F`](https://unichain-sepolia.blockscout.com/token/0x31d0220469e10c4E71834a79b1f276d740d3768F) |"
    > "Testnet tokens have no financial value"
[20] https://developers.uniswap.org/docs/unichain/guides/deploy-a-smart-contract
    > "Obtain an API key from [Etherscan](https://etherscan.io/apis). Etherscan API V2 keys work for Unichain Mainnet and Unichain Sepolia, which are both on the [supported chains list](https://docs.etherscan.io/supported-chains)."
    > "Verifying during deployment is recommended because compilation parameters are known at deployment time."
[21] https://developers.uniswap.org/docs/unichain/tools/block-explorers
    > "* View, verify, and interact with smart contract source code"
    > "* [Uniscan Sepolia](https://sepolia.uniscan.xyz/)"
