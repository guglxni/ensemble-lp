# HOOK-6 Vault Demo Specification Review 06

## Verdict

**FAIL / NOT APPROVED — 0 CRITICAL, 0 IMPORTANT, 1 MINOR**

Repair04 closes quality review 04's descendant-snapshot cleanup finding. The full Forge/Python suites, complete 14,708-case matrix, original/canonical/independent-fresh verification, fresh replay, independent comparisons, rejected-root/reference probes, and required real timeout/normal/PID-reuse/no-survivor controls all passed. No prior mutation oracle was weakened.

A new real post-readiness probe nevertheless found **MINOR-06-01**: when the initial descendant snapshot succeeds but a later authenticated process-table re-inspection fails, cleanup raises the inspection error instead of preserving the original timeout and aborts the remaining descendant-group cleanup. The real CLI's own signal cleanup removed the single Anvil in this probe, so no survivor is claimed for that exact run; the reproduced defect is error replacement plus aborted best-effort descendant processing.

Approval is limited to the local HOOK-6 demonstration and its offline/fresh-owned-Anvil evidence. This is not production-security, economic, oracle-authenticity, target-chain-gas, testnet/mainnet-deployment, publication, or submission approval.

## Scope and binding inputs

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

| Input | Independently recomputed result |
|---|---|
| `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-06.json` | SHA-256 `8c4f28dcac474d861a8836627d557632a785a87bfcf19e16ce48cc981e8f87c5`; **91/91** files matched initially and finally |
| Repair04 receipt | `47ffe09e7547538c52a119614a03c52949520e9d6ecc02dd08b54089102ceed1` |
| Quality review 04 FAIL | `14fd250d2ac7638a8724c138ac1ee6823c00456d3f4b9778bac09ac8b9afd581` |
| Specification review 05 | `52e48c1395a687443f8146166f600cf6e5bb87d5ec97d23c01d6edb8e08ec208`; treated as historical evidence only |
| Binding design | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` |
| Design review 03 PASS | `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51` |
| Accepted HOOK-5B manifest | `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** production files matched initially and finally |
| Core-demo controls | **4/4** actual recomputed hashes matched initially and finally |

Actual tools: Forge/Anvil/Cast **1.5.0-stable**, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; `/usr/local/bin/python3` **3.12.6**; `eth_abi` **5.2.0**; Solc **0.8.26** from the forced offline build. All chain execution used owned loopback Anvil. No external RPC, wallet, credential, deployment, Git operation, publication, or submission was used.

Review scratch: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-spec-review-06`.

## Independent build and test execution

Every Forge command ran separately from `protocol/`; Python commands ran separately from the repository root with `PYTHONPATH` removed.

| Check | Actual independent result | SHA-256 |
|---|---|---|
| `forge test --json --offline` | Exit 0; **288/288 Success**, 288 unique identities in 38 suites, zero non-null reasons/counterexamples; exact canonical identity order | `b32840de10c45a8ab038676a486c9e9735ddc8f518db985f67b414e207e27a58` |
| `forge fmt --check` | Exit 0; empty log | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `forge build --force --sizes --offline` | Exit 0; **128 files**, Solc **0.8.26**, existing warnings retained | `bc98de21716c518c99db534a14560764ecfaeb56602a60e6d6aa1ce1432c57e2` |
| `python3 -m unittest tools.vault_demo.test_local_vault_demo -v` | **86/86**, `OK`, zero skips | `4ad2b8557baae90ea555da17260295d7d65a186916b57fc69316a4a4611c73a3` |
| `python3 -m unittest discover -s tools/tests -v` | **77/77**, `OK`, zero skips | `36970f6d724bd032cb5eecdb35a7655a0b79868582a8dd754f9504718ff73742` |
| `python3 -m unittest tools.demo.test_local_demo -v` | **17/17**, `OK`, zero skips | `1a3fbf33ce571cdf49c2f9203c7e407e4a7cb0d842e175437e6a8708278cb0e8` |

Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes, with EIP-170 margins **258/481/512** bytes.

## Offline verification, fresh replay, and independent comparisons

The public `verify` entrypoint returned exit 0 with `status=success` and `offlineOnly=true` for the original evidence, canonical replay evidence, and independent fresh evidence. Original and canonical verification passed again after all probes; all five verification logs have SHA-256 `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8`.

Each evidence set contains **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, 16 runtimes, six libraries, nine library edges, 36 negative results, 26 operation-gas records, eight clock actions, and five commands**.

The independent fresh replay returned `status=success`, `semanticComparison=true`, `firstDifference=null`, `ownedChainStarted=true`, `externalRpcUsed=false`, Anvil return code 0, and `processGroupReaped=listenerGone=logClosed=true`. Its fresh root mode is **0700** and evidence mode **0600**.

| Artifact | SHA-256 |
|---|---|
| Original evidence | `911307b4b5ae09960399717b6383a7a8886d37c09095841f3dafa03ae9988bbf` |
| Canonical replay evidence | `2d584fa6685753e4232c3863e35f7669c3719f091cdb3f53aba0d56e3273a477` |
| Independent fresh evidence | `e8ceca7ce38dfa18f842c709e8a6a45a7be4d8ff5f57d029645a86cfc7440477` |
| Independent fresh replay report | `22c8f362083b53fb5f8b9186ed48c360b3aed7fd2dcadad0e3711e93cab1f41b` |
| Fresh replay stdout | `05b02423b18a30ecf314135ffeb097f3be6ddfd423deddd8799446194783a5be` |

A separately written stdlib recursive comparator, without importing candidate tooling, found:

| Comparison | Normalized differences | Raw differences | Unexpected raw differences | Four normalized Forge logs |
|---|---:|---:|---:|---|
| Original vs canonical replay | **0** | 4,126 | **0** | all equal |
| Original vs independent fresh replay | **0** | 4,429 | **0** | all equal |

Every raw difference was confined to the documented mode, selected loopback port/PID/PGID, log path, JSON-RPC request-ID/transport, and wall-clock-bearing Forge-log-hash classes. Only the actual Anvil command's port argument differed; all other argv entries remained exact. Comparison report SHA-256: `c4fd8b1e0ef890f14e7bf620170b227198cf71cff3c05301e40ad67509ac57b3`.

A separate independent static audit decoded all four raw swap calldata vectors, recomputed all six K0 full-precision identities from recorded values, and derived all nine consumer/library edges and multiplicities from captured artifacts. Original, canonical, and independent-fresh executions all matched. Semantic audit SHA-256: `0fa9d84e9bbdb2d579da5a2c2a43dc0f66318b52776330fc7da0976a5a4adfcf`.

## Complete fresh mutation matrix

The real public driver was run with `--jobs 64` against a clean copied input tree. The copied input contained 24 files, all source-hash matched, with no preexisting mutation report or mutation working directory. Input audit SHA-256: `bbf5316211d717ecc516bdcf4e0776a6c90d257a555e1ea20c9e98b9266ecd99`.

Fresh report: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-spec-review-06/mutation-input/mutation-report.json`

