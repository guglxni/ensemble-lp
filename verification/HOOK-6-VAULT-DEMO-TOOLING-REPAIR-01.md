# HOOK-6 Vault demo tooling repair receipt 01

## Outcome and acceptance boundary

Repaired all four IMPORTANT and three MINOR findings in `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW.md` (SHA-256 `847a7dfee1ae759bcef4d07010a2e3139f44768b39f4413dc6880f55f91b88f7`). The final canonical run, offline verification, separate-root fresh replay, fresh verification, complete mutation driver, Python suites, full Forge suite, formatting, forced sizes, frozen hashes, and cleanup gates passed.

This is an implementation and execution receipt, not self-acceptance. Canonical evidence is `canonical=true` with `acceptance=IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`. Fresh independent specification review and then quality/security review remain required.

The pre-repair canonical bundle and four owned tool files were preserved before regeneration at `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-tooling-repair-01-original`. Its manifest records original evidence SHA-256 `7de53cfd89ec76145252dce8b410dea8af1e81d4e9e337a724fd128150622860`.

## RED / GREEN record

Each finding was reproduced through the owned Python tests or public CLI before its repair. Intermediate failed full-driver attempts were not counted as final gates.

| Finding / control | Reproduced RED | Verified GREEN |
|---|---|---|
| Noncanonical ABI output | `AbiCanonicalOutputTests.test_function_output_rejects_trailing_bytes` exited 1 because trailing output bytes were accepted. | Canonical decode/re-encode comparison rejects trailing and noncanonical bytes; focused test passed. |
| Sensitive child environment | `ChildEnvironmentTests.test_minimal_allowlist_drops_credentials_tokens_and_rpc_routing` exited 1 with synthetic AWS/GitHub/token/RPC sentinels surviving. | Explicit minimal allowlist passed, together with the real owned-Anvil lifecycle and both real Forge gas-mode controls. No real credential was used. |
| Recursive duplicate JSON keys | `StrictJsonTests` reproduced last-key-wins acceptance for evidence and artifact JSON. | Recursive `object_pairs_hook` rejection passed both public-verifier duplicate-key tests. |
| Replay input destruction / aliases | `ReplayPathIsolationTests` initially had no distinct-tree guard; same-path replay could overwrite input. | Four public CLI tests passed: same path, nested/shared artifact tree, symlink alias, and separate-tree control. Input bytes/hash are retained in memory and the control preserved the input. |
| Filesystem escape and unsafe outputs | `FilesystemBoundaryTests` and `RunnerFilesystemTests` reproduced absolute/parent/symlink/preexisting-target acceptance. | Ten tests passed for absolute path, `..`, evidence/log/artifact symlinks, parent symlinks, hardlinks, preexisting targets, safe permissions, and benign fresh output. Artifact directory is exactly `artifacts`. |
| Mutation name collision / false success | Serial and forked first-fails/last-passes duplicate-name controls reproduced result overwriting; empty names were also accepted. | Five driver tests passed: serial collision, forked collision, empty name, unique-name harness failure accounting, and separate fresh-tree unchanged control. Results/attempts use stable indices and success requires every generated case. |
| Process/toolchain/command/limitation/clock falsification | `MetadataAuthenticationTests` reproduced public verify acceptance of six coordinated metadata mutations, public replay acceptance, and replay-projection omissions. | Three focused tests passed. Exact Anvil schema/loopback/chain, actual Forge/Anvil/Python/Solc/foundry.toml identity, offline argv/log hashes, six exact limitations, and all eight clock actions are authenticated and included in replay comparison. |
| Permanent matrix omissions | `MutationMatrixCoverageTests.test_security_metadata_filesystem_and_parser_matrix_is_complete` exited 1 because `$.process.command` and the new controls were absent. | Coverage test passed; the matrix now includes every new metadata field plus path, symlink, duplicate-JSON, and noncanonical-ABI cases through both public entrypoints. |
| Replay build-log determinism | Separate-path replay initially failed at `commands[0].stderrSha256`; even `--jobs 1` produced nondeterministic lint output. | The exact offline build command uses `--jobs 1 --quiet`; original/fresh build logs and the complete replay projection match. Forced sizes separately retains compiler/lint warnings. |
| Driver ordering and mutation-harness defects exposed by RED runs | Full/selected runs exposed a genesis-block reason shadow, 16 clock-block `TypeError` harness cases, and gas/negative log reason shadowing. | Raw block/chain authentication now precedes process authentication; specialized gas/negative authentication precedes command-link checks. All 16 clock-block mutations rejected correctly, and the final 149-case focused new/control rerun had 149/149 passing rows. |

