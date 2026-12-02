---
document: hook-10-reactive-independent-quality-security-review-astra
reviewer_model: GPT-6 Astra
verdict: NOT_APPROVED
critical_findings: 0
important_findings: 0
minor_findings: 1
reviewed_manifest: verification/HOOK-10-REACTIVE-IMPLEMENTATION-MANIFEST.json
reviewed_manifest_sha256: 62dd8a45d6fc3d1218c452b79a38bbfda8926919092be54f35e553a820574fb5
manifest_file_hashes_verified: 13/13
retained_root_tests: 342/342
independent_reactive_tests: 54/54
independent_additional_probes: 11/11
external_rpc_live_mcp_wallet_signing_broadcast_deployment_publication_submission: NOT_RUN
---

# HOOK-10 Reactive quality/security review — Astra

## Verdict

**NOT_APPROVED: 0 CRITICAL, 0 IMPORTANT, 1 MINOR finding.**

The blocking finding is an incorrect gas-evidence label in a reviewed integration test, not a demonstrated fund-loss or authorization vulnerability. The passing test reports the duplicate-key measurement as the already-finalized measurement. It must be corrected before a zero-findings approval is possible.

I independently reviewed all five production files and eight test/mock files in the manifest, traced the existing Hook/controller lifecycle and scoring boundaries, reproduced the 54 Reactive tests in an isolated copy, and executed 11 additional focused probes. All 65 distinct tests/probes passed; the additional gas probe confirms the reported quality defect. Passing tests do not invalidate that finding.

The specification PASS and retained root results are supporting evidence, not this review's verdict. The coordinator's Slither triage note was read as a hypothesis only. Every Reactive reentrancy candidate and the high arbitrary-send-eth candidate was independently evaluated below.

## Finding M-1 — Already-finalized gas evidence reuses the duplicate measurement

**Severity: MINOR. Status: reproduced; unresolved.**

**Location:** `protocol/test/reactive/ReactiveKeeperIntegration.t.sol:145-154`, particularly lines **147, 152, 154** in `test_realHookOneValidLifecycleExactScoringReplayAndGas()`.

Line 147 measures `_keepMeasured(CLOSE_KEY, "REAL_ADAPTER_DUPLICATE_GAS")` after `CLOSE_KEY` has already been consumed. Line 152 executes the fresh-key `ALREADY_SATISFIED` path using `_keep(...)`, without measuring it. Line 154 then emits the earlier `duplicateGas` value with the label `REAL_ADAPTER_ALREADY_FINALIZED_GAS`.

These are materially different paths:

- `EnsembleReactiveAdapter.sol:115-117`: consumed key, emit `DUPLICATE`, return; no new consumption write.
- `EnsembleReactiveAdapter.sol:119-122`: unconsumed key in FINALIZED, write `consumed[requestKey] = true`, emit `ALREADY_SATISFIED`, return.

**Impact:** the passing integration suite produces incorrect operation-specific gas evidence. A consumer of `REAL_ADAPTER_ALREADY_FINALIZED_GAS` receives a cheaper duplicate-path number instead of the fresh-key finalized-path measurement. This can understate operational no-op costs. It does not demonstrate that the 600,000 callback limit is insufficient, and separate zero-valid/mock no-op measurements remain valid.

**Reproduction, without modifying repository files:**

1. Use the isolated protocol copy identified below, whose original 13 files match the manifest.
2. Run:

   `forge test --offline --match-contract '^ReactiveKeeperIntegrationTest$' --match-test test_realHookOneValidLifecycleExactScoringReplayAndGas -vv`

   The same test was executed in the baseline and final suites. The baseline output contains:

   - `REAL_ADAPTER_DUPLICATE_GAS: 14791`
   - `REAL_ADAPTER_ALREADY_FINALIZED_GAS: 14791`