- Fresh report SHA-256: `425f9cd5a466f07a50d2b54b5eb310c997e982e4c54a299e605b9b9a9669f907`.
- Driver stdout/stderr SHA-256: `f19e228e290bfed605ca687d921c7149729e3bea04cc2ae6a73e8e66085ee14b` / `3788563794754290e7537f8cd76db1f1ff6ad0b97b58df40122249352bdb8c6b`.
- Independent every-row audit: **PASS**, SHA-256 `b099f38a7b262c77cc57083d1a21cef10ea800482f0e491ea9b1fc261a457a2b`.

Independent parsing established:

- generated = attempted = executed = passed = **14,708**; failed = skipped = **0**;
- **14,708** unique nonempty names and contiguous indices `0..14707`;
- **190** recomputed categories, whose counts sum to 14,708 and match the report;
- **14,704 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- every pre-chain row had nonzero verify/replay exits, its expected reason in both errors, no owned chain, and empty cleanup;
- unchanged and wall-clock-only controls passed both entrypoints with complete cleanup;
- chain-coherent raw-plus-decoded and arbitrary-Forge-content controls passed verify, failed replay for the intended reason, and had complete cleanup;
- every row had the exact result key set and well-formed evidence/artifact hashes;
- `externalRpcUsed=false`, `scratchCleanup=true`, and the mutation scratch directory is absent.

All **12** library transaction/receipt removal fixtures reached their intended `deployment transaction binding mismatch <library>` or `missing deployment receipt <library>` oracle in both entrypoints; none was shadowed by `identity/order mismatch`. All **60** established oracle-preservation cases passed: five transaction cases plus all **55** coordinated simulation-readback cases.

Every fresh row's identity, index, category, paths, expectation, expected reason, exits, phase, startup flag, and pass outcome matched both the current canonical report and the retained pre-repair04/repair03 backup. Canonical versus repair03 and fresh versus repair03 each had **zero** mismatches across all 14,708 rows. No oracle was removed, relabelled, or weakened.

## Required repair04 cleanup reproduction: PASS

The independent probe used the real public `replay` child, real Forge/Runner/OwnedAnvil path, actual Anvil readiness, public signal handlers, and a post-readiness barrier. It forced `_run_mutation_cli` to time out and replaced `_process_table` with `VaultDemoError("synthetic descendant process inspection failure")`.

| Control | CLI PID/PGID/session | Anvil PID/PGID/session | Port | Result |
|---|---|---|---:|---|
| Forced post-readiness timeout with `_process_table` failing | **88855/88855/88855** | **89059/89059/89059** | 56758 | Exact original `mutation CLI timed out; owned process group terminated`; every recorded PID/PGID/session and listener gone |
| Ordinary real post-readiness timeout | **89064/89064/89064** | **89265/89265/89265** | 56764 | Same original timeout; every recorded identity and listener gone |
| Real normal completion | **89273/89273/89273** | **89473/89473/89473** | 56770 | Replay success, owned chain started, no external RPC, every recorded identity and listener gone |

