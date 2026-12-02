# HOOK-6 integrated Vault/direct-exit demo final independent specification re-review 03

## Verdict: PASS — 0 CRITICAL, 0 IMPORTANT, 0 MINOR

All prior functional gates remain green. The four IMPORTANT and three MINOR tooling findings in quality review `847a7dfee1ae759bcef4d07010a2e3139f44768b39f4413dc6880f55f91b88f7` are closed at the public-entrypoint level. The complete 13,608-case mutation driver was independently rerun from owned scratch with no stratified substitute, and 17 additional coordinated adversarial/benign probe checks passed.

This PASS is limited to the local integrated-demo specification. Fresh quality/security re-review remains gated. This is not production security, oracle authenticity, economic performance, target-chain gas, testnet/mainnet deployment, publication, or submission approval.

## Reviewed basis and integrity

| Input/control | Verified result |
|---|---|
| Review manifest 03 | SHA-256 `baf3e61b2106e8d4afc9147c4e0e92a6b28f1dd8ca5ecbe51c5541563bd5ffc3`; **82/82** files matched before and after every gate |
| Prior specification PASS 02 | SHA-256 `1efa5084c8d5c21f5865fc6e83c46a319610eccc849fc11d100bfffa42301b22` |
| Prior quality FAIL report | SHA-256 `847a7dfee1ae759bcef4d07010a2e3139f44768b39f4413dc6880f55f91b88f7`; matched the supplied basis |
| Tooling repair receipt 01 | SHA-256 `5980762540911a22f6898f09e331deee81fc5361cf0c98c99eed58317cf3da6e`; matched |
| Binding design / design review 03 | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` / `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`; unchanged |
| Accepted production manifest 03 | SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** actual files matched before and after |
| Core-demo controls | **4/4** actual hashes matched the accepted hashes before and after |
| Canonical original evidence | SHA-256 `e0aa203096d9eba8571c9cff82c63ee306bb9c8b5d7f94b0c6e5b527d1bb8144`; unchanged |
| Canonical separate-root replay evidence | SHA-256 `b4d6ab4a39a5ac8c11e185188ab212f8503ac7efc8dc35a184b68975c2d91e9b`; unchanged |

No canonical `demo/vault`, `demo/vault-replay`, production source/test, design, or prior review file was edited. All replay, mutation, and adversarial work used owned scratch. No source self-repair was performed.

## Functional execution and replay gates

| Gate | Independent result |
|---|---|
| Full Forge JSON from `protocol/` | Exit 0; **288 unique identities, 288 Success**, exact manifest order/set, zero failures/skips/duplicates/non-null reasons across 38 suites |
| Vault-demo Python | **61/61**, `OK`, zero skips |
| Helper Python | **77/77**, `OK`, zero skips |
| Core-demo Python | **17/17**, `OK`, zero skips |
| `forge fmt --check` | Exit 0 |
| Forced offline sizes build | Exit 0; **128 files**, Solc **0.8.26**; existing warnings retained |
| Runtime sizes | Hook **24,318**, Router **24,095**, Vault **24,064** bytes |
| Original offline verification | Exit 0 before replay and again after mutation/probes |
| Fresh replay to a new owned scratch root | Exit 0; `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false` |
| Fresh offline verification | Exit 0 immediately after replay and again after mutation/probes |
| Owned cleanup | Process group reaped, listener gone, log closed; final inspection found zero Anvil/Forge/runner processes |

The independent scratch replay evidence SHA-256 was `4c08bb7d3f75f82c5ec8170ae0c8772e9bd962f8f0520c2dab6ad95d274bdb8d`. A separate comparison implementation, rather than the runner's verdict, confirmed full normalized equality for **37 stages, 75 transactions, 75 receipts, 165 logs, 791 readbacks, 16 runtimes, 16 deployments, six libraries, nine library edges, 84 blocks, 36 negative records, 26 operation-gas records, eight clock actions, and five commands**. Normalization was limited to mode, owned PID/process-group/executable/port/log names, JSON-RPC request IDs, Forge executable path, and exact hashes of wall-clock-bearing Forge logs.

The evidence still contains **115 independently bound immutable spans**, the exact six-library/nine-edge graph, opposite-direction K1/K5 tick chains, and strictly positive collected fees on both token legs. K1 collected fees were `2,999,999,999,999` per token; K5 collected fees were `299,999,999,999,999,999` per token. These are local fixture facts, not economic claims.

## Repair closure

### IMPORTANT-01 — Replay input destruction and aliases: CLOSED

`validate_replay_paths` rejects same-file, resolved/symlink/hardlink aliases, and overlapping input/output trees before evidence writes or process creation. `replay_evidence` then retains the original bytes and SHA-256 in memory before constructing the fresh runner. The fresh output must be in a separate non-overlapping tree.

The retained same-path, nested-tree, symlink-alias, and separate-tree tests passed. A new disjoint-directory **hardlink-alias** public `replay` probe exited 1 with `replay input/output paths must be distinct files in non-overlapping trees`; the original bytes were preserved and no replay report or Anvil log appeared. The independent fresh replay used a separate new root and preserved the canonical input.

### IMPORTANT-02 — Artifact/output filesystem escapes: CLOSED

The captured artifact directory is exactly the relative path `artifacts`. Owned-root and realpath containment, symlink-component rejection, regular-file/no-follow reads, fresh `0700` directories, exclusive no-follow `0600` writes, and preexisting/hardlinked output rejection are enforced. Runner preparation creates fresh artifact/log directories and independent artifact copies.

New public-entrypoint probes passed for:

- absolute artifact-directory escape and `..` traversal: both `verify` and `replay` rejected before owned-chain startup;
- captured artifact-parent symlink: both entrypoints rejected and the external sentinel stayed unchanged;
- fresh-output artifact-parent symlink: public `replay` rejected before Anvil and preserved the sentinel;
- preexisting fresh-evidence hardlink: public `replay` rejected before Anvil and preserved the sentinel.

The retained artifact-file/log symlink, output-hardlink, safe-permission, and benign fresh-output tests also passed.

### IMPORTANT-03 — Mutation-name collision and false success: CLOSED

Empty, duplicate, absolute, and escaping names are rejected before mutation scratch creation. Attempts/results use stable indices, actual attempts are counted separately, and success requires every generated case to be attempted, executed, and passed with zero skips.

New controlled-generator probes through public `main()` reproduced first-fails/last-passes duplicate names in both serial (`jobs=1`) and forked (`jobs=2`) configurations. Both exited 1 before scratch/report creation. An empty name was likewise rejected before scratch. A unique-name valid-rejection control exited 0 with a successful one-case report and `scratchCleanup=true`; the retained unique harness-failure control remained failed rather than being overwritten.

### IMPORTANT-04 — Process/toolchain/command/limitation/clock falsification: CLOSED

Shared preflight authenticates the exact owned loopback Anvil command schema, chain/hardfork/gas settings, actual Forge/Anvil/Python/Solc/foundry.toml identities, five offline Forge argv/log-hash records, six exact limitations, and all eight clock actions against raw sequential blocks. The replay projection retains these fields and all other security/semantic metadata.

A new coordinated probe changed the Anvil command, Forge toolchain, limitations, offline Forge argv, command-log hash, and requested clock timestamp together. Public `verify` and `replay` both rejected before owned-chain startup. Independent projection checks located a difference for every individual field: `process.command`, `toolchain.forge`, `limitations`, `commands[1].argv`, `commands[0].stderrSha256`, and `clockActions[0].requestedTimestamp`.

### MINOR-01 — Duplicate JSON keys: CLOSED

Recursive `object_pairs_hook` rejection is used for evidence and captured artifacts. A new nested evidence probe inserted duplicate `process.owned` with the valid value last; both public entrypoints rejected with `duplicate JSON key: 'owned'` before owned-chain startup. The retained duplicate-artifact control also passed.

### MINOR-02 — Noncanonical/trailing ABI output: CLOSED

Function outputs are decoded and re-encoded for byte-for-byte canonical comparison. A new coordinated readback probe appended 32 trailing zero bytes and honestly recomputed the raw-response hash. Both public entrypoints rejected with `function result is not canonical ABI output`; replay rejection was pre-owned-chain.

### MINOR-03 — Sensitive child environment: CLOSED

Child processes receive only the explicit `PATH`, `HOME`, `TMPDIR`, `TEMP`, `TMP`, locale/terminal, and `NO_COLOR` allowlist when present. Synthetic `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `GITHUB_TOKEN`, `FOUNDRY_ETH_RPC_URL`, `ETH_RPC_URL`, `PRIVATE_KEY`, and `MNEMONIC` values were all absent from the cleaned environment. No real credential was used.

