# HOOK-6 Vault demo gas implementation receipt

## Status and scope

**Implemented and locally verified.** `protocol/test/integration/VaultDemoGas.t.sol` adds Forge `gasleft()` instrumentation for the integrated demo's production Vault operations. This is test and diagnostic evidence only, not integrated-demo acceptance, deployment evidence, target-chain gas approval, or independent review.

Only the new test and this receipt were added under the authorized repository paths. Production `src`, existing tests, `tools/vault_demo`, `demo/vault`, manifests, and the design document were not edited. No network/RPC, deployment, credentials, publication, submission, or root Git operation was used.

The test inherits `DirectExitTestBase`, whose `_createVault()` deploys the real `EnsembleVault`. It uses the existing Router, Hook, PoolManager, public entrypoints, swap router, and exact claim fixture. It does not use a Vault subclass, storage injection, direct library settlement, receipt `gasUsed`, or `eth_estimateGas`.

## Instrumentation contract

Deposit measurement is:

```solidity
vm.prank(ALICE);
uint256 gasBefore = gasleft();
receipt = vault.deposit(amount0, amount1, minShares, mark);
uint256 gasAfter = gasleft();
```

Exit measurement ABI-encodes the existing public `VaultExitRequest`, applies `vm.prank`, then samples immediately around the actual external call to the Vault's public `exit` entrypoint:

```solidity
uint256 gasBefore = gasleft();
(bool ok, bytes memory result) = address(vault).call(data);
uint256 gasAfter = gasleft();
```

Each successful operation emits one line:

```text
VAULT_DEMO_OP_GAS|label=<nonempty-semantic-label>|before=<integer>|after=<integer>|gas=<integer>
```

The final logs were parsed with:

```text
VAULT_DEMO_OP_GAS\|label=([^|\s]+)\|before=(\d+)\|after=(\d+)\|gas=(\d+)
```

For each artifact independently, the parser must derive labels from actual output, require nonempty unique labels, and check `before > after` and `gas == before - after`. The observed 13 labels are not a historical target count. Normal and `--gas-report` artifacts remain separate; their values are not mixed, averaged, substituted for transaction receipt gas, or extrapolated to another chain.

## Added Forge identities

All 255 baseline identities were preserved. The final suite has 258 unique successful identities, with exactly these three additions and no removals:

```text
test/integration/VaultDemoGas.t.sol:VaultDemoGasTest::test_k0CanonicalDepositAndExitGas()
test/integration/VaultDemoGas.t.sol:VaultDemoGasTest::test_k1ClaimsAndOwnerRemovalSyncGas()
test/integration/VaultDemoGas.t.sol:VaultDemoGasTest::test_k5PartialAndOwnerRemovalFullGas()
```

Coverage includes the exact K0 cross-flow vector, non-divisible and post-partial deposits, comparator quarantine and retirement, real K1/K5 positions and two-token fees, claims/obligations, owner removal, K0 cash synchronization, and last-holder recovery exits.

## Operation gas values

`before` and `after` are the literal `gasleft()` samples. `gas` is their computed difference. Normal and gas-report columns are independent executions.

| Label | Normal before | Normal after | Normal gas | Gas-report before | Gas-report after | Gas-report gas |
|---|---:|---:|---:|---:|---:|---:|
| `k0_inception_deposit` | 1073716135 | 1073068205 | 647930 | 1073716135 | 1073048397 | 667738 |
| `k0_later_non_divisible_deposit` | 1073059876 | 1072967160 | 92716 | 1073037568 | 1072811744 | 225824 |
| `k0_exact_partial_exit` | 1072944169 | 1072604476 | 339693 | 1072748753 | 1072295624 | 453129 |
| `k0_post_exact_partial_deposit` | 1072595383 | 1072542428 | 52955 | 1072281531 | 1072089868 | 191663 |
| `k0_quarantine_exit` | 1072523149 | 1072258953 | 264196 | 1072026589 | 1071615745 | 410844 |
| `k0_full_exit` | 1072235689 | 1071336298 | 899391 | 1071548481 | 1070541242 | 1007239 |
| `k1_inception_deposit` | 1073716392 | 1073068487 | 647905 | 1073716392 | 1073048463 | 667929 |
| `k1_partial_claims_obligations_exit` | 1069494747 | 1068957753 | 536994 | 1068499869 | 1067789599 | 710270 |
| `k1_owner_removal_k0_sync_exit` | 1068226508 | 1067991513 | 234995 | 1066762813 | 1066385778 | 377035 |
| `k1_owner_removal_k0_full_exit` | 1067962795 | 1067392880 | 569915 | 1066273560 | 1065596405 | 677155 |
| `k5_inception_deposit` | 1073716169 | 1073068264 | 647905 | 1073716169 | 1073048240 | 667929 |
| `k5_partial_exit` | 1062596498 | 1061737677 | 858821 | 1061731440 | 1060632571 | 1098869 |
| `k5_owner_removal_k0_full_exit` | 1060779975 | 1060209999 | 569976 | 1059323729 | 1058646513 | 677216 |