A prior complete execution reached all 13,606 offline cases without a case failure but could not replace a preexisting filtered report. That run was not counted. The filtered report was removed and the complete driver was rerun from case zero to the final successful report below.

## Implemented security boundaries

- Replay rejects same-file, resolved/symlink aliases, and overlapping input/output trees before any write or process. Canonical fresh evidence lives in the separate sibling root `demo/vault-replay`, not nested under `demo/vault`.
- Evidence/artifact/log access is restricted to the project demo root or owned scratch root. Reads reject symlink components and non-regular files. Writes use fresh owned `0700` directories, no-follow/exclusive `0600` files, realpath containment immediately before writes, and hardlink/preexisting-target rejection.
- Mutation names are validated before scratch creation or execution. Actual attempts and results are indexed independently of names; filtered development runs intentionally fail when cases are skipped.
- Replay compares the complete evidence projection. Normalization is limited to mode, actual local executable paths, owned port/PID/process-group/log filename, JSON-RPC request IDs, and exact hashes of wall-clock-bearing Forge test logs. Security and semantic metadata are retained.
- Child processes receive only `PATH`, `HOME`, `TMPDIR`, `TEMP`, `TMP`, locale/terminal keys, and `NO_COLOR` when present. Credential, token, private-key, mnemonic, AWS/GitHub, and RPC-routing variables are not inherited.

## Final commands and real results

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a separate working directory is shown. Every final command below exited 0.

```text
python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault-replay/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 64
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
python3 -m unittest discover -s tools/tests -v
python3 -m unittest tools.demo.test_local_demo -v
```

Original and fresh evidence each contain 37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, six libraries, 16 runtimes, 36 negative records, and 26 operation-gas records. Replay returned `status=success`, `semanticComparison=true`, `firstDifference=null`, and `externalRpcUsed=false`; its recorded original evidence hash is `e0aa203096d9eba8571c9cff82c63ee306bb9c8b5d7f94b0c6e5b527d1bb8144`.

The complete fresh mutation report has:

- `generatedCases=13608`, `attemptedCases=13608`, `executedCases=13608`, `skippedCases=0`;
- 13,608 unique names and stable indices, 13,608 passing rows, zero failed rows, and 169 categories;
- 13,606 pre-owned-chain rejections and two owned-chain controls;
- `scratchCleanup=true`, `externalRpcUsed=false`, and baseline evidence SHA-256 `e0aa203096d9eba8571c9cff82c63ee306bb9c8b5d7f94b0c6e5b527d1bb8144`.

Python results: 61/61 vault-demo tests, 77/77 helper tests, and 17/17 core-demo tests, all `OK` with zero skips.

From `protocol/`:

