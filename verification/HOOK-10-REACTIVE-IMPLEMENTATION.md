---
document: hook-10-reactive-implementation
date: 2026-12-02
status: LOCAL_IMPLEMENTATION_COMPLETE_PENDING_FRESH_REVIEWS_AND_EXTERNAL_GATES
model: fw-kimi-k31-pro
design: verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md
writer_contract: docs/agents/REACTIVE-IMPLEMENTATION-02.md
production_changes: NONE
root_forge_anvil: NOT_RUN
fork_testnet_broadcast: NOT_RUN
---

# HOOK-10 Reactive implementation receipt

## Outcome

Implemented the Lasna `EnsembleEpochReactive` RC and chain-local `EnsembleReactiveAdapter` under the accepted standalone Solidity `0.8.26` minimal-Omni boundary. The RC has exact `Cron100` subscription/filtering, canonical `keepEpoch(address,address,uint64,bytes32,bytes32)` payload `0xeecbeb07`, immutable lane identity, bounded requests, one-time recipient wiring, pause/resume, and provider-only payments. The adapter has ordered proxy/RC authentication, immutable Hook/PoolId/epoch/config binding, replay consumption, checked phase/time-derived no-op/close/finalize behavior, postconditions, and provider-only payments. It exposes no owner, arbitrary target/data/value, delegatecall, token, Router, Vault, PoolManager, scoring-input, allocation, or removal authority.

Real pinned-v4 `EnsembleHook` integration covers reachable one- and two-valid close/finalization, exact production scoring writes versus locked identity/inventory, zero-valid and failed/expired-allocation `NO_APPLIED_FORECAST` no-ops, all five existing malformed-scoring modes, a reverting module, retry after operational repair, duplicates, reordered/manual calls, reentry, out-of-gas rollback, and value conservation.

## Executed verification

All Forge commands ran only in `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-writera-JSSjSNgD/protocol`; no root Forge/Anvil was used.

| Command | Result |
|---|---|
| `forge fmt --check src/reactive test/reactive` | exit 0 |
| `forge build` | exit 0; Solc `0.8.26`, Cancun/via-IR profile |
| `forge test --match-path 'test/reactive/**' -vv` | **54 passed, 0 failed, 0 skipped** |
| `forge test --match-path test/integration/ScoringLifecycle.t.sol -vv` | 14 passed, 0 failed/skipped |
| `forge test --match-path test/unit/EpochLifecycle.t.sol -vv` | 32 passed, 0 failed/skipped |
| `forge test --match-path test/integration/OccupancyLifecycle.t.sol -vv` | 10 passed, 0 failed/skipped |
| `forge test --match-path test/integration/DirectPositionLifecycle.t.sol -vv` | 26 passed, 0 failed/skipped |

Total relevant regression tests outside the Reactive suite: **82 passed**. Raw logs are retained in the scratch root; parsed counts and hashes are in `verification/reactive-mcp/keeper/implementation/execution-summary.json`. An initial incorrect `test/integration/EpochLifecycle.t.sol` path returned “No tests found” and was not counted; the actual `test/unit/EpochLifecycle.t.sol` suite was then executed and counted.

The build emitted the repository's existing lint warnings plus notes for frozen Omni names and required WriterA interface names/imports. There were no compiler errors. No existing production/test file was edited to suppress them.

### TDD and mutation evidence

- Resumed at the actual `rc-003` RED: `setCallback` was missing. The existing exact-tick test then went GREEN; subsequent missing pause/resume/payment and adapter surfaces each had compile/behavior RED before implementation.
- Final formatted sources passed all **15 mutation controls** in `verification/reactive-mcp/keeper/implementation/mutations/summary.json`: every named test failed for a non-compiler reason and every mutated file was restored byte-for-byte. Controls include both authentication checks, PoolId/epoch/config, cron tx/log identity, early consumption, postcondition, callback type alias, unsubscribe drift, budget reset, debt cover, caller-supplied target, and malicious-mock token/native transfer with the conservation assertion unchanged.
- `static_verify.py` passed exact pragma, selector, fixed-target, two-write-only, authentication-order, no-delegatecall, no-legacy-RVM, and no-secret checks (`static-checks.json`).

