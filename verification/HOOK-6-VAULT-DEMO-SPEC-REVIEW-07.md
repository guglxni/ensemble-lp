# HOOK-6 Vault Demo Specification Review 07

## Verdict

**PASS / APPROVED — 0 CRITICAL, 0 IMPORTANT, 0 MINOR**

**Fresh quality/security review may start.**

Repair05 closes specification review 06's **MINOR-06-01** and the Reactive source-scope defect. The later process-table re-inspection failure now remains best-effort, preserves the exact original timeout, continues other authenticated descendant groups, and adds no unauthenticated signaling fallback. The source binding excludes exactly `protocol/src/reactive/**` while retaining every accepted HOOK-5B/HOOK-6, non-Reactive, core-fixture, and tooling input.

Approval is limited to the local HOOK-6 demonstration and its offline/fresh-owned-Anvil evidence. It is not production-security, economic, oracle-authenticity, target-chain-gas, Reactive, testnet/mainnet-deployment, publication, or submission approval.

## Scope and binding inputs

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

| Input | Independently recomputed result |
|---|---|
| `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-07.json` | SHA-256 `f276dda1a55b5db14aa8b7aa3681dfc825ba33e5d586d79fccf05820130ddcb2`; **21/21** files matched initially and finally |
| Repair05 receipt | SHA-256 `1696c78937d0084d74cb8ce90f2379d6e6ff7e6ef67e497f33021de7a81a2e15` |
| Coordinator repair05 rerun | SHA-256 `4f45c85b95b812ddc8032af5d1d4dcc6ab23e9d9d5f4b2117358233becfd61b1`; records **89/89** Vault and **17/17** core tests, `OK` |
| Specification review 06 FAIL | SHA-256 `61201d0ce5ff73e1965f0737d5bcc8634709b91ddfe42a21392b17bb8e6ece4a` |
| Accepted HOOK-5B manifest | SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** production files matched initially and finally |
| Core-demo controls | **4/4** actual recomputed hashes matched initially and finally |
| Binding design | SHA-256 `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` |
| Design review 03 PASS | SHA-256 `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51` |

The retained read-only audit was executed with its report write disabled; all assertions passed. Its retained report SHA-256 is `27748311688dc796c053257a4c65f1f247f0abd1d4bc7e3a2b9008e0d90756b2`. No long mutation matrix or Forge suite was rerun.

## Focused independent cleanup and source-scope execution

The real current test module ran four focused tests from the repository root with `PYTHONPATH` removed and bytecode writes disabled:

```text
SourceScopeRepair05Tests.test_reactive_changes_are_separate_while_every_hook6_source_stays_bound
OfflineSchemaRepair02Tests.test_source_set_root_and_controller_removal_are_rejected
MutationProcessGroupRepair02Tests.test_failed_group_reinspection_does_not_abort_other_authenticated_groups
RealReplayTimeoutRepair03Tests.test_descendant_reinspection_failure_after_real_readiness_preserves_timeout_and_reaps_owned_groups

Ran 4 tests in 3.053s
OK
```

This independently established:

- a Reactive addition and an existing Reactive content change do not invalidate HOOK-6 validation;
- every one of the **68** bound files fails closed when mutated, and new non-Reactive Solidity and Vault-tooling Python inputs are rejected;
- source-set root/controller removal remains rejected;
- failure re-inspecting one descendant group does not abort another authenticated group;
- after real public-replay Anvil readiness, the first process-table snapshot succeeds, the second fails, the exact error remains `mutation CLI timed out; owned process group terminated`, exactly two process-table calls occur, and the recorded CLI/Anvil identities and listener are gone.

The retained real cleanup report additionally passed ordinary timeout, initial snapshot failure, normal completion, synthetic child/grandchild cleanup, and PID-reuse controls. The exact authenticated identity received one TERM; the reused identity received no signal. No unauthenticated fallback was used.

## Exact source boundary

Independent reconstruction, rather than importing candidate tooling, produced **68** bound files: the accepted 47-file union, **21** non-Reactive `protocol/src` sources, Vault-demo fixtures/tooling, and explicit toolchain inputs. Canonical and fresh evidence contain exactly that set and all 68 live hashes match.

