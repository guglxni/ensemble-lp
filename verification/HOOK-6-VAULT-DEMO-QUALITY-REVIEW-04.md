# HOOK-6 Vault Demo Quality/Security Review 04

## Verdict

**FAIL / NOT APPROVED — 0 CRITICAL, 0 IMPORTANT, 1 MINOR**

The retained independent matrix and all repaired functional, replay, reference, root-containment, and ordinary timeout controls authenticate correctly. A new fault-injection probe nevertheless reproduces a cleanup hole: if descendant process inspection fails during a real public-replay timeout, the mutation driver returns without signaling either the CLI or its separately grouped Anvil. The recorded CLI, Anvil process/group, and loopback listener all survive.

This decision concerns only the local HOOK-6 demonstration and its evidence tooling. It gives no production-security, oracle-authenticity, economic-performance, target-chain-gas, testnet/mainnet-deployment, publication, or submission approval.

## Reviewed basis, provenance, and toolchain

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

| Input | Independently recomputed result |
|---|---|
| `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-05.json` | SHA-256 `69618133d31d32d0f9663605d989e78b9da0e3d0f00a30e16172887e1caec518`; **88/88** files matched initially and finally |
| Specification review 05 PASS | `52e48c1395a687443f8146166f600cf6e5bb87d5ec97d23c01d6edb8e08ec208` |
| Repair03 receipt | `5e652decf1c6590a509b39dc4ba073de018eb6d341044924f830b6fa11413796` |
| Quality review 03 FAIL | `40df8042d85e6fca9c7a1750c887693e49c521cf4211798e86f3bf8710bd9cf5` |
| Accepted HOOK-5B manifest | `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** production files matched initially and finally |
| Core-demo controls | **4/4** actual hashes matched initially and finally |

Actual tools: Forge/Anvil/Cast **1.5.0-stable**, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; `/usr/local/bin/python3` **3.12.6**; `eth_abi` **5.2.0**. The retained forced-build log records Solc **0.8.26**. All new chain execution used owned loopback Anvil. No external RPC, wallet, credential, deployment, Git operation, publication, or submission was used.

### Evidence ownership boundary

The full **14,708-case** matrix was launched by the original independent quality reviewer in:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-04`

