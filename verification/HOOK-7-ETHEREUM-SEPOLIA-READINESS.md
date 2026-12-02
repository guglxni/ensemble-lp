# HOOK-7 Ethereum Sepolia execution readiness

**Verdict: READ-ONLY EXTERNAL PREREQUISITES AND DEPLOYER FUNDING CONFIRMED; EXECUTION REMAINS BLOCKED.** Chain 11155111, current block/gas, canonical Uniswap v4 contracts, the current unversioned Universal Router, Permit2, the CREATE2 proxy, the Reactive Lasna callback proxy, and all three public account balances were checked. Every requested contract returned nonempty runtime code at the pinned block. No official-address mismatch or empty-code result was found.

This was read-only. No code/config edit, Git operation, Forge/Anvil execution, wallet unlock, keystore/Keychain access, signing, faucet claim, transaction, deployment, credential use, explorer submission, publication, or hackathon submission occurred. Observations run through **2026-12-01T22:17:35Z**. Durable raw captures are under `verification/testnet-readiness/ethereum-sepolia/`.

## 1. Hard local gate

`verification/HOOK-6-VAULT-DEMO-SPEC-REVIEW-03.md` is a specification PASS, but the later `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md` is **FAIL / NOT APPROVED — 0 CRITICAL, 3 IMPORTANT, 2 MINOR**. No later HOOK-6 final acceptance artifact was found. The retained local evidence remains `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW` in the topology capture.

**Final integrated HOOK-6 acceptance on the exact frozen bytes remains the first hard gate.** The 2.5 ETH balance removes neither that gate nor the target-fork, live-simulation, frozen-manifest, and review requirements.

## 2. Network, block, gas, and finality

Ethereum's current network documentation identifies Sepolia as the recommended default application-development testnet and warns that testnet accounts/balances are separate from mainnet.[4] The official Uniswap v4 deployment page labels the target `Sepolia: 11155111`.[1]

Read-only calls used `https://ethereum-sepolia-rpc.publicnode.com`, the Ethereum Sepolia RPC host also present in retained Reactive MCP evidence. All balance and code reads below use the explicit block tag `0xbaf70d`, not a moving `latest` tag. Raw requests/responses and per-call timestamps are in `rpc-readonly-capture.json`; derived values are in `rpc-summary.json`.[12]

| Observation | Actual result | Retrieval time (UTC) |
|---|---|---|
| `eth_chainId` | `0xaa36a7` = **11155111** | 2026-12-01T22:13:45.605171Z |
| `eth_blockNumber` | **12,252,941** (`0xbaf70d`) | 2026-12-01T22:13:46.214820Z |
| Block hash | `0x86f472442dc0c6e20e1ae3da826d6d568e957b5a143091f6ff86ff00c043012e` | 2026-12-01T22:13:46.387611Z |
| Block timestamp | **2026-12-01T22:13:36Z** | Same block call |
| Block `gasLimit` / `gasUsed` | **199,609,569 / 24,567,210** gas | Same block call |
| Block `baseFeePerGas` | **8 wei** | Same block call |
| `eth_gasPrice` | **10 wei** = **0.00000001 gwei** | 2026-12-01T22:13:46.555203Z |
| `eth_maxPriorityFeePerGas` | **2 wei** | 2026-12-01T22:13:46.724761Z |
| `safe` / `finalized` blocks | **12,252,907 / 12,252,877**; head was 64 blocks above finalized | 2026-12-01T22:13:47.043230Z–22:13:47.214147Z |

These are point-in-time observations, not a deployment estimate or a future fee guarantee. Ethereum documents base fee plus priority fee, `maxFeePerGas`, and a gas limit that can change through validator signalling or network upgrades.[5] Re-read the head, block gas limit, base fee, priority fee, and fee history immediately before every simulation/broadcast; use EIP-1559 fee caps with reviewed headroom rather than hardcoding these values.

For each dependent step, require a successful receipt and exact state readback. Before final acceptance, require every receipt block to be at or below a freshly queried `finalized` block and its block hash to remain unchanged. Ethereum PoS uses 12-second slots and 32-slot epochs; checkpoint supermajority links provide finality, so a fixed confirmation count or a `latest`/`safe` read is not a substitute for the finalized check.[6]

