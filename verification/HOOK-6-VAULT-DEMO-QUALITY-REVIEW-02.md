# HOOK-6 integrated Vault/direct-exit demo final quality/security re-review 02

## Verdict: FAIL / NOT APPROVED — 0 CRITICAL, 3 IMPORTANT, 2 MINOR

The production snapshot, functional suites, canonical evidence, fresh replay, and targeted mutation rerun are green. The repaired tooling still has reproduced integrity defects: a parent-directory race can redirect a public-run artifact write into an external sentinel directory; non-wall-clock Forge result data can be falsified while both public entrypoints succeed; and the recorded Anvil port can be falsified while both entrypoints succeed.

This decision concerns only the local integrated demo. It gives no production security, oracle authenticity, economic performance, target-chain gas, testnet/mainnet deployment, publication, or submission approval.

## Reviewed basis and integrity

| Input/control | Verified result |
|---|---|
| Review manifest 03 | SHA-256 `baf3e61b2106e8d4afc9147c4e0e92a6b28f1dd8ca5ecbe51c5541563bd5ffc3`; **82/82** files matched before and after |
| Specification review 03 | SHA-256 `10c246aeefe83dbecf6f6dd42431b86a54619df361e1d70965bfcd66f58f5b28`; PASS basis matched |
| Prior quality FAIL | SHA-256 `847a7dfee1ae759bcef4d07010a2e3139f44768b39f4413dc6880f55f91b88f7`; matched |
| Tooling repair receipt 01 | SHA-256 `5980762540911a22f6898f09e331deee81fc5361cf0c98c99eed58317cf3da6e`; matched |
| Accepted production manifest 03 | SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** actual files matched before and after |
| Core-demo controls | **4/4** actual hashes matched the accepted manifest before and after |
| Canonical original / replay evidence | `e0aa203096d9eba8571c9cff82c63ee306bb9c8b5d7f94b0c6e5b527d1bb8144` / `b4d6ab4a39a5ac8c11e185188ab212f8503ac7efc8dc35a184b68975c2d91e9b`; unchanged |

Review covered the complete 4,358-line runner/verifier/mutation driver, ABI adapter, 1,247-line Python test module, Forge script fixtures, negative harness/adversaries, gas harness, captured artifacts/evidence/logs, and callers into the accepted production path. No canonical source or evidence was edited and no self-repair was performed.

## Execution evidence

| Gate | Actual independent result |
|---|---|
| Full Forge JSON from `protocol/` | Exit 0; **288 unique identities, 288 Success**, exact manifest order/set across 38 suites; zero failures/skips/duplicates/non-null reasons |
| Vault-demo Python | **61/61**, `OK`, zero skips |
| Helper Python | **77/77**, `OK`, zero skips |
| Core-demo Python | **17/17**, `OK`, zero skips |
| `forge fmt --check` | Exit 0 |
| Forced `forge build --force --sizes --offline` | Exit 0; **128 files**, Solc **0.8.26**, nine existing warning blocks retained |
| Runtime sizes | Hook **24,318**, Router **24,095**, Vault **24,064** bytes |
| Offline verification | Canonical original, canonical replay, and new replay all exited 0 after execution/probes |
| New separate-root replay | Exit 0; `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false`; all cleanup flags true |
| Final process state | Zero Anvil, Forge, or demo-runner processes; targeted mutation scratch absent |

The new replay evidence SHA-256 was `ff134e78fe30c0104748eb5c8d0b88c6da15989f6f13a1dd125ed07302911324`. A separately implemented recursive comparison, not the runner's verdict, found **zero differences** after the documented normalization. It covered 37 stages, 75 transactions, 75 receipts, 165 logs, 791 readbacks, 16 runtimes, 16 deployments, six libraries, nine library edges, 84 blocks, 36 negative records, 26 operation-gas records, eight clock actions, and five commands.

### Canonical report and targeted rerun

The full canonical 10,865,818-byte mutation report was parsed programmatically: **13,608 generated = attempted = executed**, zero skipped, 13,608 contiguous stable indices and unique nonempty names, **169 categories**, all rows passed, 13,606 pre-owned-chain rejections, and two post-owned-chain controls. Category counts, baseline hash, expected reasons, exit codes, phases, evidence/artifact hashes, cleanup, and external-RPC flags all reconciled. The complete independent rerun already recorded in specification review 03 was not duplicated.

A new public-driver targeted rerun selected **184 cases across all 169 categories**, adding high-risk endpoints and both owned-chain controls. **184/184 passed**: 182 pre-owned-chain rejections and two post-owned-chain controls, with cleanup true and both owned-chain cleanup records complete. Excluding development-filter row numbering, every selected outcome matched its canonical row. The driver intentionally exited 1 because the filtered run left 13,424 cases skipped; this is not represented as a complete rerun.

