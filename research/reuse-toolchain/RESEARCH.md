# EnsembleLP GitHub reuse and implementation-toolchain audit

**Evidence cutoff:** 2026-11-19. **Status:** source/metadata audit only; product remains documentation-only. No clone, dependency installation, initialization, compilation, tests, deployment, commit, or publication was performed. Nothing in this report is an EnsembleLP test result. The future commands below are instructions only, not executed commands.

The structured record in [`repos.json`](./repos.json) is the canonical per-repository manifest. It records full SHA, branch, exact HTML URL, GitHub metadata, exact license-file path/blob where present, build facts, paths, API compatibility, risk and citations. A GitHub `license` API `null`/`NOASSERTION` is recorded as uncertainty, never as permission. Repository “HEAD” here means the branch-head commit resolved at retrieval, not a release recommendation.

## Decision

Use the **Uniswap v4 template as a starter**, pin a coherent set of core/periphery/OZ source revisions, and take **forge-std** as the test-only harness. Selectively reuse the **OZ BaseHook/CurrencySettler** pattern and carefully reviewed **Solady fixed-point math**. Treat **Reactive Omni** as the intended scheduler API, but do not import it until its missing license is resolved and compiler compatibility is addressed. Use **Chainlink EVM** interfaces from an immutable contracts release, not the current source-branch SHA, after confirming the target-chain feeds and licensing. Do not add Brevis to the MVP. The proposed probability scoring, tick-occupancy measurement, capital conversion, Ensemble vault, cash-flow-matched benchmark, HWM/performance fee, NAV and oracle failure logic must be implemented and tested specifically for EnsembleLP.[unverified]

### Candidate core toolchain

