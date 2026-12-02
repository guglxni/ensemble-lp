# HOOK-6 Vault demo tooling repair receipt 02

## Outcome and acceptance boundary

Resumed the interrupted repair and completed the five findings in `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md` (SHA-256 `56711f4f0498e8bb691152b83b5574fc751ce28ea2bc350c28bf2c3c05eab284`). The final canonical run, separate fresh replay, both offline verifications, independent normalized comparison, complete mutation matrix, Python suites, full Forge suite, formatting, forced offline sizes, frozen hashes, and cleanup gates passed.

This is an implementation and execution receipt, not self-acceptance. Canonical evidence remains `canonical=true` with `acceptance=IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`. Fresh independent specification review and then quality/security review remain required.

Before any edit, the interrupted partial files were copied to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/vault-repair-02-resume-20261202T034025` and read back by SHA-256. The new backup manifest contains 31 files and has SHA-256 `296755db6d2056292d152a96dc448325ea1683c4c7515dcc62e0a3eda984e663`. The pre-repair backup at `scratch/vault-repair-02-original` was retained. Intermediate regenerated roots were moved under the new backup rather than deleted.

## Repairs and RED / GREEN evidence

| Finding | Implemented repair | Verification |
|---|---|---|
| IMPORTANT-01 parent race / fresh root | Public run/replay requires a newly created, executor-owned `0700` output root. Reads, exclusive `0600` writes, directory creation, and atomic replacement traverse with no-follow descriptor-relative operations and retain the parent descriptor through the operation. | Deterministic public `verify` read race, public `run` new-write race, and public `mutate` replacement race all triggered without external reads/writes or sentinel changes. Preexisting `0777` roots are rejected. |
| IMPORTANT-02 Forge log normalization | Whole-test gas is parsed into gas and negative records. Text normalization changes only explicit Forge duration spans; JSON normalization changes only `duration` fields and retains gas, logs, and every other value. Replay compares field-normalized hashes rather than whole-log placeholders. | Focused parser/projection tests passed. Coordinated whole-test gas, negative JSON `kind.Unit.gas`, and arbitrary non-duration content cases passed their intended rejection or post-chain controls; the wall-clock-only control passed both entrypoints. |
| IMPORTANT-03 port/PID/transport binding | The selected ephemeral port, PID, and process group are bound to the Anvil command, authenticated `eth_chainId` readiness record, and every retained transaction/readback transport. Offline validation recomputes the complete relationship. | Port `1`, port `65536`, coordinated URL/command, readiness transport, coordinated PID, and every transaction/readback transport mutation are in the complete matrix and rejected before owned-chain startup. |
| MINOR-01 exact source/log/schema | Offline validation requires the exact current source set and root, exact artifact-hash keys, exact account/unlocked schema, sequential unique transaction/receipt/log/readback IDs, and exact transaction/receipt/log/readback/stage annotation keys. | Source removal/root/unknown-key, artifact-key, account, duplicate/nonsequential log-ID, and unknown-annotation cases passed the focused tests and complete public-entrypoint matrix. |
| MINOR-02 whole-group timeout cleanup | Mutation CLIs start in owned sessions. Timeout and worker-failure paths terminate and reap the entire descendant group with TERM then KILL, close pipes, and remove case scratch. | A forced post-start timeout killed both a real child and grandchild; the normal child/grandchild control exited without survivors. |

The resumed focused repair suite passed **22/22**. The first expanded run had **76 tests**, with only the two expected failures caused by the retained partial five-case mutation report.

The first complete-matrix attempt then exposed an actual fixture-ordering defect in 12 library transaction/receipt removal cases: the new sequential-ID checks fired before the intended deployment-binding oracle. A new focused test reproduced all 12 failures. The mutation fixtures now renumber retained IDs and exact references while leaving the removed receipt's consumer explicitly dangling; the focused test passed and the final complete matrix included all 12 as passing cases. The validator was not weakened.

## Final commands and actual results

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a separate working directory is shown. Every final command below exited 0.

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

Original and fresh evidence each contain **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, six libraries, nine library edges, 16 runtimes, 36 negative records, 26 operation-gas records, eight clock actions, and five commands**. Replay returned `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false`, and all owned-process cleanup flags true. A separately written stdlib recursive comparison, without importing the runner, found **zero differences** after the documented normalization.

The complete fresh mutation report has:

- `generatedCases=14706`, `attemptedCases=14706`, `executedCases=14706`, `skippedCases=0`;
- **14,706 passing rows**, zero failed rows, 14,706 unique nonempty names, and contiguous stable indices `0..14705`;
- **188 categories**, whose counts sum to 14,706;
- **14,702 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- unchanged and wall-clock-only controls passing both public commands, plus two intended post-chain rejection controls;
- `scratchCleanup=true`, `externalRpcUsed=false`, and baseline evidence SHA-256 `022e8cce1756b71ea8a94a45c41ec1ce44379509441d5a72bb05522fbaa0b56c`.

Python results: **77/77 vault-demo tests**, **77/77 helper tests**, and **17/17 core-demo tests**, all `OK` with zero skips.

From `protocol/`:

```text
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

