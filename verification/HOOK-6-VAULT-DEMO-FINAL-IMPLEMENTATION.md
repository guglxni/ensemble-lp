# HOOK-6 Vault demo final implementation receipt

## Outcome and acceptance boundary

The integrated demo now executes the frozen Forge `gasleft()` suite in normal and `--gas-report` modes and executes 30 separate production-path negative Forge lanes. Original run, offline verification, fresh replay, fresh verification, the complete mutation driver, Python suites, full Forge JSON, formatting, forced sizes, source bindings, and cleanup are green.

Generated evidence is **`canonical=true`** with **`acceptance=IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`**. This is implementation evidence, not acceptance. Fresh independent specification review and then quality/security review remain required.

Binding design SHA-256: `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c`. PASS design review 03 SHA-256: `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`. Verification timestamp: `2026-12-01T09:35:14Z`.

No production source, existing test, frozen gas test, core-demo source/evidence, design, or prior review was edited. No root Git, external RPC, credentials, testnet/mainnet action, publication, or submission was used.

## A. Forge operation gas integration

From `protocol/`, the runner executes both commands independently with `--offline`:

```text
forge test --match-contract VaultDemoGasTest -vv --offline
forge test --match-contract VaultDemoGasTest -vv --gas-report --offline
```

Each run has three passing tests and 13 actual `VAULT_DEMO_OP_GAS` records. Evidence contains 26 records total. Labels are derived from output, unique per mode, and every record binds mode, exact test identity, frozen test source/hash, raw log path/hash, and semantic log hash. The validator requires `before > after` and `gas == before - after`. `operationGas` means only these Forge `gasleft()` measurements; receipt `gasUsed` remains separate transaction diagnostics. No `eth_estimateGas` substitution remains.

| Label | Normal before | Normal after | Normal gas | Report before | Report after | Report gas |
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

The observed count is not a target. Fresh replay reruns both modes and compares parsed records and semantic hashes. Raw Forge log hashes are authenticated during preflight; only wall-clock-bearing raw log hashes are normalized for deterministic replay comparison.

## B. Separate fresh-EVM negative lanes

From `protocol/`, the runner captures separate text and JSON artifacts:

```text
forge test --match-contract VaultDemoNegativeTest -vv --offline
forge test --match-contract VaultDemoNegativeTest --json --offline
```

All 30 tests are `Success`. They inherit the real `DirectExitTestBase` and use the real Vault, Router, Hook, PoolManager, and existing adversaries where applicable. There is no test Vault, storage injection, or direct settlement. Each record binds exact calldata and its keccak hash, full expected revert bytes/selector, exact test identity, and pre/post state hashes. Every lane asserts no partial mutation. Claim failures and late donation execute valid recovery controls. The reentrant fixture captures state hashes immediately around the nested call, asserts their equality and `ReentrantCall`, then proves the outer valid exit succeeds.