## Final commands and results

All Forge commands ran separately from `/Users/aaryanguglani/Projects/ensemble-lp/protocol`. Toolchain: Forge `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; Solc `0.8.26`. Final verification timestamp: `2026-12-01T04:12:58Z`.

| Gate | Exact command | Result |
|---|---|---|
| Baseline Forge JSON | `forge test --json --offline > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-baseline-forge.json` | Exit 0; 255 Success, 0 failed/skipped, 255 unique identities |
| Focused normal | `forge test --match-contract VaultDemoGasTest -vv --offline > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-normal-final.log 2>&1` | Exit 0; 3 passed, 0 failed/skipped; 13 parsed labels |
| Focused gas report | `forge test --match-contract VaultDemoGasTest -vv --gas-report --offline > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-report-final.log 2>&1` | Exit 0; 3 passed, 0 failed/skipped; same 13 labels, independent values |
| Full Forge JSON | `forge test --json --offline > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-full-forge-final.json` | Exit 0; 258 Success, 0 failed/skipped, 258 unique identities |
| Formatting | `forge fmt --check > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-fmt-final.log 2>&1` | Exit 0; empty log |
| Forced build and sizes | `forge build --force --sizes --offline > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-sizes-final.log 2>&1` | Exit 0; 126 files compiled with Solc 0.8.26; required sizes unchanged |
| Label mutation control | `forge test --match-contract VaultDemoGasTest --match-test test_k0CanonicalDepositAndExitGas -vv --offline > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-label-mutation.log 2>&1` | Exit 0; parser found mutant label and confirmed original label absent |

The forced build retains existing compiler/lint output elsewhere in the repository. It contains no warning or lint diagnostic for `VaultDemoGas.t.sol`.

### Runtime sizes

| Production contract | Required runtime bytes | Observed runtime bytes | EIP-170 margin |
|---|---:|---:|---:|
| EnsembleHook | 24318 | 24318 | 258 |
| EnsembleRouter | 24095 | 24095 | 481 |
| EnsembleVault | 24064 | 24064 | 512 |

## Test-strengthening and mutation record

The instrumentation exercises behavior already present in the frozen production contracts. After fixing an initial test-only compile error caused by using Solidity's reserved keyword `partial` as an identifier, the first successful behavioral run passed all three tests. No production failure or production code change was expected or introduced.

A bounded final-source label sensitivity control changed only `k0_inception_deposit` to `k0_inception_deposit_LABEL_MUTANT`. The mutation log contained six parsed K0 records; the parser confirmed the mutant label present and the original label absent. The exact original bytes were then restored and verified as SHA-256 `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d`. Final normal, gas-report, full-suite, formatting, and size evidence therefore refers to the same restored final test hash. No production mutation was performed.

## Log paths and SHA-256

| Artifact | Path | SHA-256 |
|---|---|---|
| Baseline Forge JSON | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-baseline-forge.json` | `2efd5f32696992d0264a7fe805883789c5267e37e5cad6ad0042003b99ccfa57` |
| Final normal log | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-normal-final.log` | `3282343681089eada9a360cb4368ac942f333620d22c1b73cef059b6bfe27817` |
| Final gas-report log | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-report-final.log` | `a8fdc8b3de86ae98db19d0763109a6d7b5846dbe8fb6b97e9612ccdbe019b8d7` |
| Final full Forge JSON | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-full-forge-final.json` | `62351d0b79226552645ca0df3261dc47007df933e8eebe539902abd5a96b701a` |
| Final formatting log | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-fmt-final.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Final forced-size log | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-sizes-final.log` | `751e20e64be1c087138b75868a86553eb7a83f6300336d688dc6f75e67209edf` |
| Label mutation log | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-label-mutation.log` | `dcd71d3862cc40f6ae52501ab404417ebfab2abe7579e8d8a49b0090afe6187f` |
| Source/test hash manifest | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-source-hashes-final.json` | `11fa4874bbd1552b43ea125cfb36f814c83faeeb313338a39ae54502df705995` |
| Machine-readable verification summary | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-vault-demo-gas-verification-summary.json` | `cad4c2dbf8787c66a202f1386138e346b3eb4dc94b6dc711f01bd3ba3fc17c9d` |

## Source and test hashes

The hash manifest covers every production Solidity source and the relevant fixtures, inherited test base, existing gas/cross-flow tests, script, configuration, and new test. Additionally, all 32 `protocol/src` and `protocol/test` entries in `verification/HOOK-5B-REVIEW-MANIFEST-03.json` were recomputed and matched exactly.

### Production sources

| File | SHA-256 |
|---|---|
| `protocol/src/EnsembleEpochController.sol` | `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de` |
| `protocol/src/EnsembleHook.sol` | `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc` |
| `protocol/src/EnsembleRouter.sol` | `e6d61cd26978810fd18e1b98c0b9e0cca5fa0391b75c4a200aeba700b4aee247` |
| `protocol/src/EnsembleScoring.sol` | `805d230393858e0dc2311e6f595ee7bed493d432da67908e879fbcd181fc492c` |
| `protocol/src/EnsembleVault.sol` | `f2d35e1c03e9a10e281464fee00faa291826dce6bbc7b0b953fe404a36c02585` |
| `protocol/src/libraries/AllocationMath.sol` | `2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7` |
| `protocol/src/libraries/CommitReveal.sol` | `b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2` |
| `protocol/src/libraries/DirectExitComparatorMath.sol` | `27c598b32f2ff36221494cd137526bb1168273c24f16877a8b72cc6c0523331b` |
| `protocol/src/libraries/DirectExitEvidence.sol` | `d3914ed4bf99c1583a54bf51eda661d317db59a89a31386c7ae7024c29f83237` |
| `protocol/src/libraries/DirectExitExecution.sol` | `4930cc6ca8b5ff3f96c0fe88da9f68921f0bdb4a731e6e74f3e37855f22c82ff` |
| `protocol/src/libraries/DirectExitLegacy.sol` | `102dae1a780d32b39fec0eb22cb572f7467f7966281e0822e90e5f04e78623d9` |
| `protocol/src/libraries/DirectPositionRegistry.sol` | `454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525` |
| `protocol/src/libraries/FixedPointScoring.sol` | `f15b9e9cf63a218d5fef12e9086f04501017b6e75a3de40061b79b39d85d911f` |
| `protocol/src/libraries/ForecastValidation.sol` | `3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce` |
| `protocol/src/libraries/Inventory.sol` | `32354d8866ce83be361ee09e2cc257871402ac4ac3a78bd445770c9522c73e07` |
| `protocol/src/libraries/OccupancyMath.sol` | `787875f6fc969498171c094e22e1e108ad8aace03dc416238a28db4845cdbaa6` |
| `protocol/src/libraries/ReturnAccounting.sol` | `4db7149cfb6d5b8b244069bf45c633b2c72cd3edc0fcc7de44d3c73f8ecf9580` |
| `protocol/src/types/AllocationExecutionTypes.sol` | `747dd87afb504826c630baa592581169d76e42f1d618d3c328df99b5b265a1b3` |
| `protocol/src/types/DirectExitTypes.sol` | `55fa7c0a73c4b4cb9a7bca35338cbb80c5d9cafd90af05a4fb95f09b270d1dec` |
| `protocol/src/types/EnsembleTypes.sol` | `f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2` |
| `protocol/src/types/VaultTypes.sol` | `4cf8b1b201ac3d6d4901944dbac1f48b1786a3bbe2f4c74acc65aa5007bf48c3` |

### Test, script, and configuration surface

| File | SHA-256 |
|---|---|
| `protocol/foundry.toml` | `75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39` |
| `protocol/script/VaultDemo.s.sol` | `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae` |
| `protocol/test/fixtures/DirectExitAdversaries.sol` | `04293032c06d184df554413b315e3c135b375a2718b0ce4619af0a1793b7edff` |
| `protocol/test/integration/V4HarnessBase.t.sol` | `96ee83ed6a7908c1b04b041e29fe53318d7111ad40a60b9d2eb9d5f5635d055b` |
| `protocol/test/integration/DirectExitLifecycle.t.sol` | `e5bf73cc4560b8046863f6f6e3e7698a74b7699ccc364fb65436b4e5025b854a` |
| `protocol/test/integration/DirectExitCrossFlow.t.sol` | `087a61b3ce945d354e3f24a21fa07e0e99984e96afcabef2216227a355537d88` |
| `protocol/test/integration/DirectExitGas.t.sol` | `2c4fa4008c8ccc55cda5ab4107ba6e64fda8c8c8a2f50d422a7169f4b1329bd8` |
| `protocol/test/integration/DirectExitGasMatrix.t.sol` | `58f10cb2ab7faed1111ed7a03c1e3555d8f09a04175d4dd4ada62e40f2af6b76` |
| `protocol/test/integration/VaultDemoGas.t.sol` | `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d` |

## Remaining work

The coordinator still must integrate these artifacts with the repaired design and runner, derive label expectations from actual output rather than this observed count, and obtain the required independent reviews and integrated run/replay evidence. This receipt does not claim integrated Vault demo acceptance.