3. Run the independently authored scratch probe:

   `forge test --offline --match-path test/reactive/AstraQualityProbes.t.sol --match-test test_astra_DuplicateAndAlreadySatisfiedAreDifferentGasPaths -vvvv`

   This probe finalizes a real one-valid Hook, separately measures a consumed key and a fresh key using `_keepMeasured`, verifies the fresh key was initially unconsumed and becomes consumed, and asserts the fresh-key path costs more. In the completed probe run:

   - `ASTRA_ACTUAL_DUPLICATE_GAS: 14717`
   - `ASTRA_ACTUAL_ALREADY_SATISFIED_GAS: 34954`
   - Difference: **20,237 gas**.

   Absolute probe/baseline numbers differ slightly with test context; the defect is the reused variable, not an exact cross-harness gas comparison.

**Required repair:** measure the fresh-key `_keep` operation itself and emit that result under the already-finalized label. Keep the duplicate measurement separate. Assert the intended unconsumed-to-consumed state transition and rerun the real-Hook gas test. Refresh the manifest/evidence and the review sequence for the changed test bytes. No repair was applied by this reviewer.

## Frozen input authentication

Manifest SHA-256 reproduced exactly:

`62dd8a45d6fc3d1218c452b79a38bbfda8926919092be54f35e553a820574fb5`

The manifest contains exactly 13 files. Every hash matched both the repository and the isolated copy, initially and after the probes/final rerun.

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

Supporting evidence, hashed and inspected:

| Artifact | SHA-256 | Verified content |
|---|---|---|
| `verification/HOOK-10-REACTIVE-SPEC-REVIEW.md` | `0252c7027f89566056e3eb8259cff2b0ef9f075859fcf87c48c4f4835648bf52` | PASS; zero findings; identical manifest |
| `verification/HOOK-10-REACTIVE-ROOT-FORGE.json` | `c54d54b64d25abff59cc49ef60b194635e1fd027a8aa0915648fedc383285895` | Parsed 342 test results, all `Success` |
| `verification/HOOK-10-REACTIVE-SLITHER.json` | `9717e8a1a50d580af2a62e6e1de3483e333dd7d3a6ec1fcd03aa2dfbcadafe9d` | `success=true`, `error=null`, 170 detectors, 29 Reactive-path detectors |

`verification/HOOK-10-REACTIVE-SLITHER-EXECUTION.md` records Slither 0.11.3 and process exit 255. That exit does not invalidate its successful JSON analysis. I did not rerun Slither or the full root Forge suite.

Read-only production/configuration anchors:

- `protocol/src/EnsembleHook.sol`: `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc`.
- `protocol/src/EnsembleEpochController.sol`: `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de`.
- `protocol/foundry.toml`: `75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39`.
- `protocol/remappings.txt`: `f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46`.
- `protocol/dependencies.lock.json`: `a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c`.

## Independent execution and reproducibility

Scratch root:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-quality-astra-lxizttls`

All Forge compilation/tests ran with explicit working directory `<scratch>/protocol`, offline, sequentially. No root Forge, Anvil, fork, RPC, live MCP, or external transaction was run. The scratch copy contains physical copies, not source symlinks; Git metadata and environment/credential files were excluded. Source, tests, libraries, configuration, and required Solidity script imports were copied, but deployment scripts were never executed.

Toolchain observed: Forge/Cast `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; Solc `0.8.26`; repository Cancun/via-IR/optimizer-200 profile; FFI disabled.

