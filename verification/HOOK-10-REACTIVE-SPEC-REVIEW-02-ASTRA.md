---
document: hook-10-reactive-specification-review-02-astra
reviewer_model: GPT-6 Astra
verdict: FAIL
review_completion: INCOMPLETE_INDEPENDENT_EXECUTION
critical_findings: 0
important_findings: 0
minor_findings: 0
verification_blockers: 1
reviewed_manifest: verification/HOOK-10-REACTIVE-IMPLEMENTATION-MANIFEST-02.json
reviewed_manifest_sha256: 720d2a35226fcd12ea8652ff0488732db1583cf1fa8b110863e569d966f1eced
manifest_file_hashes_verified: 13/13
production_reactive_source_changed: false
quality_security_review: NOT_STARTED
external_rpc_live_mcp_wallet_signing_deployment_broadcast_publication_submission: NOT_RUN
---

# HOOK-10 Reactive specification review 02 — Astra

## Verdict

FAIL — required independent execution is incomplete. This is an acceptance-evidence blocker, not a reproduced implementation defect. Source inspection found 0 CRITICAL, 0 IMPORTANT, and 0 MINOR findings, but those counts do not establish PASS without the requested targeted test and complete independent 54-test result.

The repair is consistent with the specified correction of prior Astra finding M-1: the fresh finalized key is measured directly, checked unconsumed before execution and consumed afterward, compared against the duplicate measurement, and followed by the existing complete `EpochState` equality assertion. However, this reviewer did not obtain completed independent execution establishing those assertions and gas values. The coordinator's 14,791/35,063 measurements must not be presented as independently reproduced.

The quality/security report was not created because specification acceptance did not pass. The prior NOT_APPROVED quality report remains historical evidence; this report does not supersede it with approval.

## Authenticated inputs and repair scope

The supplied manifest SHA-256 matched exactly:

`720d2a35226fcd12ea8652ff0488732db1583cf1fa8b110863e569d966f1eced`

The prior accepted-spec manifest also matched its recorded SHA-256:

`62dd8a45d6fc3d1218c452b79a38bbfda8926919092be54f35e553a820574fb5`

Both manifests contain exactly 13 identical path keys. Programmatic comparison found exactly one changed digest: `protocol/test/reactive/ReactiveKeeperIntegration.t.sol`. All five production Reactive files and the other seven test/mock files retain their previous hashes.

All 13 current repository files matched manifest02, and all 13 initially copied files matched the same digests:

| File | Verified SHA-256 |
|---|---|
| `protocol/src/reactive/EnsembleEpochReactive.sol` | `05fa525ef8518fe0a5ebd77a5f4ddf5eb786465eaff4367c43c30201cd3b81bd` |
| `protocol/src/reactive/EnsembleReactiveAdapter.sol` | `b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab` |
| `protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol` | `01bd38343e951f23bc770cbb3368c972ed97613402d2a8b47c65a53b2bd0f085` |
| `protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol` | `17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed` |
| `protocol/src/reactive/types/ReactiveKeeperTypes.sol` | `362ebc68b6d8169b92529a6a34c9297f37545b6e690b790318a811b73dac64a6` |
| `protocol/test/reactive/EnsembleEpochReactive.t.sol` | `9e6d059ac55df8c3467ec03c2ff2a9452c6ec6571b9e7434a95728c7559f63fa` |
| `protocol/test/reactive/EnsembleReactiveAdapter.t.sol` | `7925d4a337707131907f28f0f07dcf8861d3a1bc23453006f74099f27a7ebd5c` |
| `protocol/test/reactive/ReactiveKeeperFuzz.t.sol` | `207e926013f858447363eab57456d25bf99d654a98110a73ec01440db5755bc5` |
| `protocol/test/reactive/ReactiveKeeperIntegration.t.sol` | `382cc18eb728bb646d7369491fa6a7a06d43eb50bf4f54fd62f96fd9195f14f2` |
| `protocol/test/reactive/mocks/MockCallbackProxy.sol` | `ae47ceddfea09903431b0665fa8a1eb604d583a8e31122aaf8544b3194899584` |
| `protocol/test/reactive/mocks/MockFeeToken.sol` | `ca7f13d891ec98daf324013f678bf4bc4791d736fd96c8697b9900cda21f8b01` |
| `protocol/test/reactive/mocks/MockKeeperHook.sol` | `141d85abb26fd632247d6f71f6e5c14eca04a45c1e67d9cb3de256910b0f251e` |
| `protocol/test/reactive/mocks/MockOmniSystem.sol` | `9b7b58f99be07dee1347499e1498dec1746ecb42996d1f6502b1e67163548286` |