The CLI and Anvil groups were distinct in all three controls. Synthetic child/grandchild forced-timeout and normal-completion controls both passed without survivors. The PID-reuse control signaled the exact authenticated identity once with TERM and did not signal the changed-start-time reused identity. Cleanup report SHA-256: `c330e1a22113eb2b8487dad29f19cc919aac85aa6c0ef70ed6e7ee6c13c194c6`.

Thus quality review 04's original MINOR finding is closed.

## Rejected roots, references, transport, logs, and schema

A public replay probe used a preexisting mode-**0777** output root containing a binary sentinel. It exited 1 with `fresh owned 0700 output root required; preexisting root rejected`. Only `sentinel` remained; its bytes and both modes were unchanged, and no evidence, replay report, or Anvil log was created.

Separate public-entrypoint probes produced:

| Mutation | Verify | Replay | Exact oracle | Fresh root |
|---|---:|---:|---|---|
| `logs[0].transactionId="tx-999999"` | 1 | 1 | `log transaction reference mismatch log-0` | absent |
| `logs[0].transactionId="tx-7"` | 1 | 1 | `log transaction/receipt relationship mismatch log-0` | absent |
| `transactions[12].simulationReadbackId="read-999999"` | 1 | 1 | `simulation readback reference mismatch tx-12` | absent |
| `transactions[12].simulationReadbackId="read-0"` | 1 | 1 | `simulation readback transaction/stage mismatch tx-12` | absent |

All four were rejected before owned-chain startup. Probe report SHA-256: `e58906c844341ed783f537fe098ac43efea529f5ba43a8a7c5251605d361b680`.

The fresh 86-test suite also independently passed the falsified port/PID normalization controls, valid process-transport control, exact log-ID/schema controls, wrong-schema rejection, recursive duplicate evidence/artifact key rejection, log/simulation relationship tests, and library-removal oracle regression. The complete matrix retained those transport/log/schema mutation oracles.

## MINOR finding

### MINOR-06-01 — Later descendant re-inspection failure replaces the original timeout

**Location:** `tools/vault_demo/local_vault_demo.py:4661-4692`, reached from `_terminate_mutation_cli_group` at lines 4716-4719 and `_run_mutation_cli` at lines 4741-4743.

Repair04 catches failure of the initial `_descendant_processes(process.pid)` snapshot. It does not contain failures from later `_process_table()` calls in `_terminate_tracked_descendant_groups`:

```python
def authenticated_members():
    current = [row for row in _process_table() if row["pgid"] == pgid]
```

The outer cleanup `finally` calls `_terminate_tracked_descendant_groups(tracked, process.pid)` without catching such an error. Consequently, the cleanup call raises before `_run_mutation_cli` can execute its intended:

```python
raise VaultDemoError("mutation CLI timed out; owned process group terminated") from exc
```

This contradicts repair04's explicit contract that inspection failure preserves the original timeout/exception and that authenticated descendant-group cleanup remains best-effort.

**Exact reproduction:**

```text
env -u PYTHONPATH /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-spec-review-06/independent_cleanup_probes.py
```

The `secondary-reinspection-failure` mode uses the same real public replay/readiness/timeout path, but allows the first process-table snapshot to succeed and forces the next authenticated re-inspection to fail. Observed:

```json
{
  "processTableCalls": 2,
  "error": "synthetic descendant re-inspection failure",
  "originalTimeoutPreserved": false,
  "identity": {
    "cliPid": 89512,
    "cliProcessGroup": 89512,
    "cliSession": 89512,
    "pid": 89711,
    "processGroup": 89711,
    "session": 89711,
    "port": 59796
  },
  "noSurvivors": true
}
```

The recorded CLI and Anvil identities and listener were independently confirmed gone because the CLI's normal signal-driven cleanup succeeded. No survivor is asserted for this exact single-Anvil run. The demonstrated impacts are loss of the original timeout diagnostic and termination of the remaining authenticated descendant-group cleanup loop. The compound local fault precondition and local-only evidence scope make this **MINOR**.

**Required repair:** contain later process-table/re-inspection failures inside best-effort descendant cleanup, continue baseline CLI close/reap and other safely authenticated groups as applicable, and never replace the original timeout/exception with a cleanup-inspection error. Add a real post-readiness regression where the first snapshot succeeds and a later re-inspection fails; assert the exact original error and no owned survivors. Do not add an unauthenticated signaling fallback.

## Final state and boundaries

- Final controlled hashes: **91/91 manifest06**, **47/47 accepted production**, and **4/4 core-demo** matched.
- Final original and canonical offline verification both returned success.
- No Anvil, Forge, demo-runner, public-replay-driver, mutation, probe, or mcporter process remained.
- Canonical and review mutation scratch directories are absent; `demo/vault` contains only `artifacts/` and `logs/` directories and no temporary test entries.
- Final audit SHA-256: `a73fe3b7b62e99652e7f113447d81d99f2e62c991a59085872fb69cbd0af9d39`.
- No candidate, production, specification, tooling, canonical evidence, or deployment file was modified. The sole new repository artifact is this review.

Local owner marks and claim/state fixtures remain unauthenticated local inputs. Offline verification establishes recorded relationships and internal consistency; fresh owned-chain replay authenticates the new execution, not a historical listener. Approval remains blocked by MINOR-06-01.