| Actual check | Result |
|---|---|
| Initial `forge test --offline --match-path 'test/reactive/**' -vv` | Exit 1 before tests: the scratch copy initially omitted the script imported by an unrelated testnet test. Not a reviewed-code failure. |
| Copy the three local Solidity script dependency files; repeat the same command | Exit 0; 103 files compiled; **54 passed, 0 failed, 0 skipped** |
| Initial additional probe campaign | **9 passed**, then **10 passed** after adding the independent gas-evidence probe |
| Completed `forge test --offline --match-path test/reactive/AstraQualityProbes.t.sol --match-test test_astra_ -vvvv` | Exit 0; **11 passed, 0 failed, 0 skipped** |
| `forge fmt --check src/reactive test/reactive/EnsembleEpochReactive.t.sol test/reactive/EnsembleReactiveAdapter.t.sol test/reactive/ReactiveKeeperFuzz.t.sol test/reactive/ReactiveKeeperIntegration.t.sol test/reactive/mocks` | Exit 0 |
| Final `forge test --offline --match-contract '^(EnsembleEpochReactiveTest\|EnsembleReactiveAdapterTest\|ReactiveKeeperFuzzTest\|ReactiveKeeperIntegrationTest)$' --json` | Exit 0; programmatically counted **54 Success**, four suites, no failures/skips |
| Local `cast sig 'keepEpoch(address,address,uint64,bytes32,bytes32)'` | `0xeecbeb07` |
| Local `cast keccak 'Cron100(uint256)'` | `0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70` |
| Compiled artifact ABI/runtime inspection | RC 3,725 bytes; adapter 4,208 bytes; expected public surfaces, no fallback dispatcher |
| Final repository/scratch manifest check | 13/13 each; no byte changes in the 827-file baseline of source/tests/verification/configuration before this report was written |

The final match-contract expression above uses regex alternatives (`|`), not literal escaped pipe characters. Its exact shell form is:

`forge test --offline --match-contract '^(EnsembleEpochReactiveTest|EnsembleReactiveAdapterTest|ReactiveKeeperFuzzTest|ReactiveKeeperIntegrationTest)$' --json`

The four retained fuzz tests each executed 256 cases. Repeated campaigns are not added to the distinct total of 65. The specification review's 15 mutation controls and 82 other regressions were not independently repeated here.

### Additional probe results

Every named test below passed in the completed campaign:

1. `test_astra_StaleConsumedKeyStillChecksCurrentEpoch`: a previously consumed key cannot bypass current-epoch validation after the mock advances; exact `EpochMismatch` and no additional close.
2. `test_astra_FinalizeSameAndDistinctKeyReentryRejected`: hostile finalize Hook attempts both the current and a fresh key; both fail with exact `NotAuthorized(hook, proxy)`; only the outer key is consumed.
3. `test_astra_InnerHookOogRollsBackCloseAndFinalizeWithRetry`: 250,000-gas calls reach each Hook write selector; the Hook writes then burns its remaining gas. Traces show inner `OutOfGas`; adapter consumption and Hook writes roll back; the identical keys succeed after disabling the test burn.
4. `test_astra_PermissionlessDebtPaymentCannotRedirectOrDoublePaySettledDebt`: a stranger triggers payment to the immutable provider; the accounting-aware test provider settles debt before nested `coverDebt`. Reentry and a second external call pay nothing further; stranger balance is unchanged; stranger `pay` fails authorization.
5. `test_astra_SubscriptionFailureRollsBackPaymentAndPauseState`: rejected unsubscribe leaves `subscribed=true`; rejected subscribe after payment rolls back the payment, attached value, debt settlement, and resumed state. A later successful resume settles debt and preserves budget.
6. `test_astra_TrustedSystemNestedReactCannotOverspendCap`: a deliberately reentrant SYSTEM double produces two requests with cap two, never underflows or resets the cap; exhausted resume fails.
7. `test_astra_SystemRequestOogRollsBackBudgetAndProviderWrites`: the system double writes then exhausts gas inside `requestCallbackV_1_0`; remaining budget and provider request counter both roll back; retry succeeds.
8. `test_astra_DuplicateCronUsesBudgetButSameDestinationKey`: two identical authenticated cron deliveries request twice, decrement twice, and produce the same destination key. This is bounded duplicate billing, not origin-side deduplication.
9. `test_astra_DuplicateAndAlreadySatisfiedAreDifferentGasPaths`: reproduces M-1 as described above.
10. `test_astra_RealFinalizeOogRollsBackScoringAndConsumptionThenRetries`: a 350,000-gas call reaches real two-valid Hook finalization and runs out of gas. Full state/inventory/score/weight/roster/forecast checks remain at the closing snapshot, request remains unconsumed, and valid retry finalizes.
11. `test_astra_RealTwoValidColdCallFitsRequestedGasAndConservesExtraBalances`: `vm.cool` on adapter, Hook, and canonical scorer; actual call capped at 600,000 succeeds with exact scoring oracle, locked inventory, unsolicited adapter tokens, and native balances of Hook/Router/Vault/adapter unchanged. Final probe measurement around the call is **498,884 gas**. This is a local call measurement, not a live proxy fee/overhead claim.