| Component and exact pin | License evidence at pin | Build / source and integration notes | Risk and decision |
|---|---|---|---|
| [Uniswap/v4-template](https://github.com/Uniswap/v4-template) `main` — `1fbf95547791f0821a170b88c750cb2e04e6818b` (requested `UniswapFoundation/v4-template` resolves to this canonical owner/name) [1][22] | Actual `LICENSE` is MIT, blob `381ddcd2a41e7e40d57492ce4d6d0c84d9a6e11d`; copyright saucepoint. [1] | Foundry; template config Solc 0.8.30, Cancun, `via_ir=false`. Start with `src/Counter.sol` and `test/Counter.t.sol`; retain/update harness, replace Counter. Its recursive submodule pins: forge-std `8bbcf6e3f8f62f419e5429a0bd89331c85c37824`, OZ uniswap-hooks `e59fe72c110c3862eec9b332530dce49ca506bbb`, hookmate `33408fbc15e083eb0bc4205fa37cb6ba0a926f44`. [45][70] | Template HEAD is older than current core/periphery. Do not accept those old submodule versions accidentally or float updates; explicitly choose one compatible set, record every gitlink. Example Counter hook is not an allocator. |
| [Uniswap/v4-core](https://github.com/Uniswap/v4-core) `main` — `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` [2][23] | No root LICENSE; exact `licenses/BUSL_LICENSE` blob `8cbb6192626642e1a1567d72ae4f14ef8f66539d` and `licenses/MIT_LICENSE` blob `e1ac41ac30d767545b24f6aae18d2ad2e40a907a`. Crucial: `src/PoolManager.sol` itself declares `BUSL-1.1`; interfaces/libraries require per-file SPDX review. BUSL change date says earlier of 2027-06-15 or another specified date, and additional use grant is an external condition. [42][43][44] | Foundry, exact Solc 0.8.26, Cancun, via IR. Reusable API/paths: `src/interfaces/{IHooks,IPoolManager}.sol`, `src/interfaces/callback/IUnlockCallback.sol`, `src/types/{PoolKey,PoolOperation,BalanceDelta}.sol`, `src/libraries/{Hooks,StateLibrary,TickMath,SqrtPriceMath,FullMath}.sol`. Core flow is `unlock` → authenticated `unlockCallback` → modify liquidity/swap/take/settle, with deltas netted before unlock ends; hooks permissions are encoded in low address bits. [43][44] | Essential interface dependency; **do not copy PoolManager or other BUSL files** absent affirmative rights analysis. Check exact file headers and current grant for every source imported/copied; compatibility binds code and compiler. |
| [Uniswap/v4-periphery](https://github.com/Uniswap/v4-periphery) `main` — `c6e4754dab11bd38c6f08ac51c3c868569e93d64` [3][24] | Actual root `LICENSE` blob `45956f48239f341f6a918ff3d23f5690b7d71959` contains MIT terms, while README at this same pin says GPL-2.0: **unresolved discrepancy; obtain legal review and inspect per-file headers** before copying. [66][69] | Foundry, Solc 0.8.26, Cancun, via IR with per-contract profiles. Candidate paths: `src/base/SafeCallback.sol` (PoolManager-only unlock callback), `src/V4Router.sol`, `src/PositionManager.sol`, `test/shared/HookMiner.sol`. Router pulls Permit2 and core dependencies; vault may instead implement a narrow `IUnlockCallback`. [65] | Useful examples/optional utilities only until license discrepancy cleared; align exact SHA with core and imported Permit2. Avoid bringing entire router/periphery graph into MVP. |
| [OpenZeppelin/uniswap-hooks](https://github.com/OpenZeppelin/uniswap-hooks) `master` — `b5f10574f943911635754dd76ed6ce95858b7d93` [4][25] | Root `LICENSE` MIT, blob `e48e9e874f110cd49ddfbfed925db16156396be4`. README explicitly says experimental and not audited. [4] | Foundry, Solc 0.8.26, Cancun. Consider `src/base/BaseHook.sol`, `src/utils/CurrencySettler.sol`; `BaseHook` delegates to v4 IHooks callback surface and validates permissions/method shape. Callback selectors/signatures depend on exact v4 core. [46] | Candidate for scaffold and settlement helpers, not proof of security. Bind compatible core/periphery and OZ contracts versions; individually authorize callers and test hook permissions. |
| [Vectorized/solady](https://github.com/Vectorized/solady) `main` — `258f67cc71e39cff307b726939ade17e9d8bcf5c` [5][26] | Actual `LICENSE.txt` MIT, blob `455a8ddcbc70d2d84ba1e84339092251dd27f739`. Preserve file-level attribution, including upstream lineage where stated. | Foundry repo default Solc 0.8.36/Paris; library pragma supports older versions. Relevant paths: `src/utils/FixedPointMathLib.sol` (`lnWad`, `expWad`, `rpow`), `SafeCastLib.sol`, `SafeTransferLib.sol`. [47] | Selective math only; do not inherit its default compiler config. Establish bounded positive inputs, fixed-point scaling, rounding, overflow/domain behavior and per-epoch gas bounds. A math helper does not implement or establish a truthful/economic scoring mechanism. |
| [foundry-rs/forge-std](https://github.com/foundry-rs/forge-std) `master` — `15b2df92a05d4d2f76a06653872fefb287e0e01c` [6][27] | Repository provides `LICENSE-APACHE` blob `cf01a499fbc56499b51f087c7cad0cec85fabaaa` and `LICENSE-MIT` blob `28f98304ac6db414af24a4e9cb31407dd524329f`; `Test.sol` SPDX is `MIT OR Apache-2.0`. [64][74] | `forge install foundry-rs/forge-std`; test-only. `src/Test.sol`, `Vm.sol`, assertions/invariant helpers. Pin SHA rather than default install branch. | Standard dev dependency, not protocol contract. Choose and retain applicable license notices; tests still need to be designed and executed later. |
| [foundry-rs/foundry](https://github.com/foundry-rs/foundry) `master` — `9b2e485999acad0a92df356f60e068848e7e62a` [7][28] | `LICENSE-APACHE` blob `a7b8b5e6a6dc555ad43165aa5b8f65c120032468`; `LICENSE-MIT` blob `38bfa706247e8844c1cca9473ddf0262cde00c21`; API reports Apache-2.0. [73] | Rust workspace for Forge/Cast/Anvil/Chisel. Future developer should install and pin a **tested release**, not build project around moving `master`. | This repo SHA is metadata provenance only, not a reproducible binary toolchain version. Choose and record Foundry release separately. |
| [Reactive-Network/reactive-lib-omni](https://github.com/Reactive-Network/reactive-lib-omni) `master` — `3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8` [8][29] | Recursive tree contains **no LICENSE**; API `license=null`. No reuse rights inferred. | Foundry-style repo; exact `ISystemContract.sol` pragma `^0.8.29`. `src/interfaces/ISystemContract.sol` defines `CallbackConfiguration_V_1_0 {uint256 chainId; address recipient; uint64 gasLimit; bytes payload;}` and `requestCallbackV_1_0(config)`. `AbstractReactive` uses Omni `SYSTEM = 0x888…8888`, `onlySystem`; `AbstractCallback` authenticates proxy and reactive sender separately. [41][55][56][71] | Current API differs materially from legacy `0x…fffFfF`/ReactVM/`Callback` event patterns. Use as reference only until license clears; Solidity `^0.8.29` conflicts with core/template 0.8.26 strategy, requiring a separate compatible profile or a clean local interface after rights/API review. |
| [smartcontractkit/chainlink-evm](https://github.com/smartcontractkit/chainlink-evm) `develop` — `cfc3cc2381a2c83ba0e3242ed740609a800f5fff` [12][31] | Exact `LICENSE` blob `07d4ec712ee5a0d256a99ebad6f3157c84436edb`; source `LICENSE` says MIT portions and additional exceptions. API SPDX is `NOASSERTION`, not blanket permission. [75] | Canonical repo README says use immutable `contracts-v<version>` release, `forge install smartcontractkit/chainlink-evm@contracts-v<version>`, remap `@chainlink/contracts/=lib/chainlink-evm/contracts/`. Relevant interface `contracts/src/v0.8/shared/interfaces/AggregatorV3Interface.sol`; L2 uptime source paths exist, but `/dev` L2EP is labelled unaudited. [48][49] | Current SHA is `develop`, not a release lock; select/verify exact release before implementation. Validate feed address availability on target chain. `latestRoundData` needs positive answer, decimals scaling, timestamps/freshness and bounds. For supported L2s check uptime answer (`0` up, `1` down) and recovery grace; don't conflate writer interface `ISequencerUptimeFeed` with consumer's round-data interface. [76][77] |

## Optional, contrast and rejected candidates

| Candidate / pin | Finding and exact useful paths | Disposition / reason |
|---|---|---|
| [Reactive-Network/reactive-smart-contract-demos](https://github.com/Reactive-Network/reactive-smart-contract-demos) `main` `6fd02ce56d110762b9cecbacbf4374aa5951d491` [9][30] | Foundry examples `src/demos/basic/BasicDemoReactiveContract.sol`, `BasicDemoL1Callback.sol`, `src/demos/cron/README.md`. Demo uses `service.subscribe`, legacy `vmOnly`, and emits deprecated `Callback`; no LICENSE file/tree entry and API license null. [57] | **Reference-only.** No copying pending license; not current Omni typed API. Use official current API docs + omni interface instead. Current docs explicitly recommend typed `requestCallbackV_1_0`; first callback argument reserves the RVM address. [10][11][67][68] |
| [brevis-network/brevis-sdk](https://github.com/brevis-network/brevis-sdk) `main` `ab144820672d16962c0c4a7c6e074fa4e5ae68c2` [14][33] | MIT at `LICENSE` blob `a82350eeecfc61944917b20fdf5b98263abdbb7a`; Go 1.22 / toolchain 1.23.4; `sdk` builds Go app circuits and proof/prover flow. [59] | **Optional, defer MVP.** Could attest external historical data later; introduces a Go prover/service and circuit operations, not necessary to compute on-chain tick occupancy, forecast scores, or vault NAV. Not a Solidity runtime dependency. |
| [brevis-network/brevis-contracts](https://github.com/brevis-network/brevis-contracts) `main` `62c7a0ece6b7d6723c87b4731f01976ca9ed39ec` [15][34] | MIT root license. Inspected repo/readme metadata; no MVP source path selected. | **Not selected.** No demonstrated need for Brevis in the mechanism. Do not insert integration solely because it appears adjacent to existing UHI work. |
| [guglxni/STRATUM](https://github.com/guglxni/STRATUM) `main` `b1e98f489218f2048eeb5579091997a6ab46ba29` [16][35] | MIT root license; user source. Read `src/libraries/EpochAccounting.sol`, `src/peripherals/reactive/EpochSettler.sol`, `src/peripherals/reactive/AbstractReactive.sol`, `src/StratumHook.sol`, `test/unit/EpochAccounting.t.sol`. `EpochAccounting` covers senior obligation, elapsed linear vesting and surplus/shortfall; `EpochSettler` shows event-topic subscription, operator fallback and epoch-close callback routing. [50][51][52] | **Pattern reference only**, despite user's UHI9-first-place self-report. The reviewed accounting is a senior/junior waterfall/vesting library, **not** a deposit-matched HODL/HWM NAV fee implementation. No HWM/benchmark source path found in selected tree query. Tests address its own primitives only; they do not prove those features or EnsembleLP reuse. Its local legacy Reactive abstraction must not be assumed current Omni-compatible. |
| [KaushalGoud/curator-vault](https://github.com/KaushalGoud/curator-vault) `main` — `860618b7ac3b236c6884ff0e5f91c218c1ec9f5c` (advanced from the earlier observed `68e9f787759afc8ca38762c9886f1d7aa9fe810f` during this audit) [20][39][77] | `src/CuratorVault.sol` includes single-curator v4 vault, invested/benchmark fields and `highWaterMark`; current README describes HODL/HWM performance fee and Brevis event proof. [78][79] | **Contrast/reference only:** no root LICENSE in recursive tree, API license null. The described proof establishes specified rebalance-event occurrence/range, not economic outperformance. Do not copy absent rights. |
| [Manuel-dev01/darwin](https://github.com/Manuel-dev01/darwin) `main` `59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e` [19][38] | MIT root. `src/modules/VaultModule.sol` contains oracle-priced shares and v4 vault/unlock flow; README describes multi-curator sleeves, HODL scoring, no-regret allocator and Reactive epochs. [54][63] | **Near-neighbor contrast.** Its stated mechanism allocates among sleeves based on realized per-epoch results, unlike EnsembleLP's required pre-execution probability vectors and occupancy score. No code copying recommended. README says active UHI11 development; statements reflect the inspected repo's claims. |
| [OoJae/hindsight-hook](https://github.com/OoJae/hindsight-hook) `main` `63efd09c79f903c50ceefcb935501915d9b8261b` [17][36] | MIT root; `src/HindsightHook.sol` and Reactive integration use markout/bond/refund pattern. [60] | **Contrast only.** EnsembleLP's markout is optional accounting attribution; do not import swapper fee surcharge/refund logic. Its source imports an older `v4-hooks-public` base; compatibility unverified. |
| [Hijanhv/lambda-protocol](https://github.com/Hijanhv/lambda-protocol) `main` `fabd4a7c60b7d814c3481b3ac80e0d4f34c5653f` [18][37] | MIT root; inspected `contracts/src/InsuranceVault.sol` and `contracts/src/LambdaReactive.sol`. README reports a two-sponsor prize and live status, treated as self-report only. [61] | **Contrast / operations reference only.** Cross-chain perpetual hedge/insurance scope differs. Don't reuse Reactive interface by assumption, deployed addresses, or claims; no winner status independently verified here. |
| [smartcontractkit/chainlink-brownie-contracts](https://github.com/smartcontractkit/chainlink-brownie-contracts) `main` `f82d1ac09fc5d3190600d308be99a4a509854686` [13][32] | Archived, deprecation commit; README says **do not use for new Foundry projects** and directs to `chainlink-evm` releases. [58] | **Rejected for adoption.** Source may be legacy reference, not new dependency. |

### Explicit implementation boundary

The STRATUM README and local legacy Reactive abstraction were also inspected; reuse remains pattern-only and current Omni compatibility is unestablished.[40][72]

No source inspected implements EnsembleLP as proposed. Implement from first principles, and then test/audit, at minimum: (1) curator identity, commit/reveal, replay/deadline and forecast normalization; (2) fixed-point logarithmic score, reference distribution, score clipping and weight update with bounded loops; (3) swap-path O(1) previous-bucket elapsed-time accumulator, epoch boundary close/rounding and duplicate-settlement safety; (4) allocation-to-v4-liquidity math with tick spacing, current balances, multi-range mint/burn, unlock delta settlement, max slippage and gas/no-trade policy; (5) vault shares and full asset/liability NAV, deposit/withdraw matching against a virtual cash-flow-matched passive index, high-water crystallization, fee solvency and no double charging; (6) Chainlink quote normalization, stale/invalid rounds, feed availability, price bounds and supported-L2 sequencer outage/grace handling; (7) callback sender/system authorization, callback payload RVM slot, replay/idempotence, failed/late automation, owner fallback, and a fail-closed fee-settlement / withdrawals-remain-available boundary. None of these criteria was executed or tested in this audit.

## Future developer: exact pin, clone, sparse/full verification and license procedure

The following command strings are **future instructions and were not run**. Replace examples with the chosen exact repo/SHA and compare all full IDs against `repos.json`. First verify a SHA exists (`gh api repos/OWNER/REPO/commits/FULL_SHA --jq .sha`) and equals the request; resolve metadata/default branch with `gh repo view OWNER/REPO --json url,defaultBranchRef,primaryLanguage` and capture branch head separately. Check out SHA detached, not a branch name.

Example full checkout and proof of exact HEAD:

```bash
git clone https://github.com/Uniswap/v4-core.git vendor/v4-core
git -C vendor/v4-core checkout --detach bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
test "$(git -C vendor/v4-core rev-parse HEAD)" = bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
git -C vendor/v4-core status --short
```

Example source-scoped sparse checkout (source/license inspection only; **not** proof of a complete imported graph):

```bash
git clone --filter=blob:none --no-checkout https://github.com/Uniswap/v4-core.git vendor/v4-core-sparse
git -C vendor/v4-core-sparse sparse-checkout init --cone
git -C vendor/v4-core-sparse sparse-checkout set src/interfaces src/types src/libraries licenses
git -C vendor/v4-core-sparse checkout --detach bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
test "$(git -C vendor/v4-core-sparse rev-parse HEAD)" = bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
```

For a template, run `git submodule update --init --recursive`, then compare `git submodule status --recursive` (including nested gitlinks) with the manifest; reject accidental floating or changed submodule SHA. For a true full audit use a full clone/recursive tree and include every transitively imported source and license in the lock/SBOM.

**License/notice gate before adoption:** record exact commit SHA, path, tree/blob ID, SPDX header, root and nested license/notice file blob IDs; inspect each directly imported and copied file plus all transitive vendored code. Retain notices and required attribution/modification notices. For v4-core evaluate the exact file SPDX and BUSL-1.1 additional use grant/change-date; never treat its MIT files as relicensing BUSL `PoolManager.sol`. For v4-periphery resolve the LICENSE-vs-README discrepancy before reuse. Reactive repos with no license stay blocked until explicit rights confirmation. Null/NOASSERTION is unknown. Review counsel where terms conflict or are unclear. Only after that gate should the future team record changes, hashes and selected license in the product SBOM and add compiler/test pins. Commands here were not executed.

## Retrieval limits and blockers

- GitHub facts were gathered through authenticated `gh` metadata/API; exact selected SHAs and selected key-file contents were queried. This was not a full clone, exhaustive source audit, legal opinion, security audit, or build/test run.
- Reactive's official current docs search output explicitly exposes `requestCallbackV_1_0`; direct `web_extract` of the Reactive site was blocked by the retrieval backend, so its API semantics are corroborated by exact SHA source from `reactive-lib-omni` and available official-doc search result, not a locally archived complete docs page. Its repository has no license, a hard reuse blocker. [8][10][11][41]
- The current Chainlink monorepo branch SHA is not the eventual release. Chainlink docs show L2 sequencer guidance; target Unichain feed existence/addresses/behavior were not checked. [12][76][77]
- No tests, compile, deployment, winner result, sponsor award, exact prize, source-code license opinion, or successful dependency integration is claimed.

## Sources

[1] https://github.com/Uniswap/v4-template
[2] https://github.com/Uniswap/v4-core
[3] https://github.com/Uniswap/v4-periphery
[4] https://github.com/OpenZeppelin/uniswap-hooks
[5] https://github.com/Vectorized/solady
[6] https://github.com/foundry-rs/forge-std
[7] https://github.com/foundry-rs/foundry
[8] https://github.com/Reactive-Network/reactive-lib-omni
[9] https://github.com/Reactive-Network/reactive-smart-contract-demos
[10] https://dev.reactive.network
[11] https://dev.reactive.network/reactive-library
[12] https://github.com/smartcontractkit/chainlink-evm
[13] https://github.com/smartcontractkit/chainlink-brownie-contracts
[14] https://github.com/brevis-network/brevis-sdk
[15] https://github.com/brevis-network/brevis-contracts
[16] https://github.com/guglxni/STRATUM
[17] https://github.com/OoJae/hindsight-hook
[18] https://github.com/Hijanhv/lambda-protocol
[19] https://github.com/Manuel-dev01/darwin
[20] https://github.com/KaushalGoud/curator-vault
[22] https://github.com/Uniswap/v4-template/tree/1fbf95547791f0821a170b88c750cb2e04e6818b
[23] https://github.com/Uniswap/v4-core/tree/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
[24] https://github.com/Uniswap/v4-periphery/tree/c6e4754dab11bd38c6f08ac51c3c868569e93d64
[25] https://github.com/OpenZeppelin/uniswap-hooks/tree/b5f10574f943911635754dd76ed6ce95858b7d93
[26] https://github.com/Vectorized/solady/tree/258f67cc71e39cff307b726939ade17e9d8bcf5c
[27] https://github.com/foundry-rs/forge-std/tree/15b2df92a05d4d2f76a06653872fefb287e0e01c
[28] https://github.com/foundry-rs/foundry/tree/9b2e485999acad0a92df356f60e068848e7e62a7
[29] https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8
[30] https://github.com/Reactive-Network/reactive-smart-contract-demos/tree/6fd02ce56d110762b9cecbacbf4374aa5951d491
[31] https://github.com/smartcontractkit/chainlink-evm/tree/cfc3cc2381a2c83ba0e3242ed740609a800f5fff
[32] https://github.com/smartcontractkit/chainlink-brownie-contracts/tree/f82d1ac09fc5d3190600d308be99a4a509854686
[33] https://github.com/brevis-network/brevis-sdk/tree/ab144820672d16962c0c4a7c6e074fa4e5ae68c2
[34] https://github.com/brevis-network/brevis-contracts/tree/62c7a0ece6b7d6723c87b4731f01976ca9ed39ec
[35] https://github.com/guglxni/STRATUM/tree/b1e98f489218f2048eeb5579091997a6ab46ba29
[36] https://github.com/OoJae/hindsight-hook/tree/63efd09c79f903c50ceefcb935501915d9b8261b
[37] https://github.com/Hijanhv/lambda-protocol/tree/fabd4a7c60b7d814c3481b3ac80e0d4f34c5653f
[38] https://github.com/Manuel-dev01/darwin/tree/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e
[39] https://github.com/KaushalGoud/curator-vault/tree/68e9f787759afc8ca38762c9886f1d7aa9fe810f
[40] https://github.com/Reactive-Network/reactive-lib/tree/f6990ce3526928d039fec78855b2004ff8d65c9f
[41] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/ISystemContract.sol
[42] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/licenses/BUSL_LICENSE
[43] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/PoolManager.sol
[44] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/interfaces/IHooks.sol
[45] https://github.com/Uniswap/v4-template/blob/1fbf95547791f0821a170b88c750cb2e04e6818b/src/Counter.sol
[46] https://github.com/OpenZeppelin/uniswap-hooks/blob/b5f10574f943911635754dd76ed6ce95858b7d93/src/base/BaseHook.sol
[47] https://github.com/Vectorized/solady/blob/258f67cc71e39cff307b726939ade17e9d8bcf5c/src/utils/FixedPointMathLib.sol
[48] https://github.com/smartcontractkit/chainlink-evm/blob/cfc3cc2381a2c83ba0e3242ed740609a800f5fff/contracts/src/v0.8/shared/interfaces/AggregatorV3Interface.sol
[49] https://github.com/smartcontractkit/chainlink-evm/blob/cfc3cc2381a2c83ba0e3242ed740609a800f5fff/contracts/src/v0.8/l2ep/base/BaseSequencerUptimeFeed.sol
[50] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/src/libraries/EpochAccounting.sol
[51] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/src/peripherals/reactive/EpochSettler.sol
[52] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/test/unit/EpochAccounting.t.sol
[54] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/src/modules/VaultModule.sol
[55] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractReactive.sol
[56] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractCallback.sol
[57] https://github.com/Reactive-Network/reactive-smart-contract-demos/blob/6fd02ce56d110762b9cecbacbf4374aa5951d491/src/demos/cron/README.md
[58] https://github.com/smartcontractkit/chainlink-brownie-contracts/blob/f82d1ac09fc5d3190600d308be99a4a509854686/README.md
[59] https://github.com/brevis-network/brevis-sdk/blob/ab144820672d16962c0c4a7c6e074fa4e5ae68c2/README.md
[60] https://github.com/OoJae/hindsight-hook/blob/63efd09c79f903c50ceefcb935501915d9b8261b/src/HindsightHook.sol
[61] https://github.com/Hijanhv/lambda-protocol/blob/fabd4a7c60b7d814c3481b3ac80e0d4f34c5653f/contracts/src/LambdaReactive.sol
[63] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/README.md
[64] https://github.com/foundry-rs/forge-std/blob/15b2df92a05d4d2f76a06653872fefb287e0e01c/src/Test.sol
[65] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/src/base/SafeCallback.sol
[66] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/LICENSE
[67] https://dev.reactive.network/events-%26-callbacks
[68] https://dev.reactive.network/debugging
[69] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/README.md
[70] https://github.com/Uniswap/v4-template/blob/1fbf95547791f0821a170b88c750cb2e04e6818b/foundry.toml
[71] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/ISubscriptionService.sol
[72] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/README.md
[73] https://github.com/foundry-rs/foundry/blob/9b2e485999acad0a92df356f60e068848e7e62a/LICENSE-MIT
[74] https://github.com/foundry-rs/forge-std/blob/15b2df92a05d4d2f76a06653872fefb287e0e01c/LICENSE-APACHE
[75] https://github.com/smartcontractkit/chainlink-evm/blob/cfc3cc2381a2c83ba0e3242ed740609a800f5fff/LICENSE
[76] https://docs.chain.link/data-feeds/l2-sequencer-feeds
[77] https://docs.chain.link/data-feeds/using-data-feeds
[78] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/src/CuratorVault.sol
[79] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/README.md