```text
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

Full Forge JSON contains 288 unique test identities, 288 `Success`, zero failures/skips, and zero non-null reasons. Formatting passed. Forced sizes compiled successfully with the existing warnings; runtime sizes are Hook 24,318 bytes, Router 24,095 bytes, and Vault 24,064 bytes. Original and fresh offline verification both passed again after the forced rebuild.

Frozen controls matched 47/47 production files and 4/4 core-demo files. Final inspection found zero Anvil, runner, or Forge processes; mutation scratch was removed. Temporary repair probes were removed, while the required original backup remains preserved.

## Hash receipt

### Owned source and documentation

| File | SHA-256 |
|---|---|
| `tools/vault_demo/local_vault_demo.py` | `a684a8d879d3e76b721b563e0ee166f1d637f73436a7fefb776228d2064b2c81` |
| `tools/vault_demo/abi_support.py` | `acba6b8dfdb5c0a68f533d7838bb7b9c2b7563198d2efd0028d6eeea1f36c9c6` |
| `tools/vault_demo/test_local_vault_demo.py` | `7f8ffbef8e96b866799691fe136d229e06f8edbcaceec9351c396812c0ec3cd4` |
| `tools/vault_demo/README.txt` | `3d3479a58a4e362112952e90ee37e15ac143de5956149e6c1e5c73d4617d694d` |

### Canonical evidence and gate records

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `e0aa203096d9eba8571c9cff82c63ee306bb9c8b5d7f94b0c6e5b527d1bb8144` |
| `demo/vault-replay/evidence.json` | `b4d6ab4a39a5ac8c11e185188ab212f8503ac7efc8dc35a184b68975c2d91e9b` |
| `demo/vault-replay/replay-report.json` | `58d1a143a1c43da91b51a419661f3ebfd309035dae04873601a3b96e2bdf0fa5` |
| `demo/vault/mutation-report.json` | `1ad29c90fa7c27a4fbf0844636012d0f1489fe8949890556243410f48ae6b48d` |
| `demo/vault/mutation-driver.stdout` | `11f6e45d44be1a5175340cb2418636f3689267dce11333e0c4f5df312f2b6b90` |
| `demo/vault/mutation-driver.stderr` | `5a8f8386c150ab320d07c85fb15b54d112f96608903ca9365abb24dd4f91be3f` |
| `demo/vault/vault-demo-tests.log` | `f9d5a2c1cc0dc30a1587065744d51bcc8908d2cabf4f0154fed29ab930d406e6` |
| `demo/vault/python-helpers.log` | `4fb0537ba558c83ebe65279c40da08f2ed8e20334cc72fb96aac26466a11cf28` |
| `demo/vault/core-demo-tests.log` | `089a83718db17655e5d928b8ccf6b78ef80c529531bf4eaf03b415621cbe19df` |
| `demo/vault/full-forge-final.json` | `b6923ce81c37866f36a91a808d75ea33fe9a2b7eb7a14319390dc57ff47f8a82` |
| `demo/vault/fmt-final.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `demo/vault/forge-sizes-final.log` | `29c8f79acf4b0b23db078292253a717b0bfe75f97422b24571535cbb1f8212a8` |
| `demo/vault/final-run.log` | `8035e2baf80eac0c25d4878d1daddbc4ee3d93371c8874c9a0fe187433b143c7` |
| `demo/vault/final-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/final-replay.log` | `d829a67f0cfb70428330de91a0cca60fa640bf5458e1d21d3bf35edec4649ccd` |
| `demo/vault/final-fresh-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/production-hashes.json` | `997a8848d13165f6cdcbdb47901856ae38c60a1ab9f7d2e325a2ef897a00b426` |
| `demo/vault/core-demo-hashes.json` | `06dfeb32d0ba4fd01ae645fa19d4fdbdb2aa0c0d8c69b468ee077a32682e67ab` |
| `demo/vault/final-verification-summary.json` | `6a8687d9ef19eaed646dcecbf74e0defa8bbceea80f7a1b08f6fb056ab1dc74b` |

## Residual risks and open gates

1. Fresh independent specification review and subsequent quality/security review are still required. This receipt does not approve its own repairs.
2. Evidence is local owned-Anvil software evidence only. It is not production security, economic, oracle-authenticity, target-chain gas, testnet/mainnet, deployment, publication, or submission evidence.
3. Filesystem containment protects designated owned demo/scratch trees; it is not a multi-tenant sandbox against malicious concurrent local writers.
4. Forge test logs contain wall-clock durations. Their exact hashes are authenticated offline and normalized only for fresh replay; parsed operation-gas and negative semantic records remain compared. Demo build logs use `--quiet`; forced sizes retains the existing compiler/lint warnings.

No root Git operation, external RPC, real credential use, testnet/mainnet action, production source edit, accepted Solidity test edit, core-demo edit, publication, or submission occurred.