Probe providers are deliberately authored doubles, not fabricated canonical Omni behavior or live observations. In particular, the manifest mocks do not reduce their `_debt` on receipt; their payment tests prove amount/destination, not real settlement. The additional accounting-aware double tests reentry under explicitly stated settlement semantics. Canonical runtime/accounting remains an external verification gate.

### Retained scratch artifacts

| Relative to scratch root | SHA-256 |
|---|---|
| `protocol/test/reactive/AstraQualityProbes.t.sol` | `dfe11f9318ce296a9b90487f1223cfa50f05fccee2ae29beb5e805137bf9ccbe` |
| `astra-probes-complete.log` | `beebe54748b7b6ee380f111229b5d29c5c07d50a6d08040eb997a54f55115c20` |
| `reactive-baseline-rerun.log` | `9829bc50d9dfc5ae0964bda8421e332660d360d0d743264433a8b4e0c50fbad5` |
| `reactive-final.json` | `88a1f1496955621b86d8b096a96e37588405d8a4f4c2f83168d1f34e2c5307b1` |
| `fmt-check.log` (empty; exit 0) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Scratch is temporary storage and may be pruned. Reproduction uses the manifest files plus the named independent probe source while retained; M-1 is also directly reproducible from the manifest integration test without that probe.

## Security boundary audit

### Authentication and minimal ABI

- RC `EnsembleEpochReactive.sol:65-86,144` requires Lasna chain ID at construction and exact `SYSTEM = 0x8888888888888888888888888888888888888888` for `react`. An EOA supplying a perfect cron tuple cannot impersonate SYSTEM. No legacy dual-state/RVM identity is used.
- Adapter `EnsembleReactiveAdapter.sol:47-70,93-97` requires both exact proxy caller and exact injected RC before Hook access. The supplied first address is not independently trusted. Immutable does not mean canonical: deployment must authenticate the configured proxy/RC/Hook, and the adapter constructor deliberately does not verify runtime code or canonical registry membership.
- Local tuple field types/order were mechanically compared against retained `omni-ireactive.sol` and `omni-isystemcontract.sol`; both match. Subscription signatures, payment/authentication semantics, wildcard, and system constant were compared with the retained Omni sources/documentation. Callback selector and Cron100 hash were independently recomputed. The first callback address slot is zero in the emitted payload, for Omni injection.
- The adapter exposes no owner/setter, arbitrary target/data/value, fallback dispatcher, delegatecall, Router/Vault/PoolManager operation, or scoring parameter. The Hook interface has four views and only `requestClose`/`finalizeManual` as writes. The RC has only fixed callback construction, bounded administration, and provider payment. No `^0.8.29` upstream implementation was imported; this review is technical, not a new legal opinion.

### Cron, request identity, replay, and budgets

- RC `:147-172` checks chain, emitter, topic0, topic count, zero unused topics, exact data length, and data/block-number agreement before spending budget. Identity fields supplied by SYSTEM are trusted delivery metadata, not proof of canonical finality obtained by the RC itself.
- Key includes domain, RC, complete variable cron block/transaction/log identity, destination, callback, Hook, PoolId, epoch, and config. Unused topics/data/opCode are already constrained to fixed or redundant values. Exact duplicates collide intentionally; changed block hash/transaction/log identity changes the key.
- RC `:173-184` decrements before request, and request revert/OOG restores it. Resume never refills it. Duplicate origin logs can consume multiple units but cannot exceed the cap; destination duplicate handling prevents a repeated action.
- The cap limits callback requests, not total subscription fees. Unset callback, exhausted requests, and finalized destination do not automatically unsubscribe. Operator pause remains required; this is explicitly specified, not silently represented as a total-cost bound.

