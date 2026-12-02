# HOOK-6 Vault demo tooling repair receipt 04

## Outcome and acceptance boundary

Repaired the sole MINOR finding in `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-04.md` (SHA-256 `14fd250d2ac7638a8724c138ac1ee6823c00456d3f4b9778bac09ac8b9afd581`). Descendant inspection now runs inside the cleanup `try/finally`; inspection failure no longer skips CLI signaling, pipe closure, or reaping. The original timeout/exception remains the reported error, and descendant-group termination remains best-effort using only authenticated PID/PGID/session/start-time/executable snapshots, with no unauthenticated fallback.

The public real post-readiness RED/GREEN regression, ordinary timeout, normal completion, synthetic no-survivor controls, PID-reuse control, standalone snapshot-failure probe, fresh canonical run, separate replay, both offline verifications, independent normalized comparison, complete mutation matrix, Python suites, full Forge suite, formatting, forced offline sizes, frozen hashes, and cleanup gates passed.

Status: **IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**. This is an implementation and execution receipt, not self-acceptance. Fresh independent specification review and then quality/security review remain required.

Manifest 05 was verified before work at SHA-256 `69618133d31d32d0f9663605d989e78b9da0e3d0f00a30e16172887e1caec518`; all **88/88** files, **47/47** accepted production files, and **4/4** core-demo files matched. Before any edit, the live owned tooling/evidence was copied to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-tooling-repair-04-20261202T065901Z/original`; all **70** copied files matched their sources by SHA-256. Backup manifest SHA-256: `1880bc437dd9e0debde41eccb6b9c5ce6de980782435c80f2f9d3a02bc0935c4`. Initial audit SHA-256: `9af7fb218190dd31e5a3eb93162755955ef986389d0afb84f9dd860aa0e4b548`.

## Public RED, repair, and GREEN

The new public regression uses the real `replay` child, real Forge/Runner/OwnedAnvil path, actual Anvil readiness, and the public signal-handler path. It forces `_run_mutation_cli` to time out after readiness and replaces only `_process_table` with `VaultDemoError("synthetic descendant process inspection failure")`. The child remains behind its post-readiness barrier, so the test proves cleanup rather than normal completion.

- **RED against unmodified tooling:** recorded CLI PID/PGID **69059/69059** survived; the test failed with `recorded CLI PID/PGID/session survived owned cleanup`. Targeted test teardown then removed the owned processes. RED log SHA-256: `ac5b805bce23b48915f7734a20e2efa8083b171f94cbd9e48d683b57302bf23f`.
- **Repair:** initialize the authenticated descendant snapshot inside the outer cleanup `try/finally`. If inspection raises, retain an empty authenticated snapshot, still signal the CLI through its normal exception/finally path, close and reap it, and invoke descendant cleanup only with the authenticated snapshot. Do not replace the original timeout with the inspection error and never signal guessed or reused identities.
- **GREEN:** the same real barrier regression passes and asserts the recorded CLI and Anvil PIDs, PGIDs, session leaders, and loopback listener are gone, while the error remains `mutation CLI timed out; owned process group terminated`. GREEN log SHA-256: `887971440464f4e1ea70a6d2943c1202907ea27740b2b3ae920220d40dbc09f5`.

The final standalone probe injected the inspection failure once after real readiness. Recorded CLI PID/PGID/session **34501/34501/34501** and Anvil PID/PGID/session **34797/34797/34797**, port **62194**, were all gone; the listener was closed and the timeout error was preserved. Probe report SHA-256: `c10a95bed1e03da7507e88d73948c35ab20f0604d77452668fe7c8a2dd3b47cf`.

Ordinary real timeout, real normal completion, and synthetic child/grandchild no-survivor controls all passed in the focused **5/5** run (log SHA-256 `26e99ad700e67ff61dc53a94369d040766dae41d45410a8684c1f41c6d81a6b9`). The separate PID-reuse control signaled an exact identity once and did not signal a reused identity; report SHA-256 `e3dafcfd142ae931fec4626693d4713872393c0155e1e7b2120dc1598bd12496`.

## Final commands and actual results

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a separate working directory is shown. Every final command exited 0.

```text
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 64
/usr/local/bin/python3 -m unittest tools.vault_demo.test_local_vault_demo -v
/usr/local/bin/python3 -m unittest discover -s tools/tests -v
/usr/local/bin/python3 -m unittest tools.demo.test_local_demo -v
```

The final adversarial run passed **11/11**, including the new snapshot-failure regression, ordinary timeout, normal completion, rejected-root, honest-phase, public-reference, synthetic no-survivor, and 60-case oracle-preservation controls. Its log is `demo/vault/adversarial-repair-04.log`. The final full vault suite passed **86/86** after the complete report was regenerated; helper and core-demo suites passed **77/77** and **17/17**, all `OK` with zero skips.

Original and fresh evidence each contain **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, six libraries, nine library edges, 16 runtimes, 36 negative records, 26 operation-gas records, eight clock actions, and five commands**. Replay returned `status=success`, `semanticComparison=true`, `firstDifference=null`, `ownedChainStarted=true`, `externalRpcUsed=false`, and all owned-process cleanup flags true. Both offline verifications returned `status=success`, `offlineOnly=true` again after the forced rebuild.

A separately written stdlib recursive comparison, without importing candidate tooling, found **zero normalized differences** and **zero unexpected raw differences**. There were **4,126** raw differences only in the documented transport/request-ID/process/mode/wall-clock classes. Independent field-only normalization of all four Forge text/JSON logs found exact equality. Comparison report SHA-256: `68db2b99a6382924420ab142403cb35508fec3c7bea0232d3badde346cc53fdb`.

### Complete regenerated mutation matrix

- generated = attempted = executed = passed = **14,708**;
- skipped = **0**, unique nonempty names = **14,708**, contiguous indices `0..14707`;
- categories = **190**, whose counts sum to 14,708;
- **14,704 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- unchanged and wall-clock-only controls passed both entrypoints;
- all **12** library transaction/receipt removal fixtures reached their intended oracles;
- all **60** established transaction/coordinated simulation-readback oracle-preservation cases passed;
- every current row's identity, category, paths, expectation, reason, exits, phase, startup flag, and outcome matched the accepted prior matrix;
- `externalRpcUsed=false`, `scratchCleanup=true`, and `demo/vault/mutations` absent.

Independent mutation audit: **PASS**, SHA-256 `694c8429e694898f51888ae427e2910a318762fe1171c08afbb36c9cf8553d4c`.

From `protocol/`:

```text
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