| Label | Exact Forge identity | Selector | Calldata keccak-256 | Reason | Recovery |
|---|---|---|---|---|---|
| `direct_library_call` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_directLibraryCallRevertsAtomically()` | `0x373fec64` | `0xc2ed48f980c3468b5c1d84c0bb0ab7cac40aa31a2b793c1a475d6a137534172e` | `InvalidExecutionContext` | `not_applicable` |
| `forged_callback` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_forgedCallbackRevertsAtomically()` | `0xd22434fd` | `0x378de8cd072f9f08ab53c159988cd1294c3a657981384dd517c28d3769e89528` | `UnauthorizedManager` | `not_applicable` |
| `future_mark` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_futureMarkRejectsDepositAtomically()` | `0x505f0766` | `0xd9c51a4fba19a0b5e90bf8b235f746bcf96edfa6362b0d0073fa0fa17c417432` | `FutureMark` | `not_applicable` |
| `incompatible_mark` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_incompatibleMarkRejectsDepositAtomically()` | `0x17b41e76` | `0xe19f08cd0d2d9d1997ac992c8e399f0ebf52b1e1a683fbfa6f21d31068bab3d8` | `QuoteDecimalsMismatch` | `not_applicable` |
| `late_donation_full_exit` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_lateDonationFullExitRevertsThenValidRecovery()` | `0x746f6cdf` | `0xbf0422b75687940ed548cc99d20ce12cea8c4b8c55d0113ecd99d6c1d5a30e5c` | `FullExitResidual` | `valid_exact_claim_full_exit` |
| `min_out` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_minOutRejectsExitAtomically()` | `0x81efc143` | `0xf793eb283985d261235083e4713b76c0971ee91bb33711a8f076d35a32bd18df` | `MinOutNotMet` | `not_applicable` |
| `min_shares` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_minSharesRejectsDepositAtomically()` | `0xec7ce951` | `0x03963a119a1f4c41090166c327536fe414ea967d5bc285a798c019e2c86008c9` | `MinSharesNotMet` | `not_applicable` |
| `overpaying_claim` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_overpayingClaimRevertsThenValidRetry()` | `0x827768e8` | `0xbd420c489109d25dd22b222317ffc389a92beb890f20fa3d3333c000d256fd55` | `ClaimMismatch` | `valid_exact_claim_retry` |
| `position_omission` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_positionOmissionRejectsExitAtomically()` | `0x090d67e7` | `0xa265f4080e67db83f80e4938392053dfd41450ea326582c10fcc80b3567645c6` | `LiveInventoryOmitted` | `not_applicable` |
| `position_order` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_positionOrderRejectsExitAtomically()` | `0xc69bb3cf` | `0xedc1cbddc3de3c8d076a7d723808f34be2097db92efecefb69545a1eb0816ce1` | `PositionOrderMismatch` | `not_applicable` |
| `reentrant_claim` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_reentrantClaimNestedExitRevertsAndOuterControlSucceeds()` | `0x37ed32e8` | `0x0cc49cd5455e56309db40bd1eb822701749106fa65ba22b07fcc35c7eb0b6eb3` | `ReentrantCall` | `outer_control_success` |
| `replayed_claim_id` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_replayedClaimIdRejectsConfigurationAtomically()` | `0xb8e1234f` | `0xd0b4ce53ea316d569be53a4d43bfef61368ebc7b00effa75672eedc10dfd262e` | `ClaimAlreadyConsumed` | `not_applicable` |
| `replayed_obligation_id` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_replayedObligationIdRejectsConfigurationAtomically()` | `0xa4e38a70` | `0xd687747755e39123a8691ef670f74de02ab3a70cb5234f52ae8ebfb4df63bca2` | `ObligationAlreadyConsumed` | `not_applicable` |
| `reverting_claim` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_revertingClaimRevertsThenValidRetry()` | `0x08c379a0` | `0x4be1ad8274a2e0cb277d53efb6d89fe6b30f9b3eff9a110a34f4251e50839302` | `Error(string):claim reverted` | `valid_exact_claim_retry` |
| `short_claim` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_shortClaimRevertsThenValidRetry()` | `0x827768e8` | `0x5f3cb80c1b4fb474945ff6c26e3f9e3c1ae0cff1aee6e1f96bf5af53cc6c78bc` | `ClaimMismatch` | `valid_exact_claim_retry` |
| `stale_mark` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_staleMarkRejectsDepositAtomically()` | `0xabacdeb5` | `0xc237ca92d64d42e803a15048788e81ab1353059fc49d91854e7c6efa537ae97f` | `StaleMark` | `not_applicable` |
| `unauthorized_owner_removal` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_unauthorizedOwnerRemovalRevertsAtomically()` | `0xde271cf5` | `0x556ef04dd296b6ae2d1844f156dca0d0ac2afbd90937bb275df6bb8ffd15568f` | `UnauthorizedOwner` | `not_applicable` |
| `unauthorized_support_configuration` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_unauthorizedSupportConfigurationRevertsAtomically()` | `0xde271cf5` | `0xc20c53793f615d943f3fcba23c3c391b5874b0e739696f129df59b1ea1bb3455` | `UnauthorizedOwner` | `not_applicable` |
| `uncovered_obligation` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_uncoveredObligationRevertsAtomically()` | `0xe2d312dc` | `0xc276a5b7dc6f0f7c19b7fb7708fec58b3ab44f6368bdc13171e06c9aa6851543` | `ObligationsExceedNetCash` | `not_applicable` |
| `unrecorded_router_cash_deposit` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_unrecordedRouterCashRejectsDepositAtomically()` | `0x2e2f06ec` | `0xa518da90f21dda19fd27f1eaa5e2298357a21598a0a2203658697edd8fcd0175` | `UnsupportedInventory` | `not_applicable` |
| `wrong_epoch` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongEpochRejectsExitAtomically()` | `0x68920514` | `0xa265f4080e67db83f80e4938392053dfd41450ea326582c10fcc80b3567645c6` | `ExitRequestMismatch` | `not_applicable` |
| `wrong_inventory_hash` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongInventoryHashRejectsExitAtomically()` | `0x68920514` | `0xaa8df80601f32835e2d6a7cf4f74d8548f39e4ef64edc2cfccdb1b882b3e73ba` | `ExitRequestMismatch` | `not_applicable` |
| `wrong_nonce` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongNonceRejectsExitAtomically()` | `0x83d41e04` | `0x0e488b43c8ca4d94b1378253e229b520fe5eeddb3d9c05d1e71b135809eb5b26` | `ExitNonceMismatch` | `not_applicable` |
| `wrong_router_identity` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongRouterIdentityRevertsAtomically()` | `0xcd67e541` | `0x6d2b969f24e29bdf45cfa552f573665c5b4fcd4fc6b525e1fed1319eb7ce436b` | `HookMismatch` | `not_applicable` |
| `wrong_supply` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongSupplyRejectsExitAtomically()` | `0x68920514` | `0x32025cfdf477a9a1644060688f6ee38ee4b08e65176b17772a50bcf71e6b4106` | `ExitRequestMismatch` | `not_applicable` |
| `wrong_support_hash` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongSupportHashRejectsExitAtomically()` | `0x68920514` | `0x03f9e59eb9a5a1b76124c40990604801368836b7702bed5da97492e8da92e10d` | `ExitRequestMismatch` | `not_applicable` |
| `wrong_token_claim` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongTokenClaimRevertsThenValidRetry()` | `0x827768e8` | `0x72c930cbc8800869fb7fb17b7d2448b57a1a648714bcf0405915118e8e938ffc` | `ClaimMismatch` | `valid_exact_claim_retry` |
| `wrong_vault_identity` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_wrongVaultIdentityRevertsAtomically()` | `0xc732d643` | `0x7225a0062c52e650bde9fceeb7034e385a3b7ba2822db9d0501c295573f1480d` | `UnauthorizedVault` | `not_applicable` |
| `zero_mark` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_zeroMarkRejectsDepositAtomically()` | `0x84848fe7` | `0x66c76031e8a07f8a486ffb508f3b7faa383b41b8b93782368b0285511a5e3b50` | `InvalidMark` | `not_applicable` |
| `zero_supply_uncleared_reinception` | `test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_zeroSupplyUnclearedReinceptionRevertsAtomically()` | `0x2e2f06ec` | `0xa518da90f21dda19fd27f1eaa5e2298357a21598a0a2203658697edd8fcd0175` | `UnsupportedInventory` | `not_applicable` |

These 30 records use `lane=forge-fresh-evm`, separately from the six `canonical-anvil` negatives. Evidence therefore has 36 negative results total.

First-pass record: initial harness development encountered compile/stack-depth and direct-library encoding errors; those were fixed in the new test/fixture only. The first complete behavioral run passed all 30 tests. A later test-strengthening change added nested pre/post state capture for reentrancy and passed RED/GREEN parser and Forge checks. No production mutation or production code change was performed.

## C. Real run, replay, and mutation gates

From the repository root:

```text
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault/replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 64
```

All exited 0. Original and fresh evidence each contain 37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, 16 runtimes, six libraries, 36 negatives, and 26 operation-gas records. Replay reports `status=success`, `semanticComparison=true`, `firstDifference=null`, and `externalRpcUsed=false`.

The complete evidence-derived mutation report contains **12,771 generated and executed cases in 141 categories, zero skipped, zero failed**. There are 12,769 pre-owned-chain rejections and two post-owned-chain comparisons. The unchanged control passes verify/replay; the chain-coherent raw+decoded control passes internal verification but fails fresh replay. Both record process-group reaping, listener removal, and log closure. New cases cover every gas label/mode/before/after/gas/log/hash/test identity and missing artifact, plus every negative category/calldata/hash/selector/state/recovery/control/log/test identity and missing artifact. `scratchCleanup=true`.

## Other final gates

```text
/usr/local/bin/python3 -m unittest tools.vault_demo.test_local_vault_demo -v
/usr/local/bin/python3 -m unittest discover -s tools/tests -v
/usr/local/bin/python3 -m unittest tools.demo.test_local_demo -v
```

Results: **26/26 vault-demo**, **77/77 helpers**, and **17/17 core-demo**, all `OK`.

From `protocol/`: `forge test --json --offline` exited 0 with **288 unique Success identities**, zero failures/skips: all 258 prior identities preserved plus exactly the 30 new negative identities, with zero removals. `forge fmt --check` exited 0. `forge build --force --sizes --offline` exited 0 after compiling 128 files with Solc 0.8.26; existing unrelated warnings remain. Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes.

`production-hashes.json` rechecks **47/47** accepted production files. `core-demo-hashes.json` rechecks all four core-demo source/evidence files against review manifest 03 with no mismatch. Final offline verification of both evidence files passed after all tests. Mutation scratch is absent and final process checks found zero Anvil/runner processes.

Toolchain: Forge/Anvil `1.5.0-stable` (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Python `3.12.6`.

## Source hashes

| File | SHA-256 |
|---|---|
| `protocol/test/fixtures/VaultDemoNegativeAdversaries.sol` | `58e3e058a4ef91dbadaae6f9eafa2106d1851ccd5bca9f7e8b514b49e6f7a8ca` |
| `protocol/test/integration/VaultDemoGas.t.sol` | `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d` |
| `protocol/test/integration/VaultDemoNegative.t.sol` | `590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f` |
| `tools/vault_demo/README.txt` | `06029e4cc1f697498f782800fe9ca8ce36c26c04a4ea19c584a1d9c430c95ceb` |
| `tools/vault_demo/local_vault_demo.py` | `b3c8117458a04cc92fccf099e6f3df0f07099e15fecd9d16f1819cd1e98720b1` |
| `tools/vault_demo/test_local_vault_demo.py` | `41010919126faa0bcc8774668450ec482a83518409e04e82595926928369586c` |
| `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-03.md` | `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51` |
| `verification/HOOK-6-VAULT-DEMO-DESIGN.md` | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` |