## 3. Official addresses and runtime-code readback

The PoolManager, current unversioned Universal Router, StateView, and Permit2 addresses were parsed from the official Uniswap Sepolia listing before any code lookup.[1]
The CREATE2 proxy came from Uniswap's hook-deployment guide and the current Foundry CREATE2 guide.[2][3]
The Reactive callback proxy came from retained Lasna MCP evidence and the current official Reactive origins/destinations listing.[10]

`eth_getCode(address, 0xbaf70d)` returned nonempty code for every row. Hashes are **SHA-256 of raw runtime bytes**, not explorer verification or source-authenticity claims. Full hex is retained only in `rpc-readonly-capture.json`.

| Contract | Official/listed address | Runtime bytes | Runtime SHA-256 | Address/code mismatch |
|---|---|---:|---|---|
| PoolManager | `0xE03A1074c86CFeDd5C142C4F04F1a1536e203543` | 24,009 | `3696cbfe46ea47cba6b21efda7ef3e5340cb45327923bfc029ef63c6652197b5` | None |
| StateView | `0xe1dd9c3fa50edb962e442f60dfbc432e24537e4c` | 3,531 | `305e8bff2295466d069738f5d9932ece9788e3fe456e82e2aa585cf29d62f5db` | None |
| Universal Router, current unversioned row | `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b` | 19,540 | `eb3c56c399548364f753d0e8a363dcdbc626127e3000fdc589e93d31f1513786` | None |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `6d20e2ac68e651c195d261e36a41022a5f1572f653e57d8cd2ee6af4f4971c82` | None |
| CREATE2 Deployer Proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` | None |
| Reactive Lasna callback proxy for Ethereum Sepolia | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` | 218 | `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3` | None |

The Uniswap page also lists separate Universal Router 2.1.1 and 2.1.2 rows.[1] **Use the current unversioned `0x3A9D…F98b` row for this plan; do not silently substitute either legacy/versioned router.** Re-read the listing and repeat code readback at execution time, then freeze the exact router ABI, command encoding, and runtime hash.

The Reactive address agrees across `verification/reactive-mcp/network-lasna.json`, the official listing, and nonempty code readback. This proves deployment presence only. Reactive documents that callbacks arrive through the destination callback proxy and that a destination adapter must authenticate the proxy and authorized Reactive sender.[10][11] No callback adapter is part of the shortest core deployment; any keeper remains a separately specified/reviewed optional integration.

## 4. Public balances and operational funding

All results are at block **12,252,941**. No private material was accessed.

| Role | Public address | Balance | Transaction count | Readiness consequence |
|---|---|---:|---:|---|
| Deployer | `0x503906a0743D146cb0202b7De09e1218bd05285d` | **2.5 ETH** (`2500000000000000000` wei) | 0 | Deployer funding is present at this block; actual sufficiency still requires exact gas estimates and a reserve. |
| Curator A | `0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC` | **0 ETH** | 0 | Cannot pay for commit/reveal transactions without later authorized funding. |
| Curator B | `0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F` | **0 ETH** | 0 | Cannot pay for commit/reveal transactions without later authorized funding. |

The deployer funding prerequisite is therefore satisfied at the observed block, but curator operational funding is not. No faucet or transfer is needed or authorized by this audit. Recheck balances and nonces at execution; do not treat the observed nonce zero as a frozen future nonce.

## 5. Ethereum Sepolia deployment topology

The existing local integrated runner has 16 runtimes, including six libraries and a local PoolManager. Ethereum Sepolia preserves the protocol graph but **omits the local PoolManager**, binds canonical `0xE03A…3543`, replaces `LocalSwapRouter` with the current Universal Router, and omits local read/claim fixtures. The read-only artifact/constructor projection is `topology-readonly-summary.json`.

### 5.1 Six libraries and explicit linkage

Deploy one named stage per library in this dependency order:

| Order | Library | Direct creation/runtime dependency in current local artifacts |
|---:|---|---|
| 1 | `ForecastValidation` | None |
| 2 | `FiveRangeAllocationExecution` | None |
| 3 | `DirectExitExecution` | None |
| 4 | `DirectExitLegacy` | `FiveRangeAllocationExecution`, one link |
| 5 | `DirectExitEvidenceLib` | None |
| 6 | `DirectExitComparatorMath` | None |

Current downstream link counts are Router **10**, Scoring **2**, Hook **2**, and Vault **3**. Router links `DirectExitEvidenceLib` once, `DirectExitExecution` three times, `DirectExitLegacy` four times, and `FiveRangeAllocationExecution` twice; Scoring and Hook each link `ForecastValidation` twice; Vault links `DirectExitComparatorMath` once and `DirectExitEvidenceLib` twice. Recompute all counts from the finally accepted artifacts. Any auto-deployed library during another stage is a failed plan.

Current local runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes. Rebuild/reverify sizes on the frozen target manifest without assuming these historical values authenticate new linkage.

### 5.2 Ordered deployment and wiring

| Step | Action | Ethereum Sepolia input/binding |
|---:|---|---|
| 1 | Deploy six libraries | No constructor arguments; capture each address/receipt/runtime and pass explicit links downstream. |
| 2 | Deploy disposable TokenA/TokenB | Existing fixture shape `(name, symbol, 18)`. Freeze new explicitly labelled Sepolia test names/symbols, deploy both, then sort addresses numerically into `currency0 < currency1`. |
| 3 | Deploy `EnsembleRouter` | `(manager_, owner_) = (0xE03A1074c86CFeDd5C142C4F04F1a1536e203543, reviewed owner)`. Both are immutable and nonzero. |
| 4 | Deploy canonical `EnsembleScoring` | No constructor arguments; explicit `ForecastValidation` links. No mock or ABI-compatible substitute. |
| 5 | Mine and deploy fresh `EnsembleHook` with CREATE2 | Exact shape `(manager_, router_, scoring_, currency0_, currency1_, fee_, tickSpacing_, owner_, curators, weights)`; target values are canonical PoolManager, new Router, new Scoring, sorted tokens, `3000`, `60`, reviewed owner, `(curatorA, curatorB)`, and `(500000000000000000, 500000000000000000)`. Factory is `0x4e59b44847b379578588920cA78FbF26c0B4956C`. |
| 6 | Wire Hook | Owner calls `Router.setHook(hook)`; one-time call checks Hook manager/router identity. |
| 7 | Deploy `EnsembleVault` | `(router_, hook_, quoteDecimals_) = (new Router, new Hook, 18)`; constructor reads/binds PoolId, token order, and token decimals. |
| 8 | Wire Vault | Owner calls `Router.setVault(vault)`; one-time call checks Router/Hook/PoolId/token identity. |
| 9 | Initialize fixed pool | While Hook is IDLE, owner calls `Hook.initializePool(TickMath.getSqrtPriceAtTick(-120))`; read back slot0 and require opening tick `-120`. PoolKey is `(currency0, currency1, 3000, 60, Hook)`. |

For Hook mining, require `uint160(predictedHook) & Hooks.ALL_HOOK_MASK == Hooks.AFTER_SWAP_FLAG` (`0x40`), all other permission/return-delta bits false, empty code at prediction, and deployed address exactly equal to prediction. Uniswap requires actual-network Hook address mining and deployment with the same salt/creation identity.[2] Foundry documents that constructor arguments are part of initcode and that its default deterministic deployer is the proxy above.[3]

**Do not reuse the local Hook salt, address, PoolId, position salts, or linked initcode.** Chain ID, manager, tokens, roles, library addresses, Router, Scoring, and constructor arguments change the target identity. Recompute PoolId and all chain/domain-bound position salts from deployed target values.

### 5.3 Inputs still to freeze

Known public curator addresses and the funded deployer do not complete the manifest. Freeze all of the following before mining:

- Final accepted source/artifact hashes, dependency pins, Solc `0.8.26`, Cancun, via-IR, optimizer 200, and the complete explicit library map.
- Whether the funded deployer `0x503906a0743D146cb0202b7De09e1218bd05285d` is explicitly the immutable Router/Hook owner; funding alone does not prove that role selection. If another owner is chosen, freeze and review that address and its funding/signing path.
- Exact curator order `(0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC, 0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F)`, equal initial weights, and later curator gas funding.
- Disposable token names/symbols, mint recipients/amounts, resulting addresses, numeric token order, and 18/18 decimals readback.
- Actual six library, Router, Scoring, Hook, and Vault addresses; Hook salt, initcode hash, predicted address, PoolId, opening slot0, and position salts.
- Exact swapper/recipient identities, token funding, Permit2/Universal Router approvals and expirations, swap amounts/directions, minimum outputs, deadlines, empty hookData, and current Universal Router calldata.
- Epoch timing/configuration, demo marks explicitly labelled unauthenticated owner inputs, and any optional exit-claim configuration. Do not add an oracle or callback adapter to this shortest path.

### 5.4 Positions and current Universal Router swaps

Positions remain **direct v4-core positions owned by `EnsembleRouter`**, keyed by Router address, tick bounds, and deterministic salt. Do not deploy/substitute PositionManager. Use canonical StateView for offchain reads and StateLibrary onchain.

Replace `LocalSwapRouter` with `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b`. Uniswap's current v4 routing guide encodes a `V4_SWAP` command and, for exact-input single-pool swaps, the ordered actions `SWAP_EXACT_IN_SINGLE`, `SETTLE_ALL`, and `TAKE_ALL`, followed by `execute(commands, inputs, deadline)`.[7] Freeze and simulate both opposite-direction swaps against the actual PoolKey and selected router runtime; verify Hook events, tick chaining, token deltas, min-out, and zero hook delta. Universal Router owns no EnsembleLP position.

`LocalVaultStateReader` is omitted. `LocalVaultClaimSource` is omitted unless a separately reviewed test claim is intentionally required. Publicly mintable tokens are disposable testnet-only assets, never production/value-bearing assets.

## 6. Gas, evidence, finality, and explorer requirements

Before execution, estimate every exact sender/calldata transaction and budget the complete sequence: six libraries, two tokens, Router, Scoring, CREATE2 Hook, both wiring calls, Vault, pool initialization, mints/approvals, direct-core position operations, Universal Router swaps, curator commit/reveal, lifecycle/finalization, and intended exits. Keep a reviewed reserve for fee movement and retries. The observed 2.5 ETH is not a substitute for that budget.

`eth_estimateGas` and receipt `gasUsed` are diagnostics only; they do not replace the accepted local `gasleft()` operation-gas gates. Stop if any transaction exceeds its reviewed limit or the current block gas limit.

For every stage retain:

- Frozen artifact SHA-256, creation/runtime link and immutable references, exact linked creation input, ABI constructor arguments, sender/nonce, transaction hash, receipt status, block hash/number, contract address, and gas used.
- CREATE2 factory/salt/initcode hash/prediction/calldata/permission bits and pre/post `eth_getCode` results.
- Router manager/owner/Hook/Vault; Hook manager/Router/Scoring/owner/PoolKey/PoolId; Vault Router/Hook/PoolId/tokens/decimals/quote decimals; canonical Scoring runtime and ForecastValidation links.
- Pool slot0/opening tick, Router-owned position reads by owner/salt, token balances/allowances, canonical events, Hook swap events, Universal Router receipts, and finalized-block proof.
- Explicit unavailable states for unexecuted scenarios, owner-mark authenticity, economic performance, production security, and any optional Reactive path.

Etherscan currently lists Sepolia Testnet chain 11155111 as supported with free-tier API availability.[8] After separately approved publication, verify every EnsembleLP contract and library on Sepolia Etherscan using the frozen Standard JSON input, exact full compiler version, Cancun, via-IR, optimizer 200, constructor arguments, and explicit library addresses. Etherscan states that verification publishes source and that Standard JSON carries source/imports/settings; success must reproduce exact onchain bytecode.[9]

No explorer API key was requested, checked, or used. Explorer verification is additive evidence, not a substitute for raw runtime reconstruction. Source publication/license approval remains separate, and the root product license remains unselected.

