---
document: hook-10-reactive-independent-specification-review
verdict: PASS
reviewed_manifest: verification/HOOK-10-REACTIVE-IMPLEMENTATION-MANIFEST.json
reviewed_manifest_sha256: 62dd8a45d6fc3d1218c452b79a38bbfda8926919092be54f35e553a820574fb5
reviewer_model: fw-kimi-k31-pro
critical_findings: 0
important_findings: 0
minor_findings: 0
quality_security_review: MAY_START_ON_IDENTICAL_HASHES
root_forge_anvil: NOT_RUN
fork_testnet_broadcast: NOT_RUN
---

# HOOK-10 Reactive Solidity independent specification review

## Verdict

**PASS: 0 CRITICAL, 0 IMPORTANT, 0 MINOR findings. Fresh quality/security review may start on the identical 13 source/test hashes.**

The implementation conforms to design 02 and writer contract 02 within the local Solidity scope. The exact Cron100 identity, canonical callback ABI, two-sided destination authentication, immutable lane binding, replay handling, phase/time-derived transitions, rollback, real-Hook scoring behavior, value conservation, gas scope, and runtime sizes were independently checked. No production authority or production-source change was found.

This is a local specification verdict only. Root integrated Forge/Anvil, fork/differential simulation, deployment readiness, monitor acceptance, testnet execution, and each live lane remain separate gates.

## Reviewed packet and evidence boundary

- Design 02: `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md`, SHA-256 `1b55da4a260f9a4851976e90e0fb2f63956a0f501dee882fed279f94cb7b4561`.
- Writer contract 02: `docs/agents/REACTIVE-IMPLEMENTATION-02.md`, SHA-256 `532ab58691d911360fc6f949a90860a50e340edb3958643f1021b5c65e5b85ac`.
- Design review 02 PASS: `verification/HOOK-10-REACTIVE-DESIGN-REVIEW-02.md`, SHA-256 `abf2ef039382c6b7a63817d2e7caf6c788f2ae851524143e43f253072b9c5071`.
- Implementation receipt: `verification/HOOK-10-REACTIVE-IMPLEMENTATION.md`, SHA-256 `4e4ee5695087101a6d4539207d8231aedde232ed2e5a1e88e559af1ad03be812`.
- WriterA execution evidence was inspected at `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-writera-JSSjSNgD` and under `verification/reactive-mcp/keeper/implementation/`.
- Independent execution used only the fresh copy `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-spec-review-mJsCZKga/protocol`. No Forge or Anvil command ran in the repository root.
- MCP `OK_SOURCE` records were treated as static diagnostics, not as a security oracle, review substitute, deployment proof, or live callback evidence.

## Frozen file authentication

The delegated manifest hash reproduced exactly. All 13 reviewed files in the repository and fresh scratch copy matched these values before and after mutation replay:

| File | SHA-256 |
|---|---|
| `protocol/src/reactive/EnsembleEpochReactive.sol` | `05fa525ef8518fe0a5ebd77a5f4ddf5eb786465eaff4367c43c30201cd3b81bd` |
| `protocol/src/reactive/EnsembleReactiveAdapter.sol` | `b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab` |
| `protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol` | `01bd38343e951f23bc770cbb3368c972ed97613402d2a8b47c65a53b2bd0f085` |
| `protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol` | `17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed` |
| `protocol/src/reactive/types/ReactiveKeeperTypes.sol` | `362ebc68b6d8169b92529a6a34c9297f37545b6e690b790318a811b73dac64a6` |
| `protocol/test/reactive/EnsembleEpochReactive.t.sol` | `9e6d059ac55df8c3467ec03c2ff2a9452c6ec6571b9e7434a95728c7559f63fa` |
| `protocol/test/reactive/EnsembleReactiveAdapter.t.sol` | `7925d4a337707131907f28f0f07dcf8861d3a1bc23453006f74099f27a7ebd5c` |
| `protocol/test/reactive/ReactiveKeeperFuzz.t.sol` | `207e926013f858447363eab57456d25bf99d654a98110a73ec01440db5755bc5` |
| `protocol/test/reactive/ReactiveKeeperIntegration.t.sol` | `f716954b1f4a3bd87fcee40f84f9353a77214aa2da5843c1c04e7a64e4fec2d8` |
| `protocol/test/reactive/mocks/MockCallbackProxy.sol` | `ae47ceddfea09903431b0665fa8a1eb604d583a8e31122aaf8544b3194899584` |
| `protocol/test/reactive/mocks/MockFeeToken.sol` | `ca7f13d891ec98daf324013f678bf4bc4791d736fd96c8697b9900cda21f8b01` |
| `protocol/test/reactive/mocks/MockKeeperHook.sol` | `141d85abb26fd632247d6f71f6e5c14eca04a45c1e67d9cb3de256910b0f251e` |
| `protocol/test/reactive/mocks/MockOmniSystem.sol` | `9b7b58f99be07dee1347499e1498dec1746ecb42996d1f6502b1e67163548286` |

Unchanged production anchors also reproduced:

