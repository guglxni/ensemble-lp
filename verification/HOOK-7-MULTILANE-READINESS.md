---
document: hook-7-multilane-readiness
date: 2026-12-02
status: read-only external prerequisites observed; execution blocked
model: Kimi K3.1 Pro only
---

# HOOK-7 Unichain, Base, and Reactive multilane readiness

**Verdict: UNICHAIN SEPOLIA AND BASE SEPOLIA HAVE THE REQUIRED OFFICIAL UNISWAP V4 SURFACE AND NONEMPTY CANONICAL RUNTIMES; REACTIVE LASNA IS HEALTHY BUT HAS NO LISTED OFFICIAL UNISWAP V4 POOLMANAGER. ALL EXECUTION REMAINS BLOCKED.** The two LP lanes still have zero ETH for every recorded role, no accepted multilane runner/manifest, no fresh target-fork or live simulations, and no selected deployment identities. Lasna is optional monitoring or separately reviewed callback-keeper scope only, not an EnsembleLP LP lane.

This audit was read-only. It performed no code/config/production edit, Git operation, Forge/Anvil execution, wallet/Keychain access, signing, faucet claim, bridge, transaction, deployment, explorer submission, publication, or hackathon submission. The only new repository artifacts are this report and captures under `verification/testnet-readiness/multilane/`.

Official HTTP captures were retrieved from **2026-12-02T09:12:08.145429Z through 09:19:26.708462Z**. RPC observations run through **2026-12-02T09:18:17Z**. Raw requests/responses, derived summaries, HTTP status/final URL/byte counts/hashes, the scoped citation ledger, and the fresh Reactive MCP result are retained in that directory.

## 1. Binding authorization and current hard gates

`verification/HOOK-7-MULTILANE-AUTHORIZATION.md` authorizes later gated execution on Ethereum Sepolia `11155111`, Unichain Sepolia `1301`, and Base Sepolia `84532`, with Reactive Lasna `5318007` restricted to optional automation/monitoring. It requires independent chain-local tokens, libraries, Router, Scoring, Hook, Vault, PoolId, salts, receipts, and finality evidence; it does not authorize shared accounting, mainnet, publication, or submission.

The current local gates are still closed:

1. `verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-05.md`, SHA-256 `93e44bc41833da6eb6075077dcb0157430c1bbf725e947884361c2606603eafd`, remains the current design. Its independent review 05 is **FAIL — 0 CRITICAL, 0 IMPORTANT, 1 MINOR**, because the normative design requires freeze schema v5 while the validator and retained freeze use v4. Writer A/B remain blocked pending repair, regeneration, and a fresh zero-finding review. Review 05 SHA-256 is `29210f73cac0c612d8411f1d4229b008d209216c25e8e17e4216c074cfafe07f`.
2. HOOK-6 specification review 05 is PASS, but the later quality/security review 04 is **FAIL / NOT APPROVED — 0 CRITICAL, 0 IMPORTANT, 1 MINOR** for a real public-replay timeout cleanup hole. No `HOOK-6-VAULT-DEMO-ACCEPTANCE.md` exists. The reviewed spec/quality hashes are respectively `52e48c1395a687443f8146166f600cf6e5bb87d5ec97d23c01d6edb8e08ec208` and `14fd250d2ac7638a8724c138ac1ee6823c00456d3f4b9778bac09ac8b9afd581`.
3. No multilane design, implementation, proposed/final manifest, writer reviews, target-fork rehearsal, live simulation, or execution-acceptance ledger is approved by this report. The Ethereum-only design 05 cannot simply be relabelled for another chain.

## 2. Method and evidence limits

The PoolManager, StateView, current unversioned Universal Router, and Permit2 addresses were taken from the live official Uniswap v4 deployment page before RPC lookup.
Uniswap expressly warns against assuming identical addresses across chains.[1]
The CREATE2 proxy came from Uniswap's Hook deployment guide and Foundry's CREATE2 guide.[5][7]
Reactive callback proxies came from the official origins/destinations listing.[12]

Every runtime hash below is **SHA-256 of the raw bytes returned by `eth_getCode` at the stated pinned block**, not an explorer verification or source-authenticity claim. Nonempty code proves deployment presence only. Each LP lane used its official public RPC: Unichain `https://sepolia.unichain.org` and Base `https://sepolia.base.org`.[3][17] These are point-in-time, single-endpoint observations; no multi-RPC agreement is claimed.

The unified Uniswap feed was also captured. It declares `generatedAt=2026-11-09T21:49:59.000Z`, source repository `https://github.com/Uniswap/contracts`, and commit `3b872969fff4f5d807db916564f79843d722af36`; the derived record-by-record analysis is `uniswap-surface-analysis.json`.[2]

## 3. Fresh chain, block, gas, and finality observations

### 3.1 Unichain Sepolia `1301`

Pinned code/balance/nonce block: **69,350,507** (`0x422346b`). Raw capture: `rpc-unichain-sepolia-readonly.json`; derived values: `rpc-unichain-sepolia-summary.json`.

| Observation | Actual value |
|---|---|
| `eth_chainId` | `0x515` = **1301** |
| Pinned block hash | `0x97b602d06511f7df0ef5cf241118831092f52408543b7f8125ccb2ca2618d9e5` |
| Pinned block timestamp | **2026-12-02T09:15:35Z** |
| `gasLimit` / `gasUsed` | **60,000,000 / 165,735** gas |
| Block base fee | **500,000 wei** = **0.0005 gwei** |
| `eth_gasPrice` | **1,500,000 wei** = **0.0015 gwei** |
| `eth_maxPriorityFeePerGas` | **1,000,000 wei** = **0.001 gwei** |
| `safe` block | **69,349,937**, hash `0x96f0d0d1e6a98577b3d7a5356be51443a08e8a30a933118b501de97211d4e28f`, timestamp **09:06:05Z** |
| `finalized` block | **69,348,727**, hash `0x04ab0897a4fdcebb82b0aa95e4ab062aaf4ccca587301f70427121cc107c0dde`, timestamp **08:45:55Z** |
| Head minus safe / finalized | **570 / 1,780 blocks**, and **570 / 1,780 timestamp seconds** |
| Ten consecutive head intervals | **1 second each**; no `timestampMs` field returned |
| Client | `op-reth/v2.11.0-rc.1-f3c48c1d/x86_64-linux` |