The binding contains zero Reactive entries. Exactly these five current sources are excluded:

```text
protocol/src/reactive/EnsembleEpochReactive.sol
protocol/src/reactive/EnsembleReactiveAdapter.sol
protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol
protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol
protocol/src/reactive/types/ReactiveKeeperTypes.sol
```

They remain independently hash-frozen/reviewed under HOOK-10. HOOK-6 neither tests nor authenticates them; this exclusion is scope separation, not a Reactive acceptance or waiver.

## Retained full evidence audit

### Mutation JSON and oracles

Independent parsing covered every retained row without rerunning the matrix:

- generated = attempted = executed = passed = **14,708**; failed = skipped = **0**;
- **14,708** unique nonempty names and contiguous indices `0..14707`;
- **190** recomputed categories, with counts summing to 14,708 and exactly matching the report;
- **14,704** pre-owned-chain rejections and **four** post-owned-chain comparisons;
- every pre-chain row has nonzero verify/replay exits, its expected reason in both errors, no owned chain, and empty cleanup;
- unchanged and wall-clock-only controls pass both entrypoints with complete cleanup;
- all **12** library-removal cases reach their intended transaction/receipt oracle without `identity/order mismatch` shadowing;
- all **60** established oracle-preservation controls pass: five transaction cases and 55 coordinated simulation-readback cases;
- every row's identity, category, paths, expectation, reasons, exits, phase, startup flag, cleanup, outcome, and artifact bundle hash match the retained pre-repair05 matrix;
- `externalRpcUsed=false`, `scratchCleanup=true`, and `demo/vault/mutations` is absent.

The retained independent mutation audit is PASS with SHA-256 `403e0395cf6f8e5256848cbcec914e23ec31451f9a91d98ca844c082a0a6bbe1`.

### Forge, helpers, replay, and comparisons

- Retained accepted non-Reactive Forge evidence: **288/288 Success**, 288 unique identities in 38 suites, zero failures/skips/reasons/counterexamples, and exact specification-review-06 identity order. The accepted snapshot has 21 production sources, 37 tests, and two scripts; all live non-Reactive bytes and sets match. Runtime sizes/margins remain Hook **24,318/258**, Router **24,095/481**, and Vault **24,064/512** bytes.
- The established allowlisted helper fixture passed **77/77**. The live repository-wide helper discovery's 16 expectation failures come from separately owned `tools/reactive/README.md`; this is honestly recorded and is not a HOOK-6 regression.
- Canonical and fresh evidence each retain 37 stages, 75 transactions/receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments/runtimes, six libraries, nine library edges, 36 negative results, 26 operation-gas records, eight clock actions, and five commands. Replay is successful, semantically equal, owned-chain-only, and completely cleaned up.

| Independent comparison | Raw differences | Unexpected raw | Normalized differences | Four Forge logs |
|---|---:|---:|---:|---|
| Original vs canonical | 4,389 | **0** | **0** | all equal after duration-only normalization |
| Original vs fresh | 4,179 | **0** | **0** | all equal after duration-only normalization |
| Canonical vs fresh | 4,308 | **0** | **0** | all equal after duration-only normalization |

The retained comparison report SHA-256 is `fc3af66ceebaeb9c48b8bac476722bf27fd86a94bb9e80c71e42168ed09086a4`.

## Findings

None. **MINOR-06-01 is closed**, and no prior mutation oracle or cleanup guard was weakened.

## Final state and boundaries

- Final controlled hashes: **21/21 manifest07**, **47/47 accepted production**, **4/4 core-demo**, and **68/68 bound sources** matched.
- No HOOK-6 runner/probe or Anvil process remained. `demo/vault` contains only `artifacts/` and `logs/`; mutation and temporary test directories are absent.
- No candidate, production, Reactive, monitor, deployment, specification, canonical evidence, or Git state was modified. No external RPC, credential/wallet use, deployment, broadcast, publication, or submission occurred.
- The sole new repository artifact is this review. Quality/security review may proceed; deployment and submission gates remain separate.