- `protocol/src/EnsembleHook.sol`: `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc`.
- `protocol/src/EnsembleEpochController.sol`: `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de`.
- `protocol/foundry.toml`: `75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39`.

## Independent execution

Toolchain: Foundry/Cast `1.5.0-stable`; forced compilation used Solc `0.8.26` with the repository's Cancun/via-IR profile.

| Command, run in the fresh scratch `protocol/` | Actual result |
|---|---|
| `forge fmt --check src/reactive test/reactive` | Exit 0 |
| `forge build --force` | Exit 0; 141 files compiled; compiler successful |
| `forge test --match-path 'test/reactive/**' -vv` | **54 passed, 0 failed, 0 skipped** |
| `forge test --match-path test/integration/ScoringLifecycle.t.sol -vv` | **14 passed, 0 failed, 0 skipped** |
| `forge test --match-path test/unit/EpochLifecycle.t.sol -vv` | **32 passed, 0 failed, 0 skipped** |
| `forge test --match-path test/integration/OccupancyLifecycle.t.sol -vv` | **10 passed, 0 failed, 0 skipped** |
| `forge test --match-path test/integration/DirectPositionLifecycle.t.sol -vv` | **26 passed, 0 failed, 0 skipped** |
| Final Reactive rerun after all mutations/restoration | **54 passed, 0 failed, 0 skipped** |

The requested relevant regressions total **82 passed**; Reactive plus relevant regressions total **136 passed**, with no failures or skips. The final post-mutation Reactive run recompiled five restored files successfully before passing.

### Independent mutation replay