## IMPORTANT findings

### IMPORTANT-01 — Parent-directory TOCTOU still permits an external artifact write; fresh output-root ownership is not enforced

**Location:** `tools/vault_demo/local_vault_demo.py:524-638`, especially `_reject_symlink_components`, `_require_contained`, and `secure_open_new` at 609-621; `Runner.__init__`/`prepare` at 963-967 and 1141-1144; public `run` wiring at 4340-4342.

The write path checks every symlink component and realpath containment, then calls pathname-based `os.open(..., O_NOFOLLOW)` only after those checks. `O_NOFOLLOW` protects the final component, not a parent replaced between the check and open. `secure_mkdir_tree` also accepts an existing output root without requiring fresh ownership or safe permissions.

**Reproduced through public `run`:** an owned-scratch `sitecustomize` interposed only at the exact `os.open` boundary for `race-output/artifacts/ForecastValidation.json`, renamed the already-checked artifact parent, and substituted a symlink to an owned external directory. The public command created external `race-external/ForecastValidation.json` with the real artifact SHA-256 `180895b9bdaa6211647ae89ac5b05e3f7c610a54b25796e061769ee709ce47b0`. It later exited 1 because the expected internal file was absent. The separate sentinel remained byte-identical at SHA-256 `08deebc611098d9cf6861447418b563f575373768d2aff9ee352a931d16d007e`; no Anvil started.

A separate benign public replay into a preexisting `0777` output root exited 0 and left that root `0777`; only new `artifacts`/`logs` children were `0700`. Its unrelated sentinel remained unchanged. This confirms that the fresh-owned-root assumption is not enforced.

**Impact/preconditions:** a concurrent writer able to modify the output parent can redirect artifact, log, evidence, or replacement writes outside the designated tree. Owned scratch permissions reduce cross-user exposure, and no canonical path was targeted, but the reproduced write violates the containment boundary and the documented fresh-root control.

**Required repair:** require a fresh owned `0700` output root; use descriptor-relative traversal/opens with no-follow checks for every path component and retain directory descriptors through creation/rename; add deterministic public-entrypoint parent-swap races for reads, new writes, and replacement writes. Do not rely on a final-component `O_NOFOLLOW` or a pre-open realpath check.

### IMPORTANT-02 — Whole-log hash normalization hides non-wall-clock Forge result mutations from both entrypoints

**Location:** gas parser at `local_vault_demo.py:677-728`; negative JSON parser at 797-810; replay normalization at 2951-2961.

The gas parser requires but does not authenticate the whole-test `[PASS] ... (gas: N)` value, and the negative JSON parser ignores `kind.Unit.gas`. Replay then replaces the **entire** raw text/JSON log hashes with a wall-clock placeholder rather than normalizing only duration fields. Consequently, non-wall-clock result data and arbitrary parser-ignored content are outside fresh comparison.

**Reproduced:** in one coordinated fixture, the normal gas log's `test_k0CanonicalDepositAndExitGas()` whole-test gas changed from **2,052,640 to 2,052,641**, and the first negative JSON result's `kind.Unit.gas` changed from **893,054 to 893,055**. All associated command and evidence-record hashes were honestly recomputed; operation-gas `gasleft()` records and negative semantic outcomes were unchanged. Public `verify` exited 0 and public fresh `replay` exited 0 with `status=success`, `firstDifference=null`, and complete cleanup. Mutant original evidence SHA-256 was `3cc378e83cc6cf88333d24707debc47302417a6eb38806f7de90d5df523f4df0`; fresh evidence was `13cac70654fb9cdeec0cb57a73919e905a4e1ff218c4436e31cb52754b431019`.

**Impact:** both public entrypoints bless falsified raw supporting artifacts. The probe did not change product operation-gas labels/values or chain receipts, but it demonstrates that the normalization is not bounded to wall-clock metadata as required.

**Required repair:** compare complete parsed Forge result structures and normalize only explicit duration/timestamp fields. Alternatively, canonicalize the raw logs field-by-field and reject every other text/JSON difference. Add coordinated non-wall-clock gas and ignored-content mutations through both public entrypoints.

### IMPORTANT-03 — The recorded Anvil port remains falsifiable under verify and replay

**Location:** `validate_process_metadata` at `local_vault_demo.py:2119-2140`; `_raw_projection` at 2944-2948.

Preflight checks only that `process.command[4]` parses in range 1–65535. Replay replaces it with `owned-loopback-port`. No raw readiness/request field binds the recorded port to the original execution.

**Reproduced:** the canonical recorded command's port changed from **56695 to 1**, with no other edit. Public `verify` exited 0 and public fresh `replay` exited 0 with `status=success`, `firstDifference=null`, and complete cleanup. Mutant original evidence SHA-256 was `571f2ddbf012bb1b97bc737ed15bb23c834ce90ebbb3a3a4f1e076af1aac18f1`; fresh evidence was `006b7bb29031b7b8a279d367c14e735f6050e7d7f9b870697308852cda4324cc`.