That reviewer exited while its owned mutation process continued; the process subsequently completed. I authenticated the retained report, driver logs, input bytes, every result row, and prior-oracle preservation. **I did not launch, rerun, or duplicate the full matrix.** New targeted probes and the new fresh replay are under:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-04-resumed`

Initial retained-evidence audit: `initial-retained-audit.json`, SHA-256 `d854958791e90c3f1addac6de2f7341ce0740e74c07134378de80f3bbb00f2ce`. Final audit: `final-audit.json`, SHA-256 `2baa87f1352946a2c55b368136d7079282a1e35292c84e1bdb80c6eb806a8de8`.

## Authenticated retained independent run

### Complete mutation matrix

Retained report: `mutation-input/mutation-report.json`, SHA-256 `a28c50962e7c48454fcc5b8d6c8a470bcb7d4be47ebf43fc4d7b6f1fd66473a3`. Canonical report SHA-256: `efebff4d6533dde71117ee2a2d9284fb0fd2318f5a25b547a1d538dde60a0d2d`.

Independent parsing of every row established:

- generated = attempted = executed = passed = **14,708**;
- skipped = **0**, failed = **0**;
- unique nonempty names = **14,708**, contiguous indices `0..14707`;
- **190** recomputed categories, whose counts sum to **14,708**;
- **14,704 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- every pre-chain row had nonzero verify/replay exits, its expected reason in both errors, no owned chain, and empty cleanup;
- unchanged and wall-clock-only controls passed both entrypoints with complete cleanup;
- chain-coherent raw-plus-decoded and arbitrary-Forge-content controls passed verify, failed replay for the intended reason, and had complete cleanup;
- every row had the exact result key set and well-formed evidence/artifact-bundle hashes;
- all row identities, categories, paths, expectations, reasons, exits, phases, startup flags, and pass outcomes matched the canonical report;
- `externalRpcUsed=false`, `scratchCleanup=true`, and no mutation scratch directory survived.

The copied matrix input authenticated against the canonical surface: evidence SHA-256 `45c2e8c58f7dfb2eb67f1b4d030f1a4082c49d49a2b2c93ed18bc98e88a6ed99`, all **16** captured artifacts matched, and the retained build/gas/negative/Anvil logs matched.

Driver stdout SHA-256 `f19e228e290bfed605ca687d921c7149729e3bea04cc2ae6a73e8e66085ee14b` records success, 14,708 cases, 14,704 pre-chain rejections, and four post-chain comparisons. Driver stderr SHA-256 `3788563794754290e7537f8cd76db1f1ff6ad0b97b58df40122249352bdb8c6b` contains all **58** expected progress records through 14,500/14,704 and no error.

All **12** library transaction/receipt removal cases reached their intended `deployment transaction binding mismatch <library>` or `missing deployment receipt <library>` oracle in both entrypoints; none was shadowed by `identity/order mismatch`. The retained **60-case** oracle-preservation set also passed: five established transaction oracles plus all **55** coordinated simulation-readback cases.

Comparison with the repair02 backup found exactly two added rows and two added categories: `log-000-transaction-reference` and `transaction-012-simulation-readback-reference`. All **14,706** prior rows retained their categories, paths, expectations, reasons, exits, phases, startup flags, and outcomes. No prior oracle was removed, relabelled, or weakened.

### Retained Forge, Python, replay, and semantic evidence

These are authenticated retained results from the original independent reviewer, not fresh full-suite reruns by this reviewer:

| Gate | Retained result | SHA-256 |
|---|---|---|
| Forge JSON | **288/288 Success**, 288 unique identities in 38 suites, zero reasons/counterexamples; exact canonical suite/identity order | `3892f24cba8f60eec6b81b1dd65eb084c0e9729eae8b6f65f823783c19ff6e39` |
| Vault-demo Python | **85/85**, `OK`, zero skips | `bdacc19949a6ccd197f376c897e4d4fcecb952c86ddafe02fb5051e3c02fd0c9` |
| Helper Python | **77/77**, `OK`, zero skips | `a0b68fac5e83211f18bcfbee3bdbf322a1ee6f055fd97d208bc2f67936ad9acb` |
| Core-demo Python | **17/17**, `OK`, zero skips | `04a41e253e26e61e526973a5b66f91adc96192f2e696b095f6a12822ebd23a82` |
| Forced offline sizes | 128 files, Solc 0.8.26; Hook/Router/Vault runtime **24,318/24,095/24,064** bytes; existing warnings retained | `d84cc39accad78c178e4feb26880f932e77fe621024531e01538f0cb36c93087` |
| `forge fmt --check` log | Empty success log | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The retained original, canonical-replay, and independent-fresh offline verification logs all returned `status=success`, `offlineOnly=true`; each has SHA-256 `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8`.

Retained fresh replay evidence SHA-256 is `a71c2cad63e697d6ab738e2645f83951e358a584b63519459e9ae19fd663bf24`; its report SHA-256 is `ee3fa61ea8a6224aeb04b5510893f5a31cb6686c877ebf8357f6cd551c8206a6`. It records semantic comparison success, no first difference, owned-chain startup, no external RPC, and complete process-group/listener/log cleanup. The retained independent comparison report, SHA-256 `6d66d607d6f943ef781c2715c1e345ef9c9fabc944f9d8f97c7d0f9261e7707e`, found zero normalized differences and zero unexpected raw differences for original versus canonical and original versus retained fresh replay. Raw counts were 4,366 and 4,429, confined to the documented transport/request-ID/process/mode/wall-clock classes; all four normalized Forge logs matched.

The retained semantic report, SHA-256 `e002181bd4750fd24d894036e4dc7c5311ae9d7691adf09683589addf6cf7eff`, independently decoded all four opposite-direction swaps and recovered all nine consumer/library edges. The retained PID-reuse control, SHA-256 `bdd47724dd1194651602e72754cc4bf6e8cb68b668151e77e705415183aa29ce`, signaled an exact identity once and did not signal a reused identity.

No separate full Forge/Python suite or forced size build was necessary. The targeted fresh replay below did execute the runner's normal owned Forge preparation as part of replay.

## New targeted execution

### Ordinary real timeout and normal cleanup: PASS

The real public-replay probe forced `_run_mutation_cli` to time out only after actual Anvil readiness:

- timeout CLI PID/PGID **63061/63061**; Anvil PID/PGID/session **63263/63263/63263**; port **60288**;
- the expected `mutation CLI timed out; owned process group terminated` error occurred;
- independent checks confirmed the Anvil PID, process group, session membership, and listener were gone.

The normal control used CLI PID/PGID **63272/63272** and Anvil PID/PGID/session **63478/63478/63478**, port **60296**. Replay succeeded with `ownedChainStarted=true`; actual PID, group, session, and listener were gone afterward. Report SHA-256: `ea574d5ab02a1f285faf6a37be395fd3ee65381707c385e35a4b3d2d4012e61d`.

### Rejected root and reference probes: PASS

A preexisting mode-**0777** output root containing a binary sentinel was rejected with exit 1 and `fresh owned 0700 output root required; preexisting root rejected`. Only `sentinel` remained; its bytes and modes were unchanged, and no evidence, replay report, or Anvil log was created.

| Mutation | Verify | Replay | Exact oracle | Fresh root |
|---|---:|---:|---|---|
| `logs[0].transactionId="tx-999999"` | 1 | 1 | `log transaction reference mismatch log-0` | absent |
| `logs[0].transactionId="tx-7"` | 1 | 1 | `log transaction/receipt relationship mismatch log-0` | absent |
| `transactions[12].simulationReadbackId="read-999999"` | 1 | 1 | `simulation readback reference mismatch tx-12` | absent |
| `transactions[12].simulationReadbackId="read-0"` | 1 | 1 | `simulation readback transaction/stage mismatch tx-12` | absent |

All four were rejected before owned-chain startup. Report SHA-256: `262cf8b983ef718c95cb113fd1997d3327328c6300c3f2346eea520d84cc0b6c`.

### New fresh replay and independent comparison: PASS

The normal cleanup control produced a separate fresh replay with:

- evidence SHA-256 `70911508aaa304a7930ab729c50df59c2ba2920fb1417715174f5c5144ee979a`;
- replay-report SHA-256 `e403c8d59b5581fce11e3aaaf657ef593cd3762da029ca6decf60680c6ec3b6c`;
- `status=success`, `semanticComparison=true`, `firstDifference=null`, `ownedChainStarted=true`, `externalRpcUsed=false`;
- return code 0 and process-group/listener/log cleanup all true;
- output root mode **0700**, evidence mode **0600**;
- 37 stages, 75 transactions/receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments/runtimes, six libraries, nine library edges, 36 negative results, and 26 operation-gas records.

Fresh offline verification of original, canonical, and new replay evidence all returned success. The separately written recursive comparison, without importing candidate tooling, found zero normalized differences and zero unexpected raw differences. Original versus canonical had 4,366 allowed raw differences; original versus new fresh replay had 4,209. All four normalized Forge logs matched. Comparison-report SHA-256: `ec19d1d7a7b8c0e791821fc0e845cf70a8b99104586b76866bb3c945cea3f8ee`.

The new semantic report again passed four raw swap decodes and nine artifact-derived library edges, SHA-256 `e002181bd4750fd24d894036e4dc7c5311ae9d7691adf09683589addf6cf7eff`. A separate stdlib integer oracle confirmed all six binding K0 identities; report SHA-256 `5c8bbcc150aa0e0a0a7570d0bd029b01ca129acb6d75ba189af5fdaf25a3b8fb`.

## MINOR finding

### MINOR-01 — Descendant-snapshot failure skips all real timeout cleanup

**Location:** `tools/vault_demo/local_vault_demo.py:4695-4698`, reached from `_run_mutation_cli` at lines 4735-4740 and the public mutation path at lines 4790-4791.

`_terminate_mutation_cli_group` evaluates:

```python
tracked = _descendant_processes(process.pid)
```

before entering its `try/finally`. `_descendant_processes` calls `_process_table`, which can raise on `ps` failure or timeout. If that happens, the function exits before signaling the CLI, before closing pipes, and before any descendant termination. The CLI's repaired signal-driven cleanup never runs because no signal is sent.

**Exact reproduction (with the script's hard-coded probe root initially absent):**

```text
env -u PYTHONPATH /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-04-resumed/snapshot_failure_probe_v3.py
```

The probe used the real public `replay` child and real Forge/Runner/OwnedAnvil path, installed the same parent signal handlers as public `main`, waited for actual Anvil readiness, forced the `_run_mutation_cli` timeout, and replaced only `_process_table` with `VaultDemoError("synthetic descendant process inspection failure")`.

Observed immediately after the error:

```json
{
  "error": "synthetic descendant process inspection failure",
  "identity": {
    "cliPid": 65951,
    "cliProcessGroup": 65951,
    "pid": 66257,
    "processGroup": 66257,
    "session": 66257,
    "port": 63986
  },
  "afterSnapshotFailure": {
    "cliPidAlive": true,
    "cliProcessGroupAlive": true,
    "anvilPidAlive": true,
    "anvilProcessGroupAlive": true,
    "listenerPresent": true
  }
}
```

The CLI and Anvil groups were distinct. The reviewer then terminated only the specifically recorded owned identities; final targeted cleanup removed the CLI, Anvil, groups, and listener. Probe-report SHA-256: `b461521063fabcf03553d0da2546ea1f95231b2b83ae3148a6a72e22ae0e11d8`.

**Impact and severity:** a timeout combined with local process-table inspection failure leaves a real CLI, separately grouped Anvil, and loopback listener running. This violates the binding exception/timeout/no-orphan requirement. The compound local fault precondition and absence of external RPC, funds, credentials, or candidate-state mutation make this **MINOR**, rather than the ordinary always-reachable timeout orphan classified as IMPORTANT in review 03.

**Required repair:** enter the cleanup `try/finally` before descendant inspection. Inspection failure must still signal the CLI through its normal exception/finally path, close and reap the CLI, and make a best-effort authenticated descendant cleanup without skipping that baseline cleanup. Add a real post-readiness regression with process inspection forced to fail and assert the recorded CLI/Anvil PIDs, groups, and listener are gone.

## Rejected new-defect hypothesis

A direct imported call to `run_mutations` without `main`'s signal-handler installation can leave survivors after a synthetic sibling-worker failure. That is not the documented public entrypoint. The faithful control calling `main(["mutate", ...])` reproduced the worker failure with exit 1 but left **no** CLI, Anvil, process-group, session, or listener survivor. Public-worker-control report SHA-256: `db233a2166c89b1b06a6b9b44331809059ab44b721cd60edd5030f219efaf8f6`. This internal-only harness variant is not counted as a finding.

## Final state and boundaries

- Final controlled hashes: **88/88 manifest05**, **47/47 accepted production**, and **4/4 core-demo** matched.
- No Anvil, Forge, demo-runner, public-replay-driver, mutation, probe, or mcporter process remained.
- No mutation scratch directory survived under the retained review root, resumed review root, or `demo/vault`; no temporary test directory remained under `demo/vault`.
- New scratch probe evidence is intentionally retained under the resumed review root. No candidate, production, specification, tooling, canonical evidence, or deployment file was modified. The sole new repository artifact is this review.
- Local owner marks and claim/state fixtures remain unauthenticated local inputs. Offline verification establishes recorded relationships and internal consistency; fresh owned-chain replay authenticates the new execution, not a historical listener.
- Approval remains blocked by MINOR-01. This is not production-security, economic, oracle-authenticity, target-chain-gas, testnet/mainnet, publication, or submission evidence.