Full Forge JSON contains **288 unique identities in 38 suites, 288 Success**, exact manifest order/set, zero failures/skips, and zero non-null reasons. Formatting passed. Forced sizes compiled **128 files** with Solc **0.8.26** and the existing warnings. Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes. Both offline verifications passed again after the forced rebuild.

Frozen controls matched **47/47 production files** and **4/4 core-demo files**. Final inspection found zero Anvil, Forge, demo-runner, or mcporter processes. `demo/vault/mutations` is absent, and no temporary test directories remain under `demo/vault`; only `artifacts/` and `logs/` directories remain there.

## Hash receipt

### Owned source and binding inputs

| File | SHA-256 |
|---|---|
| `tools/vault_demo/local_vault_demo.py` | `2f2f1564813d809acdf8ae696fff47ace3f9e7e8d689489e7fa733ab0112881e` |
| `tools/vault_demo/test_local_vault_demo.py` | `4f677d2e7f1b854448166ac6bf3e808de837bdc9f9dadb9399ff47ecd28c7e45` |
| `tools/vault_demo/README.txt` | `cafd28ac6e517a8630e7aa79b6346c5b901cdebdc812f19cf9c753431a356b6f` |
| `tools/vault_demo/abi_support.py` | `acba6b8dfdb5c0a68f533d7838bb7b9c2b7563198d2efd0028d6eeea1f36c9c6` |
| `protocol/script/VaultDemo.s.sol` | `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae` |
| `protocol/test/fixtures/VaultDemoNegativeAdversaries.sol` | `58e3e058a4ef91dbadaae6f9eafa2106d1851ccd5bca9f7e8b514b49e6f7a8ca` |
| `protocol/test/integration/VaultDemoGas.t.sol` | `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d` |
| `protocol/test/integration/VaultDemoNegative.t.sol` | `590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f` |

### Canonical evidence and gate records

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `022e8cce1756b71ea8a94a45c41ec1ce44379509441d5a72bb05522fbaa0b56c` |
| `demo/vault-replay/evidence.json` | `1147c081faac27f081e7f500ce7ae838471b5d365c4efc11b69daf5f65c353b0` |
| `demo/vault-replay/replay-report.json` | `f82b8025fbf1a24b40b1982d83087a6fc75c01e8b970677ea5ae4ab382494115` |
| `demo/vault/mutation-report.json` | `3f77d387261cfb5791ed755d2a3b0339d4d16353a4939f058aa53e4c70b56bff` |
| `demo/vault/mutation-driver.stdout` | `f4433a846b64657cb40d9aee743ea0437db57560209cdef748187030b04f516e` |
| `demo/vault/mutation-driver.stderr` | `0d4ffc82e646c33c06396f2324a1bb177f12a6b955b781bfcc8fa129bf78ad32` |
| `demo/vault/vault-demo-tests.log` | `4fb8670a42c20fc0ba6791d164ea7a7f1016ef63d5e419664ae0f777f1cacc16` |
| `demo/vault/python-helpers.log` | `170cb1a0c171dc096a6e35b95654dc332b3b6cc55afd718359ddd5efa95a5c1d` |
| `demo/vault/core-demo-tests.log` | `dd313eefbb0e16b1ef7851c608022db4c21b8a4622b25e3a043f39ddd1d98090` |
| `demo/vault/full-forge-final.json` | `8076e2ed31eb8c5f624e641e251fbfe5838207dd1f59c6fd48ba268f2f675303` |
| `demo/vault/fmt-final.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `demo/vault/forge-sizes-final.log` | `1aeb947e52c746fee3f6ad30acfda9c07bf9c51e7fb9edb51d2179ae40566e66` |
| `demo/vault/final-run.log` | `8035e2baf80eac0c25d4878d1daddbc4ee3d93371c8874c9a0fe187433b143c7` |
| `demo/vault/final-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/final-replay.log` | `ea424c08d5f8a36839b6018ddda928e29a2094651e41869d3b16c99749bf02f7` |
| `demo/vault/final-fresh-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/production-hashes.json` | `0d0ea1293a63c05c55dba41d51da2eca6fb37151e64cb95c8370c4dd4e53f99a` |
| `demo/vault/core-demo-hashes.json` | `06dfeb32d0ba4fd01ae645fa19d4fdbdb2aa0c0d8c69b468ee077a32682e67ab` |
| `demo/vault/final-verification-summary.json` | `c1339dab973e9dd46f4baf932cb63a135fb62657fcbe9e05f454e9665abee886` |

## Residual risks and open gates

1. Fresh independent specification review and subsequent quality/security review are still required. This receipt does not approve its own repairs.
2. Evidence is local owned-Anvil software evidence only. It is not production security, economic, oracle-authenticity, target-chain gas, testnet/mainnet, deployment, publication, or submission evidence.
3. Offline verification proves the recorded port/PID/readiness/transport relationship and internal consistency. Those fields are inherently self-asserted historical residue and cannot prove that a past listener existed; fresh replay authenticates the new execution, not the historical listener.
4. Forge raw logs retain exact whole-file hashes offline. Fresh replay normalizes only explicit duration fields/spans; whole-test gas, negative JSON gas, arbitrary content, and complete parsed structures remain authenticated.

No production or specification edit, root Git operation, external RPC, real credential use, testnet/mainnet action, publication, or submission occurred.