## 7. Shortest safe fork + simulation checklist

No step below was executed in this read-only audit.

1. **Gate:** require a new final integrated HOOK-6 acceptance on one frozen artifact set; stop while quality review 02 remains NOT APPROVED.
2. **Freeze:** re-read official listings and repeat chain/code/gas/balance checks at a fresh pinned block. Freeze the complete manifest, roles, token metadata/order, library links, Hook inputs, router selection, swap calldata, and lifecycle vectors.
3. **Fresh target fork:** on a new Ethereum Sepolia fork with canonical PoolManager state, run the ordered deployment/wiring/pool-initialization sequence, then the accepted direct-core position lifecycle and both current-Universal-Router swap directions. Include the intended commit/reveal/finalize/exit paths rather than treating deployment receipts as demo acceptance.
4. **Negative controls:** prove rejection/stop behavior for wrong chain/manager/router/runtime/link, wrong owner/curator, wrong token order/decimals, occupied or wrong-permission Hook address, conflicting/existing PoolId, stale state, insufficient token funding/allowance, min-out failure, and late/mutated operations.
5. **Live read-only simulation:** immediately before any future authorized broadcast, `eth_call` and `eth_estimateGas` every exact transaction with its real sender and calldata, including the CREATE2 factory call, one-time wiring calls, Vault creation, pool initialization, direct-core operations, and Universal Router swaps. Require expected return data, events/state diffs, and gas bounds.
6. **Stop conditions:** any source/hash/official-address drift, unexpected library deployment, role mismatch, occupied prediction, wrong immutable/PoolId/token order, simulation revert, unexpected state diff, or insufficient estimated budget aborts before signing.
7. **Only after separate execution authorization:** broadcast in the mapped order, authenticate each receipt/readback, wait for finalized evidence, and compare every result with the frozen manifest before making any testnet-success claim.

## 8. Known / unknown and current blockers

| Item | State |
|---|---|
| Chain 11155111, current head/gas, canonical code, CREATE2 proxy | **Known at captured block; recheck at execution** |
| Current unversioned Universal Router | **Known and code observed; exact current calldata still must be frozen/simulated** |
| Deployer 2.5 ETH | **Confirmed at block 12,252,941** |
| Curator A/B balances | **Zero; operational funding open** |
| Reactive Lasna Ethereum Sepolia callback proxy | **Official listing, MCP evidence, and 218-byte runtime agree; no adapter approved/deployed** |
| Final integrated HOOK-6 acceptance | **Open hard blocker; latest quality review is NOT APPROVED** |
| Testnet-specific runner | **Still required and separately reviewed; local-only runner is not public-chain execution tooling** |
| Frozen owner/token/library/contract/Hook/Vault/PoolId manifest | **Open** |
| Target-fork rehearsal and exact live simulations | **Not run; open** |
| Actual deployment gas and future fee sufficiency | **Unknown until exact estimates** |
| Explorer credential and source-publication/license approval | **Not checked/not granted** |
| Deployment, transactions, publication, submission, production security, oracle authenticity, economic outcome | **Not performed or claimed** |

Primary raw RPC evidence is complete for the requested checks. Retained secondary-endpoint attempts did not produce a successful independent corroborating read, so the report does not claim multi-RPC agreement.

## 9. Retrieval ledger