**Impact:** the authenticated process command can describe a listener that was not used. Loopback host, chain ID, hardfork, gas settings, actual tool identity, offline Forge commands, limitations, and clock actions remain enforced, and this probe did not enable external RPC; the defect is the false process-evidence record and the incomplete closure of prior IMPORTANT-04.

**Required repair:** bind the selected port into authenticated readiness/RPC transport evidence and validate that binding offline. If fresh ports must differ, compare the authenticated relationship rather than deleting the original value from the projection. Add port/PID normalization negative controls and document any inherently self-asserted residue explicitly.

## MINOR findings

### MINOR-01 — Offline validation does not enforce the complete source set, unique log IDs, or exact annotation schemas

**Location:** `ValidationContext.__init__` at `local_vault_demo.py:2015-2030`; `load_artifacts` at 2036-2091; `validate_sources` at 2106-2117; transaction/log validation at 2336-2391.

New public probes established:

- removing `protocol/src/EnsembleEpochController.sol` from `sources.files` made `verify` exit 0; fresh replay then failed post-chain at `sources.files` with complete cleanup;
- changing `logs[0].id` to duplicate `logs[1].id` made `verify` exit 0; fresh replay failed post-chain at `logs[0].id`;
- changing `sources.root` to `not-the-reviewed-root`, adding an unknown `artifactBundle.artifactHashes.UnreviewedExtra` key, or changing `accounts.unlocked` to false each made offline `verify` exit 0.

The runner generates the correct canonical values, and tested source/ID omissions are caught by fresh comparison, so these are not final replay-authentication bypasses. They nevertheless weaken the standalone offline consistency/source-integrity claim and the required unique-ID/exact-record validation. Derive the exact current source set, require exact dictionary/key schemas and sequential unique log IDs, and add removal/unknown-key cases to the permanent matrix.

### MINOR-02 — Mutation-driver timeout cleanup kills only direct CLI children, not their process groups

**Location:** `run_mutations`/`execute_case` at `local_vault_demo.py:4193-4206` and worker handling at 4254-4290.

The mutation driver starts verify/replay CLIs without `start_new_session=True`. On communication timeout it calls `process.kill()` only on those direct children. If replay has already started Forge or owned Anvil, killing the Python parent does not itself terminate that descendant group; the exception path also bypasses normal scratch cleanup. This is source-derived, not a dynamically forced timeout in this review. Normal replay, post-chain rejection, startup/normal owned-Anvil tests, and all observed cleanup checks passed, and final process inspection found no orphan. Run driver CLIs in owned process groups, terminate/reap the whole group on every timeout/worker failure, and add a forced post-start timeout regression.

## Prior finding closure and positive controls

| Prior item | Re-review result |
|---|---|
| Replay same-file/resolved/symlink/hardlink aliases and overlapping trees | Static controls **closed**; retained tests and fresh separate-root replay passed |
| Absolute/traversal/symlink/hardlink containment | Static controls **closed**; parent race remains open as IMPORTANT-01 |
| Duplicate/empty mutation identities and parallel accounting | **Closed**; retained serial/forked tests passed, canonical indices/names reconciled, targeted parallel run passed |
| Process/toolchain/command/limitations/clock authentication | Host/chain/tools/offline argv/log links/limitations/clock **closed**; port remains open as IMPORTANT-03 |
| Recursive duplicate JSON | **Closed** for evidence/artifacts |
| Canonical/trailing ABI output | **Closed**; trailing output controls passed, and a new noncanonical indexed-address topic was rejected by padding validation |
| Minimal child environment | **Closed** for tested names; synthetic proxy/RPC/AWS/token canaries were absent from the cleaned environment, and a public replay carrying only synthetic canaries succeeded without external RPC |

Raw receipt/log/readback reconstruction, exact artifact normalization, six-library/nine-edge authentication, 115 immutable bindings, independent oracle inputs/outputs, negative-lane semantics, and `gasleft()` label separation remained green in the canonical report and targeted rerun. No external RPC, credentials, testnet/mainnet action, Git operation, publication, or submission occurred.

## Final decision and boundary

**NOT APPROVED.** The three IMPORTANT findings are reproduced tooling integrity/security defects and require repair followed by fresh specification and quality/security review. The green functional execution and canonical mutation evidence do not close them.

The sole new repository artifact is this report. All owned scratch was removed after final evidence collection. Final controlled hashes again matched **82/82**, **47/47**, and **4/4**; canonical original/replay and new replay offline verification passed; zero Anvil, Forge, or demo-runner processes remained.