### Phase, config, epoch, and races

- Adapter `:98-113` validates fixed Hook, live PoolId, fixed/supplied epoch and config, stored epoch config, live state config, and current epoch before even duplicate/finalized no-ops. A stale consumed key cannot make a superseded epoch appear valid.
- `EnsembleEpochController.sol:125-142` increments epoch/generation and hashes generation, chain, Hook, PoolId, epoch, grid, roster, and config. No separate freely mutable generation exists that bypasses the current config/epoch check in the canonical target.
- Adapter `:115-157` derives action from current state, not from a caller-selected action. Non-actionable/early calls remain retryable. A successful close consumes its key, so finalization needs another key. Distinct or reordered keys and direct manual operations remain subject to the current phase/time gates.
- The last state-machine branch is CLOSING because the other five members of the six-value Phase enum have already returned; invalid enum ABI values revert on decode rather than selecting an unchecked extra phase.
- Grace addition is checked. Adapter postconditions require CLOSING/FINALIZED after their respective calls. The canonical Hook independently checks phase, initialized observation, deadline, complete occupancy, and grace (`EnsembleHook.sol:192-204,271-289`; `EnsembleEpochController.sol:193-210`). No time/owner bypass was found.

### Scoring versus inventory and conservation

- Close flushes occupancy through the existing Hook without token or position calls. Finalization invokes existing canonical scoring; this legitimately mutates score records, forecast flags, persistent weights, next-epoch roster hash, and policy score-set hash. Those are not treated as invariant inventory.
- Real-Hook tests separately compare locked policy/config/grid/closed-roster/allocation/position identity, position liquidity, token balances, and Vault supply with the exact expected one-/two-valid score results. Zero-valid and failed/expired allocation paths remain unscored `NO_APPLIED_FORECAST` finalizations.
- All five malformed-scoring cases and reverting-scoring cases pass rollback tests through the adapter. The additional real OOG probe verifies rollback after reaching Hook finalization, not merely failure during preliminary reads.
- The configured Hook and scorer remain deployment trust boundaries. The adapter cannot stop a substituted malicious Hook from moving that Hook's own funds or lying consistently in view results. Canonical Hook/scorer runtime verification is therefore essential. The immutable target and post-phase check are not substitutes for this verification.
- Keeper code has no protocol token transfer, balance-based allocation, or pool unlock. Fee payment is a separate, explicit native transfer only to the immutable service provider, not a claim of zero fee movement. Unsolicited balances do not alter keeper action selection.

## Manual Slither triage

Mechanical classification of the 29 Reactive-path results: **1 arbitrary-send-eth, 2 reentrancy-benign, 7 reentrancy-events, 1 timestamp, 1 cyclomatic-complexity, 2 low-level-calls, 15 naming-convention**. The other 141 results are outside the Reactive-path scope; this review is not blanket approval of them or of the complete protocol.

### High arbitrary-send-eth candidate

ID `a0dc26520ba7857cfed8d134241e450930b64f01f5b416ff7cd3b17020c47252`, adapter `_pay`, `EnsembleReactiveAdapter.sol:85-91`, call at line 88.

**Disposition: no demonstrated arbitrary-recipient vulnerability in this scoped implementation.** The recipient is the constructor-fixed `_SERVICE_PROVIDER`; no post-deployment caller can choose it. The two reachable routes are:

1. `pay(amount)` at `:79-80`, callable only by that provider.
2. Permissionless `coverDebt()` at `:73-76`, whose amount comes from a STATICCALL to the same provider's `debt(address(this))`, then pays only that provider.