| Source | Retrieval time (UTC) | Durable capture |
|---|---|---|
| [1] Uniswap v4 deployments | 2026-12-01T22:12:36.354917Z; Markdown 22:17:19.404549Z | `uniswap-v4-deployments.raw/.txt`, `uniswap-v4-deployments-md.txt` |
| [2] Uniswap Hook deployment | 2026-12-01T22:12:36.355549Z; Markdown 22:17:20.890646Z | `uniswap-hook-deployment.raw/.txt`, `uniswap-hook-deployment-md.txt` |
| [3] Foundry CREATE2 | 2026-12-01T22:12:36.741556Z; Markdown 22:17:24.495978Z | `foundry-create2.raw/.txt`, `foundry-create2-md.txt` |
| [4] Ethereum networks | 2026-12-01T22:12:36.355675Z; Markdown 22:17:34.050425Z | `ethereum-networks.raw/.txt`, `ethereum-networks-md.txt` |
| [5] Ethereum gas | 2026-12-01T22:12:36.355769Z; Markdown 22:17:34.686521Z | `ethereum-gas.raw/.txt`, `ethereum-gas-md.txt` |
| [6] Ethereum PoS/finality | 2026-12-01T22:12:36.356539Z; Markdown 22:17:35.216150Z | `ethereum-pos-finality.raw/.txt`, `ethereum-pos-finality-md.txt` |
| [7] Uniswap v4 swap routing | 2026-12-01T22:15:30.294656Z; Markdown 22:17:21.787515Z | `uniswap-v4-swap-routing.raw/.txt`, `uniswap-v4-swap-routing-md.txt` |
| [8] Etherscan supported chains | 2026-12-01T22:12:36.759256Z; Markdown 22:15:32.132987Z | `etherscan-supported-chains.raw/.txt`, `etherscan-supported-chains-md.txt` |
| [9] Etherscan verification API | 2026-12-01T22:12:36.773715Z; Markdown 22:15:32.628528Z | `etherscan-verify-api.raw/.txt`, `etherscan-verify-api-md.txt` |
| [10] Reactive origins/destinations | 2026-12-01T22:12:38.263782Z | `reactive-origins-destinations.raw/.txt` |
| [11] Reactive callback contracts | 2026-12-01T22:12:38.276793Z | `reactive-callback-contracts.raw/.txt` |
| [12] Public read-only Sepolia RPC | 2026-12-01T22:13:45.605171Z–22:13:49.239454Z | `rpc-readonly-capture.json`, `rpc-summary.json` |

HTTP status, final URL, byte count, and SHA-256 for each retrieval are in `http-capture-manifest.json`. The scoped citation ledger is `ledger.json`.

## Sources

[1] https://developers.uniswap.org/docs/protocols/v4/deployments
    > "### Sepolia: 11155111