All **15/15** mutation controls exited 1 for the intended non-compiler test failure, and all **15/15** reviewed files were restored byte-for-byte. The independent runner and logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-spec-review-mJsCZKga/mutations/`; its `summary.json` SHA-256 is `e1fe355a0cdc2fcd319c8329d2cf3a9dfd4cb487450b38404fa89fff907b8568`.

Covered controls: remove `onlySystem`; remove proxy authentication; remove RC authentication; remove PoolId, epoch, and config checks; omit transaction/log identity; consume on `NOT_DUE`; remove close postcondition; callback type alias; unsubscribe drift; reset budget on resume; skip debt cover; caller-supplied target; and malicious-mock token/native transfer against the unchanged conservation assertion.

## Specification-to-implementation findings

### Reactive contract: conforms

- `EnsembleEpochReactive.sol:65-83,144-199` fixes the Lasna/destination/Hook/PoolId/epoch/config/request-cap identity, performs the exact RC-owned six-field Cron100 subscription, and filters delivered logs by chain, emitter, topic, `opCode == 1`, zero unused topics, exact 32-byte data, and data block number equality.
- The canonical signature independently evaluates to selector **`0xeecbeb07`**. `react()` encodes only `keepEpoch(address,address,uint64,bytes32,bytes32)` with a zero first-address placeholder, fixed Hook/epoch/config/request key, fixed recipient/destination, and `600000` gas.
- `EnsembleEpochReactive.sol:154-172` binds the request key to the domain, RC, cron chain/emitter/topic/block number/block hash/transaction hash/log index, destination, adapter, Hook, PoolId, epoch, and config. Exact duplicates collide intentionally; changed delivery or lane identity changes the key.
- `setCallback` is owner-only, nonzero, and one-time. Pause/resume use the identical subscription tuple; resume requires callback and remaining budget, covers debt, and cannot replenish the cap. System-request failure rolls back budget and event state.
- Payment entrypoints send only to immutable `SYSTEM`; no arbitrary payment recipient exists. Owner authority is limited to recipient wiring and pause/resume.

### Destination adapter: conforms

- `EnsembleReactiveAdapter.sol:93-97` applies `onlyServiceProvider` before `onlyCallbackSender`; both exact proxy and exact injected RC are mandatory before Hook reads or writes.
- Chain, proxy, RC, Hook, PoolId, epoch, and config are immutable. Each callback revalidates supplied Hook/epoch/config plus Hook PoolId, stored epoch config, current state config, and current state epoch.
- Consumption occurs only for an applied transition or matching `FINALIZED` idempotent success. `DUPLICATE`, non-actionable phases, and early `ACTIVE`/`CLOSING` calls do not repeat a transition; early calls remain retryable.
- Due `ACTIVE` invokes only `requestClose()` and requires `CLOSING`. Due `CLOSING` requires complete occupancy, invokes only `finalizeManual()`, and requires `FINALIZED`. Grace addition is checked. Hook reverts, out-of-gas failure, and postcondition failure roll back consumption and applied events.
- The adapter has no owner, fallback dispatcher, arbitrary target/data/value, delegatecall, token/Router/Vault/PoolManager call, score/mark/weight/forecast input, allocation/removal authority, or time/owner bypass. Its only native-payment destination is the immutable callback proxy.

### Real Hook integration and conservation: conforms

The 13 real pinned-v4 integration tests distinguish immutable identity/inventory from expected production scoring writes:

- Reachable one-valid and two-valid paths exercise early no-op, real occupancy-flushing close, grace no-op, finalization, exact score-set hash, curator/epoch score records, valid forecast flags, persistent weights, and next-epoch roster hash while closed policy/config/roster/allocation/position identity and protocol balances remain locked.
- Zero-valid reaches `FINALIZED/NO_APPLIED_FORECAST` through real `lockCohort()`; the adapter performs an authenticated `ALREADY_SATISFIED` no-op with no Hook write, score record, score-set hash, scored flag, weight change, or roster change. Failed and expired allocation no-applied paths are also covered.
- All five malformed-scoring modes and a reverting scoring module revert through the authenticated adapter path with full Hook/adapter/event rollback. A later valid callback succeeds after operational repair.
- Exact duplicates, distinct later keys, reordered/manual close/finalize races, malicious-Hook reentry, out-of-gas rollback, and token/native conservation are covered. The behavior-mutating mock control proves the unchanged conservation oracle detects an unexpected transfer.

### Arm-after-open and external operations: correctly scoped

The RC exposes the required `callback` and `subscribed` state, so operational `armed` is their conjunction. Constructor subscription, one-time adapter wiring, immediate-pause deferral behavior, bounded requests, and exact resume are implemented. Direct destination validation that the epoch is already open/current/non-superseded cannot be performed by the Lasna RC and remains an operational deployment/resume gate, as the accepted design specifies. No deployment, live subscription, or armed-lane claim is made here.

### Minimal Omni boundary: conforms

The reviewed files use exact `pragma solidity 0.8.26`; no `reactive-lib-omni` import, new dependency, `^0.8.29` profile, or production compiler/configuration change exists. The local file contains the required factual ABI structs, constants, function declarations, and error shapes at pinned Omni commit `3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8`. No Omni base contract or expressive implementation body is imported or copied; payment/authentication logic is locally scoped to the immutable providers and required semantics.

## Gas and runtime evidence

These are local `gasleft()` measurements around the actual external operation, not whole-test or receipt gas. They exclude unmeasured live proxy overhead and do not establish current fees or testnet sufficiency.

| Operation | Reproduced gas | Scope/headroom |
|---|---:|---|
| RC exact-tick `react()` | 218,867 | 681,133 below 900,000 |
| Adapter mock `NOT_DUE` | 51,695 | Local no-op |
| Adapter mock `ALREADY_SATISFIED` | 35,073 | Local no-op |
| Adapter mock `DUPLICATE` | 14,835 | Local no-op |
| Real one-valid close | 75,491 | 524,509 below 600,000 |
| Real two-valid close | 77,491 | 522,509 below 600,000 |
| Real one-valid finalize | 311,398 | 288,602 below 600,000 |
| Real two-valid finalize | 424,910 | 175,090 below 600,000 |
| Real zero-valid already-finalized no-op | 36,916 | Local no-op; no unreachable zero-valid finalize manufactured |
| Real finalized duplicate | 14,791 | Local no-op |

Final fresh-artifact runtime sizes are **3,725 bytes** for `EnsembleEpochReactive` and **4,208 bytes** for `EnsembleReactiveAdapter`, both below EIP-170's 24,576-byte limit. Fresh proxy `extraGas`/`maxChargeGas`, fee, debt, reserve, and budget reads remain deployment gates.

## MCP diagnostics inspected

| Kind | Artifact | Verdict | Defects | Reproduced complete-source SHA-256 |
|---|---|---|---:|---|
| Reactive | `rc-007-reactive-check.json` | `OK_SOURCE` | 0 | `8919d2e2defc239fd27b241f8d39d508707e055efc245c7b846907b414c9fd61` |
| Callback | `rc-007-callback-check.json` | `OK_SOURCE` | 0 | `7cfe9e1bd0d1ca17b06146714cda513157c0668200a902f5ec3fcc24269b7dee` |

Both retain the informational `CRON_COST` note. The Reactive artifact expressly disclaims payload inspection for `abi.encodeWithSelector`; the exact selector/payload test and independent `cast sig` result cover that boundary. These static reports do not alter the independent verdict or authorize deployment.

## Next gates

1. **A18 quality/security review may start now**, but only on the exact 13 hashes above and with this report bound to manifest `62dd8a45d6fc3d1218c452b79a38bbfda8926919092be54f35e553a820574fb5`.
2. Root integrated Forge/Anvil acceptance remains separate and was deliberately not run by this reviewer.
3. A14 fork/differential simulations, A16/A16M monitor handoff and acceptance, A19 deployment readiness, and A20-A24 live lanes remain separate. No root, fork, testnet, live callback, finality, funding, or deployment claim is inherited from this PASS.
4. Any source/test/config change invalidates this verdict and requires fresh MCP diagnostics, execution evidence, specification review, and then quality/security review.

No repository production source, test, configuration, monitor, deployment, or manifest file was edited. No Git, wallet/Keychain, signing, broadcast, publication, or submission action was performed. This report is the only repository file created by the reviewer; independent build/mutation artifacts were confined to the named scratch root.