## Evidence and execution hashes

| Artifact | SHA-256 |
|---|---|
| `demo/vault/core-demo-hashes.json` | `06dfeb32d0ba4fd01ae645fa19d4fdbdb2aa0c0d8c69b468ee077a32682e67ab` |
| `demo/vault/evidence.json` | `74f1e37369bfbe3e040cb1bea8a6405c55f6e9c609cb44f9d4d62447dfb87867` |
| `demo/vault/final-fresh-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/final-replay.log` | `50a962e53c4c1660a8de1ca42de170a91789dc5f7d0b26e4e7331df0e3774391` |
| `demo/vault/final-run.log` | `8035e2baf80eac0c25d4878d1daddbc4ee3d93371c8874c9a0fe187433b143c7` |
| `demo/vault/final-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/fmt-final.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `demo/vault/forge-gas-normal.log` | `ae7c03762bf598de5c5fe5e6ec4540991d46b4367af50ad1983d0385a22a33ed` |
| `demo/vault/forge-gas-report.log` | `29935d3c9ef9ba1b5cfec3f21a20bfa6e205bbcb737f445ef2ba2878f6fecfa1` |
| `demo/vault/forge-negative.json` | `76bd44a8e77e753fc481981e76e9e0d5f65636b5092575cd60fed39091611694` |
| `demo/vault/forge-negative.log` | `81615bf8dfd64cb83fef0e50954718cc72cbcfa66fa7fe9f789d66abe502dc55` |
| `demo/vault/forge-sizes-final.log` | `532271c315c698468e20716907d902c5dfe111da9a6729b712fa6c19da49c9f6` |
| `demo/vault/full-forge-final.json` | `0a4a095a5423f016030d7e1c9a28781b8a96a81eef8cdb0b2c5b13e2d8907964` |
| `demo/vault/mutation-driver.stderr` | `228f7cf808ac60b72bca9c0d066606dd014fb36a8e8909ea0cabed4b0145aac4` |
| `demo/vault/mutation-driver.stdout` | `6b6bfdf92745a80d9a924877f0bc2cdc8d73991244fab1074d9d239b886159ee` |
| `demo/vault/mutation-report.json` | `58d1c92095245eb184df40ecd5e1df7632510183c0092845387545a1cb04146d` |
| `demo/vault/production-hashes.json` | `3d00c30bafa5dcae3b7236a7a4dac0efa535a7a4faf085f9176825a8a24ba7e3` |
| `demo/vault/replay/evidence.json` | `403f292b958baa0e856bd6b6c02021ad0cc3b5831ab564bcfd1462e9307d7a01` |
| `demo/vault/replay/forge-gas-normal.log` | `cd454c03ed8235fbdd5dc16a2c9155a1a2455ea5b231803042dc82ad154f86ac` |
| `demo/vault/replay/forge-gas-report.log` | `5b7a3ea46383e4b9fce13b1dfd5add5a896e0085c630519a617c18025279ca6a` |
| `demo/vault/replay/forge-negative.json` | `4481520288ee86e0a6a2f6e7aa087008bb488e9fb5dd6664f9557648da070478` |
| `demo/vault/replay/forge-negative.log` | `f0b3b5c8d19a92f0828172c590d9688f8885b52804ef589c779828c169a008d8` |
| `demo/vault/replay/replay-report.json` | `6c49615b00613ee9ce8bd3cb2681b8875fd9a1143a56dfe7f7b178cad5af46a1` |
| `demo/vault/vault-demo-tests.log` | `bb40206ed1e1812d099b39181c875512f7b7e3819c4c2d70d4c763df7b79d19b` |
| `demo/vault/python-helpers.log` | `2812c5bf3f84239d579f7379c3429fd1f74ffd25653267892921d46eb03e7f48` |
| `demo/vault/core-demo-tests.log` | `69b7e98a26a800df79b72242a72e041ccd2f95011694fc6491b2a2b799b1444f` |
| `demo/vault/final-verification-summary.json` | `86ad09020a9a1b03ea92026f647d8cfdf8ef2c3b72760828c3b2cd197c37ebf5` |

## Residual scope

Fresh independent specification review and then quality/security review are still required. No independent acceptance, production security, economic/oracle-authenticity, target-chain gas, deployment, testnet/mainnet, publication, or submission claim is made. Local owner marks remain unauthenticated test inputs; canonical K1/K5 swaps remain non-crossed and active-position exact comparator closure is not claimed.