The previous integration test was available in the retained prior Astra scratch directory and matched its old manifest hash, `f716954b1f4a3bd87fcee40f84f9353a77214aa2da5843c1c04e7a64e4fec2d8`. A direct text comparison against that authenticated copy showed only the intended hunk:

- Introduce `alreadySatisfiedKey = bytes32(uint256(0x1a7e2))`.
- Assert it is initially unconsumed.
- Expect `ALREADY_SATISFIED` for that exact key and `FINALIZED` phase.
- Call `_keepMeasured(alreadySatisfiedKey, "REAL_ADAPTER_ALREADY_FINALIZED_GAS")` and retain its result as `alreadyFinalizedGas`.
- Assert consumption and `alreadyFinalizedGas > duplicateGas`.
- Preserve the finalized Hook state equality assertion.
- Remove the incorrect emission of `duplicateGas` under the already-finalized label.

Read-only production/configuration anchors also matched the prior review:

| Anchor | SHA-256 |
|---|---|
| `protocol/src/EnsembleHook.sol` | `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc` |
| `protocol/src/EnsembleEpochController.sol` | `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de` |
| `protocol/foundry.toml` | `75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39` |
| `protocol/remappings.txt` | `f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46` |
| `protocol/dependencies.lock.json` | `a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c` |

These establish unchanged production source bytes relative to the prior anchors, not a newly reproduced deployed-runtime or compilation-bytecode comparison.

## Specification inspection

Inputs read included design02, writer contract02, design review02, prior specification review, repair receipt, prior Astra quality report, all five production Reactive files, all eight manifest test/mock files, and the relevant Hook/controller lifecycle and scoring definitions.

The design SHA-256 reproduced as `1b55da4a260f9a4851976e90e0fb2f63956a0f501dee882fed279f94cb7b4561`; design review02 as `abf2ef039382c6b7a63817d2e7caf6c788f2ae851524143e43f253072b9c5071`; prior specification review as `0252c7027f89566056e3eb8259cff2b0ef9f075859fcf87c48c4f4835648bf52`.

Source-derived observations, not fresh execution claims:

1. `ReactiveKeeperIntegration.t.sol:145-157` now keeps the duplicate and fresh-key measurements separate. `_keepMeasured` at `:406-413` reads the config and establishes the proxy prank before `gasleft()`, measures the actual external `adapter.keepEpoch` operation, then emits the measured result. Event emission is outside the measurement.
2. The new key is distinct from `CLOSE_KEY` and `FINALIZE_KEY`. Its pre/post consumption checks surround the measured call. The expectation binds the emitter, indexed identity, outcome, and observed phase.
3. `EnsembleReactiveAdapter.sol:115-122` distinguishes the consumed-key early return from the fresh `FINALIZED` path, which writes the new consumed slot. The latter performs no Hook write; preceding Hook calls are views. The finalized `EpochState` hash assertion is preserved in the repaired test. This does not turn that state hash alone into an assertion over every Hook mapping or external balance.
4. Authentication/domain checks still precede duplicate and finalized no-ops. Due close/finalize still use only the immutable Hook's existing public entrypoints, checked deadlines, occupancy completion, and post-transition validation.
5. RC cron filtering, identity hashing, fixed callback payload, request decrement before external request, immutable lane, owner-limited wiring/pause/resume, and fixed provider payment remain byte-identical to the prior reviewed source.
6. Real one-/two-valid scoring, zero-valid no-applied finalization, malformed-scoring rollback, and inventory assertions remain present. Their prior results are not substituted for the requested fresh suite.

No source-derived specification regression was identified in the repair. Execution completion remains necessary to close M-1 with independent evidence.

## Independent execution attempt and blocker V-1

### Isolated copy

Scratch root:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-review02-astra-hld141ik`

Explicit Forge working directory:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/reactive-review02-astra-hld141ik/protocol`

The copy contains 638 physical Solidity files from source, tests, scripts, and libraries, plus the existing Foundry configuration, remappings, and dependency lock. No source symlinks were present. All copied production Solidity bytes were compared with the repository and matched. No credential/environment files or Git metadata were copied. Script source was copied for imports; no script was executed.

The terminal's actual `TMPDIR` unexpectedly pointed to macOS temporary storage. The initially created copy was relocated before Forge execution to the designated MacExt scratch root above. Forge subprocesses received only `PATH`, `HOME`, and an explicit MacExt `TMPDIR`, rather than inheriting RPC, credential, or Foundry override environment variables. FFI remains disabled by the copied configuration.

Observed Forge version: `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`. Compilation used Solc `0.8.26`; configuration specifies Cancun, via-IR, optimizer 200, deterministic fuzz seed, and 256 fuzz runs.

### Actual attempts

