# HOOK-6 integrated Vault/direct-exit demo independent quality/security review

## Verdict: FAIL / NOT APPROVED — 0 CRITICAL, 4 IMPORTANT, 3 MINOR

The functional execution and raw-chain replay gates are green, but the demo tooling is not accepted. New probes reproduced same-path input destruction, output/filesystem escape, a mutation-report false success, and acceptance of falsified process/toolchain/limitation metadata. These are local demo quality/security defects, not production protocol findings.

No production security, oracle authenticity, economic performance, target-chain gas, testnet/mainnet deployment, publication, or submission approval is given.

## Reviewed basis and integrity

| Input/control | Verified result |
|---|---|
| Review manifest 02 | SHA-256 `cf279421be4705096499f31d63ac268bd51790368c2a5bcb9a8ec21fb3984c3c`; **89/89** files matched initially and finally |
| Specification re-review 02 | SHA-256 `1efa5084c8d5c21f5865fc6e83c46a319610eccc849fc11d100bfffa42301b22`; PASS basis matched |
| Binding design / design review 03 | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` / `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`; unchanged |
| Accepted production manifest 03 | **47/47** actual files matched initially and finally |
| Core-demo controls | **4/4** actual hashes matched both the recorded expectations and accepted manifest, initially and finally |
| Canonical original evidence | SHA-256 `7de53cfd89ec76145252dce8b410dea8af1e81d4e9e337a724fd128150622860`; unchanged |

Review covered the complete runner/verifier, ABI adapter, script-only fixtures, new gas and negative Solidity tests, Python tests, captured evidence/artifacts/logs, and mutation generator/driver. No canonical source or evidence was edited. All replay, mutation, and adversarial work used an owned scratch directory that was removed afterward.

## Execution evidence

| Gate | Actual independent result |
|---|---|
| Full Forge JSON, from `protocol/` | Exit 0; **288 unique identities, 288 Success**, exact manifest order/set, zero failures/skips/reasons/duplicates |
| Vault-demo Python | **34/34 passed**, zero skips |
| Helper Python | **77/77 passed**, zero skips |
| Core-demo Python | **17/17 passed**, zero skips |
| `forge fmt --check` | Exit 0 |
| Forced `forge build --sizes --offline` | Exit 0; 128 files, Solc 0.8.26; existing compiler/lint warnings remain |
| Runtime sizes | Hook **24,318**, Router **24,095**, Vault **24,064** bytes |
| Original offline verification | Exit 0 initially, after the forced rebuild, and after all probes |
| Fresh owned-scratch replay | Exit 0; `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false` |
| Fresh offline verification | Exit 0 |
| Owned cleanup | Process group reaped, listener gone, log closed; final inspection found zero Anvil/runner/Forge processes |

Fresh evidence SHA-256 was `78806c16d9faffb8b704dc39fd55b3d6a127e38e55fa110d54411f7e62423309`. A separate comparison, rather than the runner's own verdict, confirmed exact original/fresh equality for all **75 transactions, 75 receipts, 165 logs, 791 readbacks, 16 runtimes, 16 deployments, six libraries, nine library edges, genesis, all 84 blocks, 37 stages, 36 negative records, and 26 operation-gas records**. Only JSON-RPC request IDs and documented wall-clock-bearing raw Forge log hashes were normalized.

### Mutation report and rerun limitation

The canonical report was parsed in full: **13,474 generated = 13,474 executed**, **147 categories**, **0 skipped**, 13,474 unique names, all rows passed, 13,472 pre-owned-chain rejections, and two owned-chain controls. Required fields, reasons, phases, exits, cleanup, and category cardinality were checked programmatically.

A fresh full rerun was attempted with `--jobs 64`. It exceeded the 420-second execution window after reporting 2,250 offline cases; it produced no final report and left no running process, so it is not counted as a completed gate. A subsequent stratified public-entrypoint rerun selected **1,515 cases across all 147 categories**, including every 13th case, first/last case per category, all 115 immutable-inside-byte cases, and all 128 rebuild-normalization negatives. **1,515/1,515 selected rows passed** and exactly matched the corresponding canonical rows; both owned-chain controls passed with cleanup. The driver exited 1 only because the intentional filter left 11,959 cases skipped. Scratch cleanup was true. This substantial sample does not replace a complete fresh 13,474-case rerun.

## IMPORTANT findings

### IMPORTANT-01 — `replay` permits identical input/output paths and destroys the original evidence

**Location:** `tools/vault_demo/local_vault_demo.py:2744-2761`, `1850-1859`, `482-486`, and public CLI wiring at `3930-3946`.

There is no distinct-path or distinct-output-directory guard. `replay_evidence` loads the original, then constructs `Runner(fresh_evidence_path)` even when it resolves to the input path. The runner atomically replaces that file and captures artifacts/logs beside it. The success report then computes `originalEvidenceSha256` from the already-overwritten path.

**Reproduced:** on an owned scratch copy, public `replay --evidence evidence.json --fresh-evidence evidence.json` exited 0. The input changed from SHA-256 `7de53cfd89ec76145252dce8b410dea8af1e81d4e9e337a724fd128150622860` to `7c4c1b9b804e80c0dfbeca6ddf1f09af865257ef63af2a77e8b8869182e7495c`, and its mode changed from `run` to `replay`. The report's original and fresh hashes were both the new hash, falsely erasing the original identity. The normal separate-path control preserved the input and passed.

**Impact:** a plausible operator mistake can overwrite canonical evidence and produce a success receipt that no longer identifies the original bytes. This violates the replay non-overwrite and evidence-isolation boundary.

**Required repair:** reject same-file and overlapping input/output trees before any write or process launch; retain the original hash in memory before execution; add public-CLI same-path, shared-parent artifact, and symlink-alias regressions. Re-run fresh replay and the complete mutation matrix afterward.

### IMPORTANT-02 — Artifact paths and output symlinks are not contained

**Location:** `ValidationContext.__init__`/`load_artifacts` at `tools/vault_demo/local_vault_demo.py:1863-1866` and `1880-1899`; `Runner.__init__`/`prepare` at `807-811` and `1006-1015`; file writes at `482-486`, `876-908`.

`artifactBundle.directory` is joined without rejecting absolute paths, `..`, or symlink escapes. Runner output directories and artifact/log files are opened through pre-existing symlinks without `lstat`/realpath containment or safe directory creation.

**Reproduced with owned sentinels only:**

1. Changing `artifactBundle.directory` to an absolute sibling scratch directory, with no local `artifacts` directory, made public offline `verify` exit 0. The verifier therefore read its trusted captured bundle outside the evidence tree.
2. Making fresh-output `artifacts` a symlink to an owned outside sentinel directory and executing the real `Runner.prepare()` succeeded. It wrote all 16 JSON artifacts outside the designated output tree. The sentinel `ForecastValidation.json` changed from SHA-256 `058bb8b69fa22c291412dc3f2e2f0aea4eb5180ede18476c7fc1bdf7f8d12dd8` to the current artifact hash `180895b9bdaa6211647ae89ac5b05e3f7c610a54b25796e061769ee709ce47b0`.

No canonical path was used as a target.

**Impact:** untrusted or accidentally pre-populated scratch can redirect reads and writes outside the intended review/replay boundary, including over another evidence bundle. Atomic replacement of the final artifact name does not prevent the parent-directory symlink escape.

**Required repair:** define an explicit owned output root; require a fixed relative artifact directory; reject absolute/parent-traversing paths and every symlink component; create a fresh owned directory with safe permissions; use no-follow/exclusive file operations and verify realpath containment immediately before every write. Add absolute-path, `..`, file-symlink, parent-symlink, and hardlink controls.

### IMPORTANT-03 — Duplicate mutation names can hide a failed case and report success

**Location:** `tools/vault_demo/local_vault_demo.py:3781-3786`, `3858-3899`, and status construction at `3903-3919`.

The generator/driver never requires unique case names. Results are stored in `results_by_name`; a later same-name result overwrites the earlier one. The final list is then reconstructed by looking up every case name, duplicating the surviving row. `executedCases` counts that reconstructed list rather than unique actual executions.

**Reproduced:** two generated cases shared `duplicate-case`. The first raised an intentional mutation-harness error and produced a failed row; the second was a valid schema rejection. The final report had `status=success`, `generatedCases=2`, `executedCases=2`, and two copied `passed=true` rows. The first failure survived only in transient progress output, not the verdict. The benign unique-name control with the same harness error correctly produced `status=failed`, raised, and cleaned scratch.

**Impact:** a future duplicate generator name can convert a real harness failure or false pass into a green mutation report, undermining the acceptance gate. The current canonical 13,474 names are unique, so this is a driver-integrity defect rather than evidence that the existing canonical rows were skipped.

**Required repair:** reject duplicate/empty names before creating scratch; key results by stable index rather than name; track actual execution attempts separately; require every per-case result to pass before writing success; add colliding-name and first-fails/last-passes controls in both serial and forked modes.

### IMPORTANT-04 — Process, toolchain, command, limitation, and clock-action evidence can be falsified without failing verify or replay

**Location:** `tools/vault_demo/local_vault_demo.py:1960-2001`, `_raw_projection` at `2697-2719`, and replay comparison at `2744-2761`.

Preflight checks process ownership/PID/group/cleanup and only requires a nonempty limitations list. It does not authenticate `process.command`, `toolchain`, `commands`, or the required limitation content. `clockActions` are not semantically validated. The replay projection omits all of these fields, so fresh execution does not detect their substitution.

**Reproduced through both public entrypoints:**

- Changed the recorded Anvil command to `anvil --host 0.0.0.0 --port 1`, set the Forge toolchain string to `unverified-toolchain`, and replaced limitations with `production security approved`. Offline `verify` exited 0 and fresh `replay` exited 0 with `status=success`.
- Incremented `clockActions[0].requestedTimestamp`; offline `verify` and fresh `replay` both exited 0.

Only evidence annotations were changed; actual execution remained owned loopback Anvil and no external RPC occurred.

**Impact:** the tooling can bless evidence whose recorded safety boundary and non-claims contradict its contents. Raw blocks still authenticate actual chain timestamps, but they do not make falsified process/toolchain/limitation records truthful.

**Required repair:** validate exact command schemas, loopback host, chain/tool versions, offline Forge arguments, command/log hash links, required limitation statements, and every clock action against raw blocks. Compare all security- and semantics-bearing fields during replay, normalizing only genuinely nondeterministic PID/path/duration fields. Add coordinated metadata mutations to the permanent matrix.

## MINOR findings and residual risk

### MINOR-01 — JSON duplicate keys are accepted

`load_validated` and artifact loading use default `json.loads` (`local_vault_demo.py:1894-1895`, `2691-2694`). A scratch evidence file containing an early duplicate `"schema": "ambiguous-duplicate"` and the later valid schema passed public offline verification with exit 0. Last-key-wins behavior can create parser differentials. Use an `object_pairs_hook` that rejects duplicates for evidence and artifacts. No alternate parser or external consumer was tested.

### MINOR-02 — Offline ABI output decoding accepts noncanonical trailing bytes

`abi_support.decode_parameters` (`tools/vault_demo/abi_support.py:86-92`) decodes but does not re-encode/compare function outputs; `validate_readbacks` at `local_vault_demo.py:2182-2193` consequently accepts them. Appending `00` to `readbacks[26].rawResult` and honestly recomputing its raw-response hash left decoded/expected values unchanged and public `verify` exited 0. This specific probe was offline-only. Fresh raw comparison is the compensating authentication boundary for raw substitutions, but canonical output re-encoding should fail closed offline as calldata/events already do.

### MINOR-03 — The child-environment denylist retains other sensitive variables

`clean_environment` at `local_vault_demo.py:510-517` removes selected key names but passes the remaining environment to Anvil and Forge. A synthetic-only probe confirmed that `AWS_SECRET_ACCESS_KEY`, `GITHUB_TOKEN`, and `FOUNDRY_ETH_RPC_URL` survive, while `PRIVATE_KEY`, `MNEMONIC`, and `ETH_RPC_URL` are removed. Current accepted tests do not read those retained names, FFI is disabled, and no real credential was accessed. Prefer a minimal allowlist so future fixtures or tool behavior cannot inherit unrelated credentials or RPC routing.

## Positive adversarial controls

- **Coordinated immutable/readback:** changing all four `LocalSwapRouter` manager immutable spans in deployment/final runtime, both raw `eth_getCode` readbacks, and annotations failed `verify` and `replay` in `PRE_OWNED_CHAIN` with `immutable binding value mismatch LocalSwapRouter:52326:372`; no fresh evidence or Anvil log was created.
- **Artifact normalization:** compiler-ID/source-map-only current-rebuild drift passed; adding actual deployed-bytecode drift to those allowed changes failed with `current artifact semantic mismatch ForecastValidation`.
- **Raw replay substitution:** an honestly rehashed `receipts[0].raw.effectiveGasPrice` change passed offline internal consistency but failed fresh replay at exactly `receipts[0].raw.effectiveGasPrice`; process-group reaping, listener removal, and log closure were all true.
- **Owned startup timeout:** a forced real-Anvil readiness timeout reaped the owned process group, removed the listener, and closed the log. The retained normal-exit and occupied-port tests also passed.
- **Benign controls:** unchanged public verification and separate-path fresh replay passed; the unique mutation-harness failure remained failed and cleaned scratch.

## Final decision and boundary

**NOT APPROVED.** The four IMPORTANT findings must be repaired and independently re-reviewed before local integrated-demo quality/security acceptance. A complete fresh mutation rerun is also still needed after repair; the 1,515-case stratified rerun and canonical 13,474-row report do not close that gate.

The sole new repository artifact is this report. All owned scratch was removed. Final checks again matched **89/89**, **47/47**, and **4/4** controlled hashes, original offline verification passed, and zero Anvil processes remained. No source self-repair, Git operation, external RPC, credential use, testnet/mainnet action, publication, or submission occurred.