A separate benign public replay launched with those synthetic variables present exited 0 and produced `status=success`, `semanticComparison=true`, `externalRpcUsed=false`, and complete owned-process cleanup. Thus the allowlist blocks the synthetic secrets while the real Anvil/Forge lifecycle still works. Its fresh evidence SHA-256 was `ec3f12b916fd687921370d31bd1cf704bf7f1a780edbe2d6c5466ea1ed85cc4f`.

## Complete independent mutation rerun

The canonical 10,865,818-byte report was parsed in full before execution. The real CLI was then run from a new owned scratch copy with `--jobs 64` and no case filter. It exited 0 and produced:

- **13,608 generated = 13,608 attempted = 13,608 executed**, **0 skipped**;
- **13,608 unique names and stable indices**, all rows passed;
- **169 categories**, with category counts exactly matching the rows;
- **13,606 PRE_OWNED_CHAIN** rejections and **2 POST_OWNED_CHAIN** comparisons;
- every offline rejection had nonzero `verify`/`replay`, no owned-chain startup, and the expected reason in both outputs;
- the unchanged benign control passed both entrypoints; the chain-coherent control passed offline verification and failed fresh replay;
- both owned-chain controls recorded process-group reaping, listener removal, and log closure;
- `scratchCleanup=true`, mutation scratch absent, and `externalRpcUsed=false`.

Fresh report SHA-256: `87a7d8d575df02a7b6d32c271c4ad120a9a1330aa4ac40600d431b6212357762`. Canonical report SHA-256: `1ad29c90fa7c27a4fbf0844636012d0f1489fe8949890556243410f48ae6b48d`. Case names/order/categories/expectations matched exactly. The reports were exactly equal after normalizing only the owned scratch root in six symlink-error strings (cases 13,600–13,602); no semantic outcome differed.

## Additional adversarial and benign controls

The final probe run had **17/17 passing checks**. In addition to the repair-specific probes above, it included a benign original offline verification and the unique-name mutation control. Every expected prechain rejection preserved its mutant input and created no fresh root; every output sentinel remained byte-identical. The two successful fresh replays performed during this review both authenticated the unchanged original evidence and cleaned up their owned chains.

## Final decision and boundary

**PASS.** No CRITICAL, IMPORTANT, or MINOR specification gap remains in the repaired integrated-demo basis reviewed here. The sole new repository artifact is this report. Owned scratch was removed after the final hash/process checks; no Anvil, Forge, or demo-runner process remained. No Git operation, external RPC, credential use, testnet/mainnet action, publication, or submission occurred. Quality/security re-review is still required, and production/oracle/economic/target-chain claims remain outside scope.