The low-level result is checked; insufficient funds/rejecting receipt reverts. The permissionless route is not described as authenticated: it is safe against recipient redirection because the destination is fixed. Direct wrong-caller, amount bounds, rejected transfer, and focused repeated/nested debt probes passed. No attacker reward/recipient or callback-controlled transfer amount exists in `keepEpoch`.

**Trust limit:** a malicious/misconfigured provider can demand the adapter's entire native balance through its authorized `pay` surface, with or without reentrancy. Fixed address is not proof of trustworthy bytecode. The local design explicitly entrusts operational fee funds to the canonical provider; an unverified deployment is not approved by this triage. RC `_pay` has the analogous boundary with constant SYSTEM.

### Every Reactive reentrancy candidate

| Detector ID | Candidate and exact source | Independent disposition |
|---|---|---|
| `284c8d19ef2724e1ea7fb788b726fd5efee33f748d300d5093d635582f882174` | reentrancy-benign; RC `resume`, `EnsembleEpochReactive.sol:108-117` | `subscribed=true` follows payment/subscription, but calls are only to SYSTEM. Owner authorization prevents an unrelated callee from pausing/resuming or rewiring. From paused state nested `react` returns; from already-active state authenticated reactions remain capped. Rejected subscribe after debt transfer was independently shown to roll back all payment and state. A hostile SYSTEM is already the authorized request/payment authority. No untrusted takeover path found. |
| `7b36acb5def981634b62e6fe88b7652b2626f37400a5de1c0e64e5a36afb966c` | reentrancy-benign; RC `pause`, `:98-106` | During unsubscribe the local flag is still true. A deliberately hostile SYSTEM could issue an authenticated bounded reaction before pause completes; this is not equivalent to an EOA bypass. Only canonical SYSTEM is called, and pause finishes with false or reverts atomically. Rejected unsubscribe probe preserves prior state. Pause is not represented as cancellation of already-issued callbacks. |
| `1157c582ca7ff6f955ddc3fe129eb8325fd78311048beb41869a4a4e2cf3feca` | reentrancy-events; adapter `coverDebt`, `EnsembleReactiveAdapter.sol:73-77` | No local fee ledger is written after receipt; only `DebtCovered` is emitted. Provider must settle its own ledger; a nested permissionless cover sees the settled debt in the accounting-aware double and transfers zero. Reentry cannot redirect funds or reset consumption. Provider compromise remains the explicit payment trust limit, not a claim that all possible recipients are safe. |
| `16d7affdb6d5b8ce168212daf87481ff8b398a4616d2140832f74caa81e27218` | reentrancy-events; adapter finalize, `:151-157` | Key is consumed before Hook call; additionally the Hook cannot satisfy the proxy caller check, including for a fresh key. Independent hostile finalize Hook confirms exact authorization rejection for both keys. Canonical scoring is a view call and canonical Hook does not invoke a fee provider here. Postcondition/revert/OOG restores consumption; no exploitable event-ordering path found. |
| `838b958052e92373f58532e7440dbb062cc920694926dd4525a005c635442a69` | reentrancy-events; RC pause, `:98-106` | Same SYSTEM/owner boundary as the pause state-write candidate. Event follows successful unsubscribe and flag write; a failed external call emits no successful pause. No untrusted callback receiver is involved. |
| `8b9b2db8f738737d034072830b90b9a526976624803c230f96edd03fb99d0b94` | reentrancy-events; RC react, `:144-199` | SYSTEM-only entry, decrement before external request, and zero-budget return prevent cap bypass even in the nested-SYSTEM probe. A hostile SYSTEM could alter nested event ordering or the final `remainingRequests` value reported by outer events, but that requires replacing the trusted delivery/request authority; this is not asserted safe for arbitrary SYSTEM code. Request failure/OOG rolls everything back. |
| `abce365489a0652e8b3844823e8c63b09bbe3433d1fadedda5c068ba696f100a` | reentrancy-events; RC `_coverDebt`, `:130-134` | Fixed SYSTEM payment; no local ledger mutation after the call, only event. Nested debt settlement was probed through resume using an explicit settle-before-reentry provider. No permissionless fund redirection; arbitrary SYSTEM debt/payment demands are outside the canonical-provider trust assumption. |
| `ca9e2ab1a8fc9b38082b09d231bb43f017641f03b4006e7daa9f3e6f0633fbdc` | reentrancy-events; RC resume, `:108-117` | Same owner/SYSTEM boundary and rollback result as the benign candidate. `KeeperResumed` follows successful payment/subscription and local state update. No budget reset or untrusted call path found. |
| `fb89ce4f0da4e131743a2a019f4367aa27c8b11d2f12f2e1c906679714b6241e` | reentrancy-events; adapter close, `:133-139` | Consumption precedes Hook call, Hook reentry fails exact proxy authentication, and the canonical close path has no arbitrary external call. Retained hostile-close test and independent inner-close OOG/retry probe passed. Post-phase mismatch reverts instead of emitting a valid applied result. |