Full Forge JSON contains **288 unique identities in 38 suites, 288 Success**, exact pre-repair identity set/order, zero failures/skips, and zero non-null reasons/counterexamples. Formatting passed. Forced sizes compiled **128 files** with Solc **0.8.26** and the existing warnings. Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes (margins **258/481/512**).

Final controls matched **47/47 production files**, **4/4 core-demo files**, and all **19** manifest05 files outside the explicitly owned repair surface. No production or specification file changed. Final inspection found zero Anvil, Forge, demo-runner, public-replay-driver, mutation, probe, or mcporter processes. No temporary test directories remain under `demo/vault`; only `artifacts/` and `logs/` directories remain there. Final audit SHA-256: `25555777d0f65bab73bcbf8042c1a9f75785d9ff745aba1e45cc7fc8984e9a82`.

## Hash receipt

### Owned source and binding inputs

| File | SHA-256 |
|---|---|
| `tools/vault_demo/local_vault_demo.py` | `4a7dc07d4fa932b44d45a95cb92a12a78ba389e67f61f4d9fb5fbb937004d6a0` |
| `tools/vault_demo/test_local_vault_demo.py` | `af6ae803ba4ad180f176dd26afa091f95766e24b683a2d64b324b3e1c26e8ae0` |
| `tools/vault_demo/README.txt` | `f8c86f2cf100a3f37cbe8f82ca01930cd03ca10be4ad09f97a94a729e7946da5` |
| `tools/vault_demo/abi_support.py` (unchanged) | `acba6b8dfdb5c0a68f533d7838bb7b9c2b7563198d2efd0028d6eeea1f36c9c6` |
| `protocol/script/VaultDemo.s.sol` (unchanged) | `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae` |
| `protocol/test/fixtures/VaultDemoNegativeAdversaries.sol` (unchanged) | `58e3e058a4ef91dbadaae6f9eafa2106d1851ccd5bca9f7e8b514b49e6f7a8ca` |
| `protocol/test/integration/VaultDemoGas.t.sol` (unchanged) | `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d` |
| `protocol/test/integration/VaultDemoNegative.t.sol` (unchanged) | `590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f` |
| `verification/HOOK-6-VAULT-DEMO-DESIGN.md` (unchanged) | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` |
| `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-03.md` (unchanged) | `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51` |

### Canonical evidence and gate records

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `911307b4b5ae09960399717b6383a7a8886d37c09095841f3dafa03ae9988bbf` |
| `demo/vault-replay/evidence.json` | `2d584fa6685753e4232c3863e35f7669c3719f091cdb3f53aba0d56e3273a477` |
| `demo/vault-replay/replay-report.json` | `7a0c5dffecbb1a103da94ed22335ddf51e48d67ddaffbdb9698c14729cee7696` |
| `demo/vault/mutation-report.json` | `9ac1027ad2e8aa7226af082ea6835c1b1e46b352ce1f4014cdf1e9cc0205125a` |
| `demo/vault/mutation-driver.stdout` | `f19e228e290bfed605ca687d921c7149729e3bea04cc2ae6a73e8e66085ee14b` |
| `demo/vault/mutation-driver.stderr` | `3788563794754290e7537f8cd76db1f1ff6ad0b97b58df40122249352bdb8c6b` |
| `demo/vault/vault-demo-tests.log` | `2f14113cb8ad59815acc5447642d27b44873d56088083a7afb2a29fc6391b93e` |
| `demo/vault/python-helpers.log` | `6470dcd2a09cf9273992918a742ddada6071fde9ff645c50f325bd8793e2b44d` |
| `demo/vault/core-demo-tests.log` | `2d3191931a544e107bc7daee3828791432609656d40b459bb29e11f23342922c` |
| `demo/vault/adversarial-repair-04.log` | `b3c5b4cef98d256cdcb2f977782bd6ab0dc51166e0cc53c637687b1afd9c5d5b` |
| `demo/vault/full-forge-final.json` | `cecc017bb92b4c2c89d7ccad0f1462c6d0b44d18e5146b2ca0ff9a9f08685738` |
| `demo/vault/fmt-final.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `demo/vault/forge-sizes-final.log` | `b09da251dfd6d481986537ac66dc3dc02a53a8f9572601474c082ed460a3c6ac` |
| `demo/vault/forge-gas-normal.log` | `be64aeafbb4e364af5c4d53744bec4f883e1f5b178ec627d733ea5268947b57c` |
| `demo/vault/forge-gas-report.log` | `30c6eeff0410e533a289be8013c66c52271155dbd60d0dc4fd1710a19ac4a164` |
| `demo/vault/forge-negative.log` | `2041d3cb0e59a08ff95272be3651682b0ff19e4c68b841b316c4c47b3ec9bf10` |
| `demo/vault/forge-negative.json` | `84fcc35e830df3a45631799a1a07b5784332445706d769501a25cfdd673c2968` |
| `demo/vault-replay/forge-gas-normal.log` | `ce47afe8fa7f3707b80b90dc6ab9ed1e972970c2519f470c630d81038b79c3a0` |
| `demo/vault-replay/forge-gas-report.log` | `5b3e2f85e85f8d7223f5aa10b5110256334953c5919aa478fd639a4700036a67` |
| `demo/vault-replay/forge-negative.log` | `044ebea6bde0653d7049b314498ceff0a0a00ed78245bbd31b64bd3f1a1cd24d` |
| `demo/vault-replay/forge-negative.json` | `7e8101f6943c58f6e4569419044334f3dc9154fec0f0d1b24246560e6944f6c6` |
| `demo/vault/final-run.log` | `8035e2baf80eac0c25d4878d1daddbc4ee3d93371c8874c9a0fe187433b143c7` |
| `demo/vault/final-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/final-replay.log` | `0ea8875abcb9d056dc2785b4521f64213a90fbdffc9d0e3f17815ecd69f2ba9a` |
| `demo/vault/final-fresh-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/production-hashes.json` | `0d0ea1293a63c05c55dba41d51da2eca6fb37151e64cb95c8370c4dd4e53f99a` |
| `demo/vault/core-demo-hashes.json` | `06dfeb32d0ba4fd01ae645fa19d4fdbdb2aa0c0d8c69b468ee077a32682e67ab` |
| `demo/vault/final-verification-summary.json` | `0024c0f440cab77dd204a127f18ffdc08e6b896aaef78810b84072f1ccc2d73f` |

## Residual risks and open gates

1. Fresh independent specification review and subsequent quality/security review are still required. This receipt does not approve its own repair.
2. Evidence is local owned-Anvil software evidence only. It is not production security, economic, oracle-authenticity, target-chain gas, testnet/mainnet, deployment, publication, or submission evidence.
3. Offline verification proves recorded relationships and internal consistency. PID, port, readiness, and cleanup fields remain self-asserted historical residue; fresh replay authenticates the new execution, not a past listener.
4. If descendant inspection is unavailable, no unauthenticated descendant signal is attempted. The CLI's own normal exception/finally cleanup remains mandatory and was exercised by the real probe; authenticated descendant-group cleanup is used whenever a snapshot is available.

No production or specification edit, Git operation, external RPC, real credential/wallet use, testnet/mainnet action, deployment, publication, or submission occurred.