1. Executed:

   `forge test --offline --match-contract '^ReactiveKeeperIntegrationTest$' --match-test '^test_realHookOneValidLifecycleExactScoringReplayAndGas$' -vvvv`

   Process exit was 0 and compilation of 56 files succeeded, but the full log ended with:

   `No tests found in project! Forge looks for functions that start with test`

   This is explicitly NOT a passing targeted test. The anchored test-name filter did not select the required test. No gas result was produced. Log: `<scratch>/targeted-one-valid.log`.

2. Executed separately:

   `forge test --offline --match-path 'test/reactive/**' --json`

   The tool timed out after 420 seconds. A subsequent local process inspection showed Forge and its Solc child still compiling; `reactive-full.json` and `reactive-full.stderr.log` were both empty. A further bounded foreground wait of 300 seconds still found no complete JSON and returned `COMPILATION_STILL_RUNNING` with exit 2. This exit belongs to the wait/check wrapper, not a completed Forge failure verdict.

   Output locations: `<scratch>/reactive-full.json` and `<scratch>/reactive-full.stderr.log`.

The review runtime was then exhausted. No completed independent 54-test count or targeted gas trace was observed. The timed-out Forge child was not terminated by this reviewer and may continue in the isolated scratch copy; its eventual outcome is not asserted here.

### Required completion before PASS

This is a reviewer execution blocker, not evidence that the repaired Solidity test fails. A continuation must collect the exact scratch process's completed result or rerun after confirming it has ended; count all 54 results and require no failures/skips; rerun the targeted test with a selector that actually matches, such as the prior review's unanchored `--match-test test_realHookOneValidLifecycleExactScoringReplayAndGas`; inspect the actual trace/assertions and distinct measured labels; and reauthenticate repository/scratch inputs. The coordinator values must not be used to fill missing independent measurements.

Only after writing a fresh passing specification verdict may the focused quality/security verdict be completed.

## Preserved root-suite evidence boundary

The following are retained coordinator artifacts independently parsed and hashed in this review, NOT independently rerun root suites:

| Artifact | Parsed result | SHA-256 |
|---|---|---|
| `verification/HOOK-10-REACTIVE-REPAIR-01-FOCUSED.json` | Four suites; 54 Success | `84e4062524eb9aca693ba7bdec6c71f57fafd641db3f60598c0e31efa6da9b27` |
| `verification/HOOK-10-REACTIVE-ROOT-FORGE-02-EXCLUDING-INCOMPLETE-TESTNET.json` | 42 suites; 342 Success | `6824f2427c13660b2bad3cf57fb8a5027c407fc06d6ab513287307e1b66663ec` |
| `verification/HOOK-10-REACTIVE-ROOT-FORGE-02.json` | 43 suites; 343 tests: 342 Success, 1 Failure | `afad46d774be285508154127104d3de7d63b4b4a19725519c726699d194c900e` |

The exact unfiltered failure is:

- Suite: `test/testnet/EthereumSepoliaDeployment.t.sol:EthereumSepoliaDeploymentTest`
- Test: `test_deployForecastLibrary()`
- Reason: `vm.writeFile: the path out/testnet-manifest.json is not allowed to be accessed for write operations`

This is the disclosed unrelated incomplete WriterB filesystem-permission failure, not a Reactive regression. The filtered root excluding `test/testnet` passed 342/342. Neither fact is hidden, and the unfiltered root is not described as green.

## Quality review boundary

The prior Astra report was read and its SHA-256 reproduced as `38b0fdb60e9a9b8d50dbd868fdcd83b497001071bcec9791aed9402304ef73c2`. It contains one MINOR gas-evidence finding and eleven prior probe conclusions. The retained probe source was also read, including stale-epoch replay, same/fresh-key reentry, inner and real-Hook OOG rollback, accounting-aware debt reentry, subscription rollback, nested SYSTEM budgeting, request OOG rollback, duplicate cron billing, independent no-op gas comparison, and the cold two-valid gas/conservation probe. Those probes were not rerun in this review.

The retained Slither JSON's hash reproduced as `9717e8a1a50d580af2a62e6e1de3483e333dd7d3a6ec1fcd03aa2dfbcadafe9d`; its execution receipt and prior independent/manual triage were read. No new Slither execution or completed final quality/security verdict is claimed. The specification gate prevents publication of the conditional quality report at this point.

## Scope and authorization

Only this assigned repository report was written. No source, test, configuration, manifest, Git index/history, or other report was edited. Git branch/status were inspected read-only. Build products and logs were confined to the isolated scratch copy. An initial 837-file repository baseline was recorded in scratch, but no final end-of-review inventory comparison was completed; therefore no claim is made that concurrent writers changed nothing.

No external RPC, live MCP, wallet/Keychain access, signing, deployment command, broadcast, publication, or submission was performed. Local test compilation is not deployment or live callback evidence. No secrets were requested or printed. This incomplete review grants no implementation approval or deployment/submission authorization.