These dispositions do not claim that `onlyServiceProvider` guards every method: `coverDebt` and `receive` are intentionally permissionless. Nor does consumption alone protect a fresh key. Exact caller authentication, fixed counterparties, canonical call graphs, phase checks, checked budget, and transaction rollback are separate controls.

### Remaining Reactive candidates

- **Timestamp (one):** adapter `:129,144` deliberately implements the canonical lifecycle's timestamp deadlines. Equality boundaries, early calls, grace overflow, and real Hook checks were tested. Not randomness or an alternate time authority.
- **Cyclomatic complexity (one):** adapter `:93-158` has authentication/domain checks plus an exhaustive six-phase state machine. No loop or unbounded workload; enum decoding and named boundary tests cover dispatch. No correctness finding assigned solely from complexity 12.
- **Low-level calls (two):** adapter `:88` and RC `:139` are provider-only-destination payments with balance checks and checked success. Covered by the payment/reentrancy analysis above; not generic arbitrary execution.
- **Naming convention (15):** uppercase immutable lane getters, `_SERVICE_PROVIDER`, `_CALLBACK_SENDER`, and exact Omni `CallbackConfiguration_V_1_0`/`requestCallbackV_1_0` names. These are the frozen public/interface vocabulary, not authorization defects; no rename recommended.

## Limits and follow-up

This is a local, exact-source quality/security review. **Local tests do not establish deployed security.** No network runtime, canonical address, callback sender injection, real fee settlement, reserves/debt status, live subscription, delivery/finality, proxy overhead, or current gas pricing was established. Tests using `vm.prank`, `vm.etch`, mocks, or local PoolManager deployment are simulations, not evidence that callbacks fired on a deployed lane.

The measured cold local call fitting 600,000 does not establish the amount a live proxy forwards after overhead. Canonical proxy/SYSTEM/Hook/scorer runtime and immutable readback, arm-after-open destination validation, operational pause/debt/recovery, independent source/destination finality, deployment readiness, and separately authorized live lane execution remain required gates. Wrong immutable configuration may require redeployment; the RC cannot query current destination state itself. Manual public Hook recovery remains available independently of automation.

Only this repository report was created. The original 13 files, existing production source, tests, configuration, and other verification files were not edited; temporary reviewer probes and build products remain in the isolated scratch directory. Git was inspected read-only, with no staging, commit, reset, or history change. No secrets were requested or printed, and no wallet/Keychain, signing, broadcast, deployment, publication, organizer contact, or submission operation was performed.

Post-write concurrency note: the final inventory also observed a new, unrelated `verification/HOOK-7-ETHEREUM-SEPOLIA-PYTHON-RUNNER.md` that was absent from the review-start baseline. This reviewer did not create, read, or edit that file. Consequently, the workspace-wide assertion that this report was the only newly added file failed; the separate check of every existing baseline file still found zero changes. This concurrent addition does not alter the Reactive manifest checks or the review's sole-write scope.

Resolve M-1 and obtain review of the refreshed exact bytes before requesting **APPROVED**. This report grants no deployment or submission authorization.