### Measured operation gas

These are local `gasleft()` measurements around the actual external operation, not receipt or whole-test gas.

| Operation | Gas | Limit/headroom |
|---|---:|---:|
| RC exact tick `react()` | 218,867 | 681,133 below 900,000 |
| Adapter mock `NOT_DUE` | 51,695 | measured no-op |
| Adapter mock `ALREADY_SATISFIED` | 35,073 | measured no-op |
| Adapter mock `DUPLICATE` | 14,835 | measured no-op |
| Real one-valid close | 75,491 | 524,509 below 600,000 |
| Real two-valid close | 77,491 | 522,509 below 600,000 |
| Real one-valid finalize | 311,398 | 288,602 below 600,000 |
| Real two-valid finalize | 424,910 | 175,090 below 600,000 |
| Real zero-valid already-finalized no-op | 36,916 | measured no-op; no unreachable zero-valid finalize was manufactured |
| Real finalized duplicate | 14,791 | measured no-op |

Local headroom does not prove live proxy overhead, current fees, or testnet sufficiency. Fresh proxy `extraGas`/`maxChargeGas`, fee, debt, reserve, and budget reads remain deployment gates.

Runtime sizes from the final scratch artifacts: RC **3,725 bytes**, adapter **4,208 bytes**, both below EIP-170's 24,576-byte limit.

## Final source/test hashes

Root and scratch bytes matched for every row when `execution-summary.json` was generated.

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

Unchanged production anchors match the accepted design review: `EnsembleHook.sol` `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc`, `EnsembleEpochController.sol` `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de`, and `foundry.toml` `75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39`.

## Reactive MCP checks

Existing `rc-001`/`rc-002` artifacts were preserved; new checks are `rc-004` through `rc-007`. `rc-004` reported the inline authentication revert as `REVERT_AS_FILTER`; moving the same mandatory check into the explicit `onlySystem` modifier resolved the static false positive without weakening authorization. Final formatted closures:

| Kind | Artifact | Verdict | Defects | Complete source SHA-256 |
|---|---|---|---:|---|
| reactive | `rc-007-reactive-check.json` | `OK_SOURCE` | 0 | `8919d2e2defc239fd27b241f8d39d508707e055efc245c7b846907b414c9fd61` |
| callback | `rc-007-callback-check.json` | `OK_SOURCE` | 0 | `7cfe9e1bd0d1ca17b06146714cda513157c0668200a902f5ec3fcc24269b7dee` |

Both retain the informational `CRON_COST` note. Exact pause/unsubscribe, bounded requests, and measured gas are implemented; live funding still requires fresh cost estimation. MCP's payload-inspection limitation is covered by the exact selector/payload test and static differential check. Static diagnostics are not reviews or deployment proof.

## Pending gates / non-claims

- **A17 fresh independent specification review and A18 fresh quality/security review are required on the identical hashes above.** This implementation receipt is not either review.
- **A14 fork/differential simulations remain pending** non-secret RPC inputs and the separately owned procedure. No Lasna/Ethereum/Unichain/Base fork result is claimed.
- **A16/A16M monitor handoff and acceptance remain external gates.** No live seven-component monitor aggregate is claimed.
- **A19 deployment readiness and A20-A24 testnet lanes remain pending.** No subscription validation, live callback decode, destination finality, receipt, or testnet execution is claimed.
- Chain-specific deployment scripts were deliberately not authored: the binding writer contract reserves them until a deployment agent supplies an accepted manifest. No addresses, credentials, tokens, PoolIds, or funding values were invented.
- No Git, wallet/Keychain, signing, faucet, bridge, funding, broadcast, publication, sponsor contact, or submission action occurred.