The observed gas limit matches Unichain's documented 60 million; the documentation lists one-second blocks and a five-million gas target, while instructing integrators to query the latest block because values can change.[4] These values are not a deployment estimate or future fee guarantee.

### 3.2 Base Sepolia `84532`

Pinned code/balance/nonce block: **66,405,348** (`0x3f543e4`). Raw capture: `rpc-base-sepolia-readonly.json`; derived values: `rpc-base-sepolia-summary.json`.

| Observation | Actual value |
|---|---|
| `eth_chainId` | `0x14a34` = **84532** |
| Pinned block hash | `0xd286e2dd885c7ed578bf15578f836e0896108be5507a86454a136ecc74139dbc` |
| Pinned block timestamp | **2026-12-02T09:15:38Z**, with `timestampMs=1796202938400` (**09:15:38.400Z**) |
| `gasLimit` / `gasUsed` | **120,000,000 / 327,239** gas |
| Block base fee | **5,000,000 wei** = **0.005 gwei** |
| `eth_gasPrice` | **6,000,000 wei** = **0.006 gwei** |
| `eth_maxPriorityFeePerGas` | **1,000,000 wei** = **0.001 gwei** |
| `safe` block | **66,404,339**, hash `0xb2bc1db1c63120dd80f8b7de40d8c2cf0fab5ea908f8e071688e03231082067b`, timestamp **09:12:16Z** |
| `finalized` block | **66,399,274**, hash `0x2ab521b16777f14ac7ab0a2755e8596144375b56bdc3e84633ecdf06f43c9700`, timestamp **08:55:23Z** |
| Head minus safe / finalized | **1,009 / 6,074 blocks**, and **202 / 1,215 timestamp seconds** |
| Ten consecutive head intervals | **200 ms each** by `timestampMs`; whole-second deltas were eight zeroes and two ones |
| Client | `reth/v2.5.2-9e380dd/x86_64-unknown-linux-gnu/base/v1.5.6` |

The observed 120 million block gas limit and 200 ms canonical blocks match current Base documentation. Base also enforces a **16,777,216-gas per-transaction maximum**, so every future stage must satisfy both that cap and the current block limit.[8] The observed fees are not complete transaction-cost estimates.

### 3.3 Reactive Lasna `5318007`

Pinned code/balance/nonce block: **9,763,924** (`0x94fc54`). Raw capture: `rpc-reactive-lasna-readonly.json`; derived values: `rpc-reactive-lasna-summary.json`.

| Observation | Actual value |
|---|---|
| `eth_chainId` | `0x512577` = **5318007** |
| Pinned block hash | `0x9cde0a53a92f5f687e3ab2cbd6f330e5c404571a11d9bd6772ab86af24a66c22` |
| Pinned block timestamp | **2026-12-02T09:17:35Z** |
| `gasLimit` / `gasUsed` | **1,000,000,000 / 22,715** gas |
| Block base fee and `eth_gasPrice` | **100,000,000,000 wei** = **100 gwei** each |
| `eth_maxPriorityFeePerGas` | **12,000,000,000 wei** = **12 gwei** |
| Ten consecutive pinned-head intervals | Nine **1-second** intervals and one **2-second** interval |
| Client | `erpc/0.5.0/linux-amd64/go1.26.5` |

A separate single-batch finality read at **2026-12-02T09:18:17Z** returned the same block **9,763,963**, hash `0x305be3d32e4fe4403400d8e27988388e684caafdaf4f5429eb409f234f3d037c`, for `latest`, `safe`, and `finalized`; see `rpc-reactive-lasna-finality-batch.json`. This agrees with Reactive's documented roughly one-second blocks and instant finality on Reactive itself, but says nothing about origin-chain finality or destination inclusion.[13]

## 4. Official addresses and pinned runtime hashes

### 4.1 Unichain Sepolia

| Contract | Official/listed address | Runtime bytes | Runtime SHA-256 |
|---|---|---:|---|
| PoolManager | `0x00B036B58a818B1BC34d502D3fE730Db729e62AC` | 24,009 | `dc7b333a7ca911e1db87cf24c9bfde8dbe35170e39a6b8a22cf17e1a14210938` |
| StateView | `0xc199F1072a74D4e905ABa1A84d9a45E2546B6222` | 3,531 | `3ccbfdb47f30a2ebf20df296d92a3a0c563302fa48c754f8808a98828a9d246c` |
| Universal Router, current unversioned v4-page row | `0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d` | 19,540 | `8b501aac0c52893b7caff8df78fee30a22f45be46ef0854f76b581f731d2efac` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `0ad19652947bd83000f18d722a9c8ca34fbb0ee38aaff79aca13f1c5c297eeda` |
| CREATE2 Deployer Proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |
| Reactive Lasna callback proxy | `0x775c9B990ADe401060B78D0e98684eEf8d2466C1` | 218 | `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3` |