| Contract                                                                                                     | Address                                                                                                                              |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| [PoolManager](https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol)                              | [`0xE03A1074c86CFeDd5C142C4F04F1a1536e203543`](https://sepolia.etherscan.io/address/0xE03A1074c86CFeDd5C142C4F04F1a1536e203543#code) |
| [Universal Router](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol)       | [`0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b`](https://sepolia.etherscan.io/address/0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b#code) |
| [Universal Router 2.1.1](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol) | [`0x7dfd4f31be6814d2906bde155c3e1b146eac1468`](https://sepolia.etherscan.io/address/0x7dfd4f31be6814d2906bde155c3e1b146eac1468#code) |
| [Universal Router 2.1.2](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol) | [`0x7E4f6c5e954Da5c61B3423D81E2277431Ac043f3`](https://sepolia.etherscan.io/address/0x7E4f6c5e954Da5c61B3423D81E2277431Ac043f3)      |
| [PositionManager](https://github.com/Uniswap/v4-periphery/blob/main/src/PositionManager.sol)                 | [`0x429ba70129df741B2Ca2a85BC3A2a3328e5c09b4`](https://sepolia.etherscan.io/address/0x429ba70129df741B2Ca2a85BC3A2a3328e5c09b4#code) |
| [StateView](https://github.com/Uniswap/v4-periphery/blob/main/src/lens/StateView.sol)                        | [`0xe1dd9c3fa50edb962e442f60dfbc432e24537e4c`](https://sepolia.etherscan.io/address/0xe1dd9c3fa50edb962e442f60dfbc432e24537e4c#code) |
| [ReservesLens](https://github.com/Uniswap/v4-periphery/blob/main/src/lens/ReservesLens.sol)                  | [`0x0000001b173C3bbF3984D417d8614E3eed34865B`](https://sepolia.etherscan.io/address/0x0000001b173C3bbF3984D417d8614E3eed34865B#code) |
| [Quoter](https://github.com/Uniswap/v4-periphery/blob/main/src/lens/V4Quoter.sol)                            | [`0x68aFa8b853cAa7a2D40B0F6AEE5C4DbC147C8244`](https://sepolia.etherscan.io/address/0x68aFa8b853cAa7a2D40B0F6AEE5C4DbC147C8244#code) |
| [PoolSwapTest](https://github.com/Uniswap/v4-core/blob/main/src/test/PoolSwapTest.sol)                       | [`0x9b6b46e2c869aa39918db7f52f5557fe577b6eee`](https://sepolia.etherscan.io/address/0x9b6b46e2c869aa39918db7f52f5557fe577b6eee#code) |
| [PoolModifyLiquidityTest](https://github.com/Uniswap/v4-core/blob/main/src/test/PoolModifyLiquidityTest.sol) | [`0x0c478023803a644c94c4ce1c1e7b9a087e411b0a`](https://sepolia.etherscan.io/address/0x0c478023803a644c94c4ce1c1e7b9a087e411b0a#code) |
| [Permit2](https://github.com/Uniswap/permit2)                                                                | [`0x000000000022D473030F116dDEE9F6B43aC78BA3`](https://sepolia.etherscan.io/address/0x000000000022D473030F116dDEE9F6B43aC78BA3#code) |"
[2] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment
    > "Mine the address by finding a `salt` that produces a hook address with the desired `flags`, use the Foundry deterministic deployer when deploying via Foundry script. For most chains, CREATE2\_DEPLOYER contract address is [0x4e59b44847b379578588920ca78fbf26c0b4956c](https://book.getfoundry.sh/guides/deterministic-deployments-using-create2#getting-started)."
    > "Deploy the hook using CREATE2 with the `salt`, and compare the deployed address with the address mined:"
[3] https://getfoundry.sh/guides/deterministic-deployments-using-create2
    > "At a script's broadcast depth, Forge routes `new Counter{salt: salt}(){:solidity}` through the deterministic deployer at [`0x4e59b44847b379578588920ca78fbf26c0b4956c`](https://github.com/Arachnid/deterministic-deployment-proxy) by default. The wallet sends a transaction to the factory, which executes CREATE2. The constructor's `msg.sender` is therefore the factory."
[4] https://ethereum.org/en/developers/docs/networks
    > "**Sepolia is the recommended default testnet for application development**. The Sepolia network uses a permissioned validator set controlled by client & testing teams."
[5] https://ethereum.org/en/developers/docs/gas
    > "The price you pay per unit of gas is divided into two components: the `base fee` and the `priority fee` (tip).

The `base fee` is set by the protocol—you have to pay at least this amount for your transaction to be considered valid. The `priority fee` is a tip that you add to the base fee to make your transaction attractive to validators so that they choose it for inclusion in the next block."
    > "The amount by which the base fee is adjusted is proportional to how far the current block size is from the target. This is a linear calculation from -12.5% for an empty block, 0% at the target size, up to +12.5% for a block reaching the gas limit. The gas limit can fluctuate over time based on validator signalling, as well as via network upgrades. You can [view the changes in gas limit over time here](https://eth.blockscout.com/stats/averageGasLimit?interval=threeMonths)."
[6] https://ethereum.org/en/developers/docs/consensus-mechanisms/pos
    > "Whereas under proof-of-work, the timing of blocks is determined by the mining difficulty, in proof-of-stake, the tempo is fixed. Time in proof-of-stake Ethereum is divided into slots (12 seconds) and epochs (32 slots). One validator is randomly selected to be a block proposer in every slot. This validator is responsible for creating a new block and sending it out to other nodes on the network. Also in every slot, a committee of validators is randomly chosen, whose votes are used to determine the validity of the block being proposed. Dividing the validator set up into committees is important for keeping the network load manageable. Committees divide up the validator set so that every active validator attests in every epoch, but not in every slot."
    > "A transaction has "finality" in distributed networks when it is part of a block that can't change without a large amount of ETH getting burned. On proof-of-stake Ethereum, this is managed using "checkpoint" blocks. The first block in each epoch is a checkpoint. Validators vote for pairs of checkpoints that it considers to be valid. If a pair of checkpoints attracts votes representing at least two-thirds of the total staked ETH, the checkpoints are upgraded. The more recent of the two (target) becomes "justified". The earlier of the two is already justified because it was the "target" in the previous epoch. Now it is upgraded to "finalized". This process of upgrading the checkpoints is handled by **[Casper the Friendly Finality Gadget (Casper-FFG)](https://arxiv.org/pdf/1710.09437)**. Casper-FFG is a block finality tool for consensus. Once a block is finalized, it cannot be reverted or changed without a majority slashing of stakers, making it economically inviable."
[7] https://developers.uniswap.org/docs/protocols/v4/guides/swapping/routing
    > "Here, we're using `V4_SWAP`, which tells the Universal Router that we want to perform a swap on a Uniswap v4 pool. The specific type of swap (exact input or exact output) will be determined by the V4Router actions we encode later. As we saw earlier, we encode this as a single byte, which is how the Universal Router expects to receive commands."
    > "```solidity
// Encode V4Router actions
bytes memory actions = abi.encodePacked(
    uint8(Actions.SWAP_EXACT_IN_SINGLE),
    uint8(Actions.SETTLE_ALL),
    uint8(Actions.TAKE_ALL)
);
```

These actions define the sequence of operations that will be performed in our v4 swap:

1. `SWAP_EXACT_IN_SINGLE`: This action specifies that we want to perform an exact input swap using a single pool.
2. `SETTLE_ALL`: This action ensures all input tokens involved in the swap are properly paid. This is part of v4's settlement pattern for handling token transfers.
3. `TAKE_ALL`: This final action collects all output tokens after the swap is complete."
[8] https://docs.etherscan.io/supported-chains
    > "| Sepolia Testnet | 11155111 | Testnet | Free tier available |"
[9] https://docs.etherscan.io/contract-verification/verify-with-api
    > "Verifying a contract publishes its source code on the Etherscan-run explorer for that chain, so anyone can read it and confirm it matches the bytecode deployed on chain. You can verify from the explorer's [verify page](https://etherscan.io/verifyContract) in the browser, or programmatically through the API. This guide covers the API: submit the source, get a request ID, and poll for the result."
    > "Standard JSON input is the more reliable choice, since the settings travel with the source instead of being restated by hand."
[10] https://dev.reactive.network/origins-and-destinations
    > "| Ethereum Sepolia | ✅ | 11155111 |"
    > "| Chain | Origin / Destination | Chain ID | Callback Proxy | RPC
| Base Sepolia | ✅ | 84532 |
0x476F44b11F5C942c58f4c8E3d0300E5710743585 | Chainlist
| Ethereum Sepolia | ✅ | 11155111 |
0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4 | Chainlist
| Reactive Lasna | ✅ | 5318007 |
0x8888888888888888888888888888888888888888 |
https://lasna-rpc.rnk.dev/"
[11] https://dev.reactive.network/callback-contracts
    > "A callback contract lives on a destination chain and receives calls triggered by a reactive contract. When a reactive contract requests a callback, Reactive Network submits a transaction on the destination chain through a callback proxy, and that proxy calls your contract. From your contract’s side, nothing exotic happens: it’s an ordinary function call from an ordinary address. There’s no"
    > "callbackProxy_ is the callback proxy on the chosen chain, which becomes the contract’s service provider for payment."
[12] https://ethereum-sepolia-rpc.publicnode.com
    > ""chain_id_hex": "0xaa36a7",
  "chain_id": 11155111,
  "observed_block": 12252941,
  "observed_block_hex": "0xbaf70d",
  "block_hash": "0x86f472442dc0c6e20e1ae3da826d6d568e957b5a143091f6ff86ff00c043012e",
  "block_timestamp_unix": 1796163216,
  "block_timestamp_utc": "2026-12-01T22:13:36Z",
  "gas_limit": 199609569,
  "gas_used": 24567210,
  "base_fee_per_gas_wei": "8",
  "gas_price_wei": "10",
  "gas_price_gwei": "0.00000001",
  "max_priority_fee_per_gas_wei": "2",
  "safe_block": 12252907,
  "finalized_block": 12252877,
  "latest_minus_finalized": 64,"