The v4 page's unversioned row is the requested swap-router selection for this plan.[1] **Catalogue discrepancy:** the captured unified feed instead has active `UniversalRouter` and `UniversalRouter#v2.1.2` records at `0xDf38F24fE153761634Be942F9d859f3DBA857E95`, while the v4 page separately labels that address `Universal Router 2.1.2` and lists `0xf705…be5d` as the unversioned row.[1][2] Do not silently substitute either address. Re-read both official artefacts and resolve the exact router ABI/source/runtime immediately before a future manifest freeze; stop if the selection remains ambiguous.

### 4.2 Base Sepolia

| Contract | Official/listed address | Runtime bytes | Runtime SHA-256 |
|---|---|---:|---|
| PoolManager | `0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408` | 24,009 | `d118017b1994bd7c21468eeb21f1fe639565cd7be3374b0d34019a04cd401182` |
| StateView | `0x571291b572ed32ce6751a2cb2486ebee8defb9b4` | 3,531 | `2126f1ea40fab33acc8acab49fdf39130907d841d868f402c30656f0d29835c5` |
| Universal Router, current unversioned v4-page row | `0x492e6456d9528771018deb9e87ef7750ef184104` | 19,540 | `03d63600ddf9f4b24e7befd48dc5cd7226d8786e6852a9b90663abe91b74ebae` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `2da86724b82ad70df1c34c36ba7e3fadc221f426ee68959ecdedfc56289366ce` |
| CREATE2 Deployer Proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |
| Reactive Lasna callback proxy | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` | 218 | `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3` |

Base's unified feed agrees with the v4 page for PoolManager, StateView, Permit2, and the current unversioned Universal Router.[1][2] The same byte lengths as other chains are not interchangeable runtime evidence; the actual hashes differ where shown.

The Reactive callback proxy runtime is identical on Unichain and Base at the captured blocks. That establishes code presence, not callback delivery, an authorized Reactive sender, or an EnsembleLP adapter. Reactive documents separate immutable callback-proxy and callback-sender authorization boundaries.[16]

## 5. Role balances and nonces

No wallet or credential was accessed. All reads use the pinned blocks above.

| Role | Public address | Unichain ETH / nonce | Base ETH / nonce | Lasna lREACT / nonce |
|---|---|---:|---:|---:|
| Deployer | `0x503906a0743D146cb0202b7De09e1218bd05285d` | **0 / 0** | **0 / 0** | **0 / 0** |
| Curator A | `0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC` | **0 / 0** | **0 / 0** | **0 / 0** |
| Curator B | `0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F` | **0 / 0** | **0 / 0** | **0 / 0** |

These are current observations, not frozen future nonces. Reusing a public EOA role across chains does not reuse its chain-local nonce or fund it; every lane needs an independent balance/nonce preflight. All newly deployed EnsembleLP contract addresses, salts, tokens, PoolIds, Vaults, and receipts must still be fresh.

## 6. Block-time, finality, and epoch-timing implications

### Unichain Sepolia

- Use canonical `latest` for current-state simulation, not Flashblocks `pending`. Unichain describes 200 ms Flashblocks as out-of-protocol preconfirmations; they do not change core consensus or establish finality.[19]
- The 900-second observation is nominally 900 one-second blocks, but the binding design uses timestamps and must remain timestamp-based. Do not introduce a block-count duration.
- Unichain is OP Stack. OP Stack distinguishes sequencer-included `unsafe/latest`, Ethereum-included `safe`, and Ethereum-finalized `finalized`; offchain actions should wait at least for `safe`, while final execution evidence should use `finalized`.[18]
- The observed finalized lag was 1,780 seconds. Do not inherit design 05's `finalityTimeoutSeconds=1800` as though it were proven chain-independent headroom; derive a reviewed timeout from fresh conditions and the actual receipt time.

### Base Sepolia

- Denim activated on Base Sepolia on **2026-10-21T18:00:00Z**. It produces five canonical blocks per second, while EVM `block.timestamp` remains whole seconds; timestamp-based logic is unaffected, but block-number durations are not.[10]
- The 900-second observation is nominally 4,500 canonical 200 ms blocks, not 900. Keep `observationDuration=900` in seconds, and test multiple blocks/swaps with the same EVM timestamp plus exact phase boundaries.
- Base documents distinct L2 inclusion (~200 ms), L1 batch inclusion (~2 minutes), and L1 batch finality (~20 minutes) stages.[9] A fast L2 receipt or Reactive observation is not L1 finality.
- Preserve optional `timestampMs` when available for evidence ordering, but never substitute it for the seconds-based EVM timestamp used by the contracts. Test its absence as well as its presence because Base marks the field optional.[10]

### Reactive Lasna and any later keeper

- Lasna's instant finality does not finalize a Unichain, Base, or Ethereum origin event. Bind the origin's own block hash/number and finality policy before reacting.
- A Reactive cron period is counted on Reactive, not on the origin chain. Do not convert a Base origin's 200 ms cadence into a Lasna cron interval.
- Read-only monitoring must label `latest`, `safe`, and `finalized` separately and retain transaction hash/log index, block hash/number, and observed time. No alert is a protocol stop mechanism.

## 7. Exact deployment-topology deltas from Ethereum design 05

The logical 39-stage sequence remains the accepted design-05 lifecycle, but every typed value, sender nonce, linked creation input, address, receipt, simulation, and evidence root must be regenerated for each target chain. Canonical PoolManager/StateView/Universal Router/Permit2 and the common CREATE2 proxy are external infrastructure, not reused EnsembleLP deployments.

| Design-05 stages | Unichain and Base chain-local requirement |
|---|---|
| S01–S06 | Deploy six libraries explicitly in order: `ForecastValidation`, `FiveRangeAllocationExecution`, `DirectExitExecution`, `DirectExitLegacy`, `DirectExitEvidenceLib`, `DirectExitComparatorMath`. `DirectExitLegacy` links `FiveRangeAllocationExecution`; recompute every downstream link from the frozen artifacts. No auto-deployed library is acceptable. |
| S07–S08 | Deploy two new, explicitly disposable 18/18-decimal tokens with chain-specific names/symbols and constructor arguments. Read back decimals/code, then sort addresses numerically into `currency0 < currency1`. Do not substitute canonical mixed-decimal USDC/WETH for the accepted fixture. |
| S09 | Deploy a new `EnsembleRouter(manager_, owner_)` with that lane's canonical PoolManager and reviewed owner. |
| S10 | Deploy canonical `EnsembleScoring`, explicitly linked to the new `ForecastValidation`; no mock or unverified ABI-compatible module. |
| S11 | Mine and deploy a **fresh** `EnsembleHook` through the verified CREATE2 proxy using exact linked initcode and `(manager, router, scoring, currency0, currency1, 3000, 60, owner, (curatorA, curatorB), (500000000000000000, 500000000000000000))`. Require only `AFTER_SWAP_FLAG=0x40`, empty predicted code, and deployed address equal to prediction. Uniswap requires mining/deploying with the same flags, creation identity, factory, and salt.[5][7] |
| S12 | Owner calls new `Router.setHook(newHook)`; authenticate the one-time wiring readback. |
| S13–S14 | Deploy new `EnsembleVault(newRouter, newHook, 18)`, then owner calls `setVault`; recompute and bind the new PoolId/token/order identities. |
| S15 | While IDLE, initialize the new fixed pool at `TickMath.getSqrtPriceAtTick(-120)`, read back slot0, and require opening tick `-120`. Prove prior pool vacancy before this stage. |
| S16–S24 | Recompute mint amounts/recipients, Vault and Permit2 approvals, Permit2-to-current-Universal-Router approvals/expirations, and the deposit against fresh token and contract addresses. |
| S25–S31 | Recompute epoch configuration and timestamps, owner `openEpoch`, both curator commits, `beginReveal`, both private reveals, and `lockCohort`. Curator funding is required for commit/reveal; public reveal records retain hashes only. |
| S32 | Apply the five-range allocation to **direct v4-core positions owned by the new Router**, with fresh deterministic position salts and recomputed request/plan/position-set hashes. Do not deploy or substitute PositionManager. |
| S33–S34 | Execute both opposite-direction swaps through that lane's current unversioned Universal Router. Design 05's authenticated shape remains `execute(bytes,bytes[],uint256)` selector `0x3593564c`, command `0x10`, actions `0x060c0f` (`SWAP_EXACT_IN_SINGLE`, `SETTLE_ALL`, `TAKE_ALL`), empty hookData, zero msg.value, and original-caller recipient semantics, but the exact ABI/source/runtime and calldata must be resolved again for the selected chain router.[6] |
| S35 | Execute the accepted partial exit with fresh inventory/support hashes, operation-specific payout minima, residuals, and post-state evidence. |
| S36–S37 | Recompute `requestClose` and finalization against actual chain timestamps, complete occupancy, valid revealed forecasts, and canonical scoring. |
| S38–S39 | Remove the five-range positions and execute the full exit with fresh principal/fee decomposition, residual ledger, payout minima, and final zero/supply/support evidence. |

Omit the local PoolManager, `LocalSwapRouter`, `LocalVaultStateReader`, and `LocalVaultClaimSource`. Use canonical PoolManager/StateView and the selected Universal Router. Owner marks remain unauthenticated demo inputs, not oracle evidence. No Reactive callback adapter is in this topology.

**Isolation invariant:** no reused Hook salt/address/initcode hash, token, Router, Scoring, Vault, PoolId, position salt, policy/allocation/support hash, receipt, or finality proof is valid across lanes. There is no shared Vault, Router inventory, curator cohort state, liquidity, bridge, or cross-chain accounting.

## 8. Required manifest additions and rebinding

These are **requirements for the next reviewed design**, not an implemented schema. In addition to replacing every Ethereum-specific value, add the following exact fields or field groups:

| New field path | Required content |
|---|---|
| `chain.nativeCurrencySymbol` | `ETH` for Unichain/Base; `lREACT` for Lasna. |
| `chain.networkClass` | Explicit `OP_STACK_L2` or `REACTIVE_OMNI`; no implicit Ethereum-equivalent timing/finality. |
| `chain.officialNetworkUrl` | First-party network parameter page. |
| `chain.officialFinalityUrl` | First-party finality/confirmation semantics page. |
| `chain.officialDeploymentsFeedUrl` | Unified feed URL when available. |
| `chain.officialDeploymentsPageSha256` | Exact captured v4 deployment-page bytes. |
| `chain.officialDeploymentsFeedSha256` | Exact captured feed bytes, or null with an explicit unavailable reason. |
| `chain.officialDeploymentsFeedGeneratedAt` | Feed-declared generation time, distinct from retrieval time. |
| `chain.referenceBlock.observedAt` | RPC observation time. |
| `chain.referenceBlock.gasLimit` | Actual pinned block value. |
| `chain.referenceBlock.gasUsed` | Actual pinned block value. |
| `chain.referenceBlock.baseFeePerGasWei` | Actual pinned block value as a decimal string. |
| `chain.referenceBlock.timestampMs` | Optional exact RPC millisecond timestamp; null when absent. |
| `chain.safeBlock.{number,hash,timestamp}` | Actual safe-head observation. |
| `chain.finalizedBlock.{number,hash,timestamp}` | Actual finalized-head observation. |
| `chain.finality.requiredReceiptTag` | `finalized` for final execution acceptance. |
| `chain.finality.observedHeadMinusSafeBlocks` | Point-in-time diagnostic, not a confirmation rule. |
| `chain.finality.observedHeadMinusFinalizedBlocks` | Point-in-time diagnostic, not a confirmation rule. |
| `chain.finality.observedHeadMinusFinalizedSeconds` | Point-in-time diagnostic, not a timeout estimate. |
| `chain.timing.canonicalBlockTimeMilliseconds` | Documented cadence, e.g. 1000 or 200, clearly separated from EVM time. |
| `chain.timing.evmTimestampResolutionSeconds` | `1` for the current EVM timestamp semantics. |
| `chain.timing.timestampMsFieldObserved` | Boolean plus capture reference. |
| `chain.timing.blockNumberDurationsForbidden` | `true` for the accepted timestamp-based lifecycle. |
| `chain.limits.perTransactionGasMax` | Base `16777216`; use null/unknown rather than inventing a Unichain cap. |
| `chain.fees.includesL1DataFee` | True for these OP Stack lanes. |
| `chain.fees.totalEstimateEvidencePath` | Retained exact execution + L1 data/operator fee estimate evidence. |
| `chain.reactive.supportListed` | Whether the current official Reactive table lists the lane. |
| `chain.reactive.callbackProxy` | Nullable address with official-source binding. |
| `chain.reactive.adapterApproved` | False unless a separate adapter design and reviews pass. |
| `chain.reactive.mode` | `OFFCHAIN_READ_ONLY`, `REACTIVE_READ_ONLY`, or `CALLBACK_KEEPER`; never implied by chain support. |
| `preflight.roles.{deployer,curatorA,curatorB}.{address,balanceWei,nonce,blockTag}` | Fresh public role observations for this lane. |
| `funding.gasEstimateManifestPath` | Exact per-stage/per-role gas and fee budget evidence. |
| `funding.perRoleBudgetWei` | Reviewed smallest sufficient amount per role after estimates; currently unset. |
| `funding.reserveWei` | Reviewed fee-movement/retry reserve; currently unset. |
| `funding.routeUrl` | Official chain-local faucet or operational bridge route, if later needed. |
| `fork.{chainId,rpcUrl,pinnedBlock,canonicalRuntimeRootSha256,reportPath,reportSha256,status}` | Fresh target-fork identity and actual result. |
| `liveSimulation.{referenceBlock,exactSenderCalldataRootSha256,reportPath,reportSha256,status,l1FeeEvidencePath}` | Fresh exact live read-only simulation evidence. |
| `isolation.{reuseAcrossChainsForbidden,sharedVault,sharedInventory,sharedAccounting,bridgeRequired}` | Respectively true, false, false, false, false for the current protocol. |
| `evidence.{rpcCapturePath,httpCaptureManifestPath,captureRootSha256}` | Durable chain-local evidence binding. |
| `reviewBinding.multilaneDesignReview.{path,sha256,status}` | Fresh PASS for the generalized design. |
| `reviewBinding.chainReadiness.{path,sha256}` | Exact readiness report used by the lane manifest. |

Also rebind, rather than inherit, all existing `manifestId`, `schema`, `broadcastAuthorizationPath`, `chain.canonical.*`, `chain.referenceBlock`, `chain.rpcUrl`, `signers.*.startNonce`, `deployments.*`, `hook.*`, `pool.*`, `tokens.*`, `roles.*`, `policies.*`, `validity.*`, `lifecycle.*`, `universalRouter.*`, `sources.*`, `artifacts.*`, and all 39 `stages.*` values. Add `universalRouter.chainId`, `universalRouter.address`, `universalRouter.runtimeSha256`, and `universalRouter.officialRow="unversioned"` so router evidence cannot be imported from Ethereum by hash alone.

## 9. Required fork and live simulations

No Forge/Anvil or simulation was run in this audit. Before any future broadcast, each LP lane independently requires:

1. **Accepted frozen inputs:** close HOOK-6 and the multilane design/writer/review gates; freeze exact sources, dependencies, Solc 0.8.26/Cancun/via-IR settings, artifacts, library map, roles, token metadata, router selection, lifecycle vectors, and validity.
2. **Fresh target fork:** pin a new target block with the canonical PoolManager state and execute all 39 stages with exact senders/calldata, including mints/approvals, direct-core positions, both current-Universal-Router swap directions, curator lifecycle, partial exit, close/finalize, removal, and full exit.
3. **Chain-specific timing tests:** Unichain `pending` versus `latest`, safe/finalized transitions, and one-second boundaries; Base Denim 200 ms blocks, repeated whole-second timestamps, optional `timestampMs`, phase boundaries, and the 16,777,216-gas transaction cap.
4. **Negative controls:** wrong chain/manager/router/runtime/link, wrong owner/curator, wrong token order/decimals, occupied/wrong-permission Hook, existing PoolId, stale state, insufficient funding/allowance, min-out failure, late/mutated operation, replayed cross-lane evidence, and nonfinal receipt acceptance.
5. **Exact live read-only simulation:** immediately before any separately authorized broadcast, simulate every transaction with real sender/calldata at a fresh block, including CREATE2 factory input, one-time wiring, Vault construction, pool initialization, direct-core operations, swaps, commits/reveals, and exits. Require expected return data/events/state diffs and reviewed gas bounds.
6. **Complete fee budget:** `eth_estimateGas` covers execution gas, not the whole OP Stack cost. Base documents an additional L1 security fee, and OP Stack documents execution, L1 data, and operator-fee components; retain exact serialized-transaction L1-fee evidence and a reviewed reserve.[20][21]
7. **Finality:** after any future receipt, require its block to be at or below a freshly queried `finalized` head with unchanged block hash before final acceptance. Do not use a fixed confirmation count as a substitute.

Stop on official-address/runtime drift, wrong chain, role/nonce mismatch, occupied Hook prediction, conflicting pool, simulation mismatch, unexpected balance delta, missing finality, or any mainnet request.

## 10. Reactive Lasna readiness and decision

### Fresh MCP health and supported lanes

The ad-hoc read-only command `npx --yes mcporter call 'https://mcp.rnk.dev/mcp.get_network_info(network: "lasna")' --output json` exited 0. Reactive documents `get_network_info` as the network/capability/supported-lane probe.[15] The retained result is `reactive-mcp-get-network-info-lasna.json`, SHA-256 `b558e767f07aeed8ef23ed8525e4aeb22cb1347cc9bfc789907266a2a7c567fb`.

- Verdict **OK_NETWORK**, confidence `proven`, architecture `omni`, chain **5318007**, MCP-observed head **9,763,866**.
- Sequencer **SEQUENCER_MOVING**: committed frontier advanced from sequence `184332210` at height `9,763,867` to `184332231` at height `9,763,870`.
- Modules: `debug`, `eth`, `rnk`, `rpc`, `txpool`; `archive=false`. The tool warns that the load-balanced public RPC can vary capabilities and that historical calls/debug traces are unavailable.
- Fee parameters: `baseFeeGwei=100`, `extraGas=100000`, `maxChargeGas=50000`, `coeffPer1000=1000`, `live=true`.
- Supported listed lanes: Ethereum Sepolia `11155111` / proxy `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`; Base Sepolia `84532` / `0x476F44b11F5C942c58f4c8E3d0300E5710743585`; Unichain Sepolia `1301` / `0x775c9B990ADe401060B78D0e98684eEf8d2466C1`; Reactive Lasna `5318007` / MCP `callbackProxy=null`. The official web table separately lists Lasna `0x8888888888888888888888888888888888888888`; retain that distinction rather than treating the MCP null as a destination-proxy address.[12]

At pinned block `0x94fc54`, the Lasna system contract `0x8888888888888888888888888888888888888888` returned **239 bytes**, SHA-256 `c345f97abac5c88b4dc0ee59ba61763839236e8eb049fca93c0aabe04e6c71ab`. The MCP-listed cron emitter `0x0000000000000000000000000000000000fffFfF` returned **22,151 bytes**, SHA-256 `8b755716bee572efff431aaa729c75da94ac4aa8bc4a1bef0ceb247794638704`.

### Uniswap v4 surface decision

The live official Uniswap v4 deployment page contains **zero** occurrences of `Reactive`, `Lasna`, or `5318007`. The currently served unified feed contains **1,243 records**, but **zero** records matching chain ID `5318007`, chain name Lasna, or chain name Reactive. Therefore **no official canonical Uniswap v4 PoolManager on Lasna is established by the authoritative catalogues**.[1][2] This is a bounded listing result, not proof that no arbitrary lookalike bytecode exists.

Accordingly:

- **No EnsembleLP LP deployment on Lasna.** Do not deploy a substitute PoolManager or infer one from EVM compatibility.
- **Offchain read-only monitoring is allowed later** without EnsembleLP contract changes or lREACT. It can observe the independent LP lanes through ordinary RPC and retain explicit finality evidence.
- **An onchain Reactive observer** would be a new Reactive contract requiring separate review and lREACT, even without EnsembleLP write authority.
- **A callback keeper remains separately gated.** No callback adapter exists. A minimal adapter must authenticate both destination proxy and injected Reactive sender, preserve Hook phase/time checks, and provide idempotent replay-protected recovery.[16] Owner operations require a fresh owner/executor design; they cannot be added by pretending an adapter is the immutable owner.
- **No shared cross-chain allocation, Vault, bridge, or accounting** is approved.

### lREACT funding boundary

All three roles have **0 lREACT** and nonce zero at the pinned block. Reactive's official page documents conversion of Sepolia ETH at **1 ETH to 100 lREACT** and warns not to send more than 5 ETH per transaction; that maximum is not a recommended amount.[14] Record lREACT only as a later operational need after a separately approved Reactive contract/keeper exists and an exact deployment, execution, callback, debt/reserve, and retry budget has been reviewed. No lREACT is needed for offchain monitoring or the LP deployments themselves.

## 11. Funding and route restraint

- **Ethereum Sepolia first:** existing retained evidence says all three roles are funded; no bridge is needed. Recheck balances/nonces at execution.
- **Unichain/Base:** all roles are currently zero. Do not invent an amount. After exact chain-specific per-stage estimates, compute the smallest sufficient per-role budget plus reviewed reserve, then use an official route. Funding only the deployer leaves curator commit/reveal blocked.
- **Unichain:** current official documentation lists Superbridge support for Unichain Sepolia; previously captured official faucet routes remain leads, not proof of eligibility or availability.[19]
- **Base:** current official documentation lists multiple Base Sepolia test-ETH faucets and rate limits; a faucet can avoid an operational bridge, but no claim was attempted.[11]
- **Lasna:** no funding now. Any lREACT conversion is a later, separately approved operational action after a Reactive budget exists.

No operational bridge is part of EnsembleLP contract logic. Any later route requires fresh destination, amount, fee, code, simulation, receipt, and finality review before use.

## 12. Chain-by-chain known, unknown, and blockers

| Lane | Known now | Unknown / open | Current blockers |
|---|---|---|---|
| **Unichain Sepolia 1301** | Correct chain/RPC; fresh head/gas; one-second intervals; safe/finalized tags; official PoolManager/StateView/current unversioned UR/Permit2/CREATE2 and Reactive proxy all have nonempty pinned runtime; all role balances/nonces observed. | Actual gas/cost; faucet eligibility; owner/role freeze; token/library/Router/Scoring/Hook/Vault addresses; Hook salt/initcode/vacancy; PoolId/pool vacancy; position salts; finality timeout; target execution. | Zero ETH for all roles; v4-page/feed UR discrepancy; common HOOK-6/design-05 gates; no accepted multilane runner/manifest; no fork/live simulation; no broadcast authorization. |
| **Base Sepolia 84532** | Correct chain/RPC; fresh head/gas; live 200 ms `timestampMs`; safe/finalized tags; official canonical runtime set and Reactive proxy; all role balances/nonces observed; documented per-transaction cap. | Same deployment identities/vacancy/gas/funding unknowns as Unichain; exact Denim boundary behavior and L1-fee budget; finality timeout. | Zero ETH for all roles; common HOOK-6/design-05 gates; no accepted Base runner/manifest; no Denim-specific fork/live proof; no broadcast authorization. |
| **Reactive Lasna 5318007** | MCP `OK_NETWORK` and moving sequencer; correct chain/RPC; fresh gas/head; same-block latest/safe/finalized batch sample; system/cron runtimes; supported testnet lanes; zero lREACT/nonces. | Validator/decentralization and delivery guarantees; archive-dependent history; any actual callback adapter/sender; exact future keeper budget. | **No listed official Uniswap v4 PoolManager; LP deployment prohibited.** No adapter/design/review; zero lREACT only if a later Reactive contract is approved; no transaction or keeper authorized by this report. |

## 13. Recommended execution order

1. **Repair common gates first:** close HOOK-6 quality review 04 and final integrated acceptance; repair design 05's schema contradiction and obtain a fresh PASS. Then write and review a generalized multilane design with the fields and isolation rules above.
2. **Ethereum Sepolia:** retain it as the first liquidity lane because its roles are already funded. Complete the accepted runner, current manifest, fresh fork, exact live simulations, and separate broadcast authorization before any transaction.
3. **Unichain Sepolia:** after Ethereum's process is accepted, freeze the Unichain manifest, resolve the current-router catalogue discrepancy, rehearse the full lifecycle on a fresh fork, estimate exact per-role costs, then fund minimally and run live simulations before separate broadcast authorization.
4. **Base Sepolia:** repeat independently with Denim-specific timing and per-transaction-cap tests plus full L1-fee evidence. Do not reuse Unichain receipts, manifests, salts, PoolIds, or accounting.
5. **Reactive:** add offchain read-only monitoring only after it cannot block LP acceptance. Consider an onchain observer or callback keeper only through a new specification, then quality/security review, with explicit origin finality, authentication, replay, debt/gas, failure, and recovery evidence.

This ordering is a safety sequence, not a claim that any deployment is imminent or authorized to broadcast now.

## 14. Capture index

| Evidence | Path under `verification/testnet-readiness/multilane/` |
|---|---|
| HTTP status/final URL/bytes/SHA-256 | `http-capture-manifest.json` |
| Scoped citations and verbatim evidence | `ledger.json` |
| Official Uniswap page/feed analysis | `uniswap-surface-analysis.json` |
| Unichain raw RPC and summary | `rpc-unichain-sepolia-readonly.json`, `rpc-unichain-sepolia-summary.json` |
| Base raw RPC and summary | `rpc-base-sepolia-readonly.json`, `rpc-base-sepolia-summary.json` |
| Lasna raw RPC and summary | `rpc-reactive-lasna-readonly.json`, `rpc-reactive-lasna-summary.json` |
| Lasna same-request finality sample | `rpc-reactive-lasna-finality-batch.json` |
| Fresh Reactive MCP output and metadata | `reactive-mcp-get-network-info-lasna.json`, `reactive-mcp-capture.json` |

All retained runtime hashes and capture hashes are independently recomputed in the final verification artifacts accompanying this report.

## Sources

[1] https://developers.uniswap.org/docs/protocols/v4/deployments
    > "The latest version of `@uniswap/v4-core`, `@uniswap/v4-periphery`, and `@uniswap/universal-router` are deployed at the addresses listed below. Integrators should **no longer assume that they are deployed to the same addresses across chains** and be extremely careful to confirm mappings below."
    > "| [PoolManager](https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol)                              | [`0x00b036b58a818b1bc34d502d3fe730db729e62ac`](https://sepolia.uniscan.xyz/address/0x00b036b58a818b1bc34d502d3fe730db729e62ac#code) |"
    > "| [Universal Router](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol)       | [`0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d`](https://sepolia.uniscan.xyz/address/0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d#code) |"
    > "| [PoolManager](https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol)                              | [`0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408`](https://sepolia.basescan.org/address/0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408#code) |"
    > "| [Universal Router](https://github.com/Uniswap/universal-router/blob/dev/contracts/UniversalRouter.sol)       | [`0x492e6456d9528771018deb9e87ef7750ef184104`](https://sepolia.basescan.org/address/0x492e6456d9528771018deb9e87ef7750ef184104#code) |"
[2] https://developers.uniswap.org/deployments.json
    > ""generatedAt": "2026-11-09T21:49:59.000Z",
  "source": {
    "repo": "https://github.com/Uniswap/contracts",
    "commit": "3b872969fff4f5d807db916564f79843d722af36""
[3] https://developers.uniswap.org/docs/unichain/technical-information/network-information
    > "| **Chain ID**           | 1301                                                                                  |"
    > "| **Public RPC URL**     | [https://sepolia.unichain.org](https://sepolia.unichain.org) (Not for production use) |"
[4] https://developers.uniswap.org/docs/unichain/technical-information/evm-equivalence
    > "| Block time in seconds          | 1          | 2          | 12             |"
    > "These values can change through network upgrades and chain configuration updates. To read the current values, query the latest block with `eth_getBlockByNumber`: the block gas limit is in `gasLimit`, and on OP Stack chains the EIP-1559 denominator and elasticity are encoded in `extraData`."
[5] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment
    > "Mine the address by finding a `salt` that produces a hook address with the desired `flags`, use the Foundry deterministic deployer when deploying via Foundry script. For most chains, CREATE2\_DEPLOYER contract address is [0x4e59b44847b379578588920ca78fbf26c0b4956c](https://book.getfoundry.sh/guides/deterministic-deployments-using-create2#getting-started)."
[6] https://developers.uniswap.org/docs/protocols/v4/guides/swapping/routing
    > "Here, we're using `V4_SWAP`, which tells the Universal Router that we want to perform a swap on a Uniswap v4 pool."
    > "bytes memory actions = abi.encodePacked(
    uint8(Actions.SWAP_EXACT_IN_SINGLE),
    uint8(Actions.SETTLE_ALL),
    uint8(Actions.TAKE_ALL)
);"
[7] https://getfoundry.sh/guides/deterministic-deployments-using-create2
    > "To reliably deploy to deterministic addresses, your bytecode must be identical across all environments."
[8] https://docs.base.org/specifications/transactions/throughput-and-limits
    > "Base produces a canonical block every 200ms. Each block has its own hash, state root, receipts, and unsafe, safe, and finalized lifecycle."
    > "| Base Sepolia | 120,000,000 gas | 600,000,000 gas |"
    > "As of the [Azul hardfork](https://docs.base.org/upgrades/azul/exec-engine.md#transaction-gas-limit-cap), Base enforces a protocol-level per-transaction gas maximum of **16,777,216 gas (2^24)** via [EIP-7825](https://eips.ethereum.org/EIPS/eip-7825)."
[9] https://docs.base.org/specifications/transactions/transaction-finality
    > "For transactions on Base, finality is not a single time to wait for. Instead, there are 3 stages in time that each provide increasing security guarantees."
    > "The Ethereum L1 batch containing the transaction is older than 2 epochs, or 64 L1 blocks."
[10] https://docs.base.org/upgrades/denim/200ms-blocks
    > "Denim activated on Base Sepolia on October 21, 2026 at 18:00 UTC and on Base Mainnet on November 5, 2026 at 18:00 UTC, so 200ms native blocks are live on both networks and Flashblocks are retired."
    > "Denim keeps the Ethereum block header and its seconds-based `timestamp` unchanged. A BaseTime metadata deposit supplies the sub-second component."
    > "Logic that measures time with `block.timestamp` is unaffected."
[11] https://docs.base.org/get-started/get-funds
    > "Get free test ETH from one of these faucets. Each one rate-limits claims, usually to one per 24 hours."
[12] https://dev.reactive.network/origins-and-destinations
    > "Origin is the chain where events originate (and are read from). Destination is the chain where callbacks are delivered in response to those events. Mainnets and testnets must not be mixed: if the origin is a testnet, the destination must also be a testnet."
    > "| Base Sepolia | ✅ | 84532 |
0x476F44b11F5C942c58f4c8E3d0300E5710743585 | Chainlist"
    > "| Unichain Sepolia | ✅ | 1301 |
0x775c9B990ADe401060B78D0e98684eEf8d2466C1 | Chainlist"
[13] https://dev.reactive.network
    > "Reactive Network is an EVM automation layer built around reactive contracts, event-driven smart contracts for cross-chain, on-chain automation. It runs on CometBFT consensus, providing instant finality and roughly 1-second block times while maintaining full EVM compatibility."
[14] https://dev.reactive.network/reactive-mainnet
    > "Network Name: Reactive Lasna"
    > "RPC URL: https://lasna-rpc.rnk.dev/"
    > "Chain ID: 5318007"
    > "Currency Symbol: lREACT"
    > "Exchange rate: 1 ETH → 100 lREACT."
[15] https://dev.reactive.network/reactive-mcp
    > "get_network_info | Chain ID, system contract, cron emitter, supported origin and destination chains with their callback proxies, node capabilities, fee parameters, and whether the sequencer is ingesting origin-chain events right now."
[16] https://dev.reactive.network/callback-contracts
    > "callbackProxy_ is the callback proxy on the chosen chain, which becomes the contract’s service provider for payment."
    > "callbackSender_ is the reactive contract you’re authorizing. Both are stored immutably, so neither can be changed after deployment."
[17] https://docs.base.org/get-started/connect-to-base
    > "| RPC endpoint | `https://mainnet.base.org` | `https://sepolia.base.org` |"
    > "| Chain ID | `8453` | `84532` |"
[18] https://docs.optimism.io/op-stack/transactions/transaction-finality
    > "Under the hood, OP Stack nodes track three states: **unsafe**, **safe**, and **finalized**."
    > "Exchanges, bridges, and any service that takes an off-chain action based on a transaction should wait for at least the safe stage."
[19] https://developers.uniswap.org/docs/unichain
    > "Unichain supports 1-second block times, with 200 ms preconfirmations available through Flashblocks."
    > "You can bridge ETH and other supported assets from Ethereum L1 to Unichain through [Superbridge](https://superbridge.app), which supports both [Unichain Mainnet](https://superbridge.app/unichain) and [Unichain Sepolia](https://superbridge.app/unichain-sepolia)."
[20] https://docs.base.org/specifications/transactions/network-fees
    > "Every Base transaction consists of two costs: an L2 (execution) fee and an L1
(security) fee."
[21] https://docs.optimism.io/op-stack/transactions/fees
    > "OP Mainnet transaction fees are composed of an [Execution gas fee](#execution-gas-fee), an [L1 data fee](#l1-data-fee), and after the [Isthmus upgrade](https://docs.optimism.io/notices/upgrade-14#operator-fee), an [operator fee](#operator-fee)."
