# HOOK-6 integrated Vault/direct-exit demo independent specification re-review 02

## Verdict: PASS — 0 CRITICAL, 0 IMPORTANT, 0 MINOR

The repaired verifier closes prior IMPORTANT-01 and MINOR-01. The exact coordinated Router immutable attack now fails offline `verify` and fails `replay` during `PRE_OWNED_CHAIN`; all 115 immutable spans have independently reconstructed identities; current-rebuild normalization is limited to the three permitted compiler-output fields; and the complete mutation matrix was rerun successfully from owned scratch.

This PASS is limited to the local integrated-demo specification. Quality/security review remains gated. It is not production security, oracle authenticity, economic performance, target-chain gas, testnet/mainnet deployment, publication, or submission approval.

## Reviewed basis and integrity

| Input/control | Verified result |
|---|---|
| Review manifest 02 | SHA-256 `cf279421be4705096499f31d63ac268bd51790368c2a5bcb9a8ec21fb3984c3c`; **89/89** files matched before and after all gates |
| Prior FAIL report | SHA-256 `cf4a93aac6f160daebbf791a63c17ce46180294cce308a8bfb5946a3032fca2b`; matched |
| Verifier repair 01 | SHA-256 `86e6c194a5bf508dca895240ae095ec8bc6c552525f77d02c71055ec772c4f35`; matched |
| Binding design | SHA-256 `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c`; unchanged |
| Design review 03 | SHA-256 `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`; unchanged |
| Accepted production manifest 03 | SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** files matched before and after |
| Core-demo controls | **4/4** actual hashes matched the accepted hashes before and after |

No canonical `demo/vault` evidence, artifact, log, production source, test, design, or prior review was edited. Replay, mutations, and probes used only the owned review scratch directory.

## IMPORTANT-01 is closed

### Independent immutable derivation is now enforced

`tools/vault_demo/local_vault_demo.py` now authenticates each linked creation input and ABI constructor encoding at lines 2023–2030 before runtime binding. `derive_immutable_bindings` at lines 320–408 derives expectations from those authenticated constructor arguments, fixed chain/pool/deployment identity, or the library's own deployment address. It does not accept a runtime value as its own expectation. `bind_immutable_spans` at lines 411–426 checks every actual value/hash against that independent expectation, and lines 2073–2078 apply the check to deployment and final runtime records.

An independent scratch audit, without importing the runner for its derivations, decoded all 16 constructor ABI tails, checked their raw creation-transaction relationship, recomputed Keccak PoolId and Solmate EIP-712 domain separators, and compared every declared span's deployment/final bytes, values, and hashes:

| Runtime/class | Independent source | Spans |
|---|---|---:|
| DirectExitExecution, DirectExitLegacy, DirectExitEvidenceLib | Own library deployment address | 1 each |
| PoolManager | Own deployment address / `NoDelegateCall.original` | 1 |
| TokenA, TokenB | Constructor decimals, fixed chain ID 31337, independently computed ERC20 domain separator | 3 each |
| EnsembleRouter | Authenticated `manager_` and `owner_` | 17 |
| EnsembleHook | Owner, independently computed fixed PoolId, router, manager, scoring | 43 |
| LocalSwapRouter | Authenticated manager | 4 |
| EnsembleVault | Quote decimals, fixed chain ID, independently computed share domain separator, router/Hook, fixed Hook PoolId, Hook currencies, token/quote decimals | 41 |
| ForecastValidation, FiveRangeAllocationExecution, DirectExitComparatorMath, EnsembleScoring, LocalVaultClaimSource, LocalVaultStateReader | Exact empty immutable set | 0 |
| **Total** | **16 runtimes** | **115** |

Adding an unknown AST ID was rejected by the real deriver for **all 16 runtime classes**, including classes whose valid immutable set is empty. The retained 34-test suite's unknown-AST and coordinated-Router regressions also passed.

### Exact prior coordinated Router reproduction

The prior attack was reproduced against the repaired public entrypoints using Router AST `58498`, offset `448`, length `32`. The last byte of the PoolManager immutable was flipped in deployment and final runtime code, both raw `eth_getCode` readbacks, runtime/value/SHA-256 annotations, expected span copies, and actual binding evidence. Constructor arguments and creation input remained unchanged.

- `verify`: exit **1**, `ERROR: immutable binding value mismatch EnsembleRouter:58498:448`.
- `replay`: exit **1**, the same error, `PRE_OWNED_CHAIN`; no fresh evidence, replay report, or Anvil log was created.
- Mutant evidence SHA-256: `6be1cc65df160b237c1d33c06d45dd29b8935e9a538865050888faac240da9f8`.

The complete matrix also passed all **115** coordinated inside-byte cases and all **575** binding source/expected-value/expected-hash/actual-value/actual-hash cases.

## MINOR-01 is closed

`normalized_rebuild_artifact` at lines 429–436 removes only top-level `id`, `bytecode.sourceMap`, and `deployedBytecode.sourceMap`. `load_artifacts` still requires the captured artifact's exact whole-file SHA-256 at line 1891 before comparing the current rebuild semantically at lines 1895–1899.

The required order-independence check passed: immediately after the full `forge test --json --offline`, with no intervening forced build, original offline `verify` exited **0**. This is the sequence that previously failed on ForecastValidation's compiler-assigned ID/source indices.

Actual negative controls passed for creation/runtime bytecode, links, immutable references, ABI, `metadata`, `rawMetadata`, `methodIdentifiers`, and unrelated top-level drift. The full public-entrypoint matrix reran **128 = 16 artifacts × 8 fields** honestly whole-hash-rebound rebuild mutants; every one reached and failed `current artifact semantic mismatch <name>`. Separate captured-hash mutations remained rejected at captured-hash authentication. The compiler-ID/source-map-only acceptance test and captured-hash rejection test passed in the 34-test suite.

## Execution and replay gates

| Gate | Actual independent result |
|---|---|
| Full Forge JSON | Exit 0; **288 unique identities, 288 Success**, zero failures/skips/reasons/duplicates; exact manifest order and set = 255 accepted + 3 gas + 30 negative |
| Vault-demo Python | **34/34 passed**, zero skips |
| Helper Python | **77/77 passed**, zero skips |
| Core-demo Python | **17/17 passed**, zero skips |
| `forge fmt --check` | Exit 0 |
| Forced offline sizes build | Exit 0; 128 files, Solc 0.8.26; existing warnings remain |
| Runtime sizes | Hook **24,318**, Router **24,095**, Vault **24,064** bytes |
| Original offline verification | Exit 0 before replay and again after all mutation gates |
| Fresh replay to owned scratch | Exit 0; `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false` |
| Fresh offline verification | Exit 0 immediately after replay and again after all mutation gates |
| Owned cleanup | Process group reaped, listener gone, log closed; final process inspection found zero Anvil/runner processes |

Original evidence SHA-256 remained `7de53cfd89ec76145252dce8b410dea8af1e81d4e9e337a724fd128150622860`. The new scratch fresh evidence SHA-256 was `30d3e6f25db4aae1d6dbde69e9d729faefd7b365a8c3119cdacad1468fbb2953`.

A separate raw projection comparison, not the runner's replay verdict, confirmed exact original/fresh equality for all **75 transactions, 75 receipts, 165 logs, 791 readbacks, 16 runtimes, 16 deployments, six libraries, nine library edges, genesis, and all 84 sequential blocks**. Only JSON-RPC request IDs were normalized. The replay's 26 operation-gas and 36 negative records also matched semantically; only the documented wall-clock-bearing raw Forge log hashes differed.

## Complete mutation rerun and new coordinated probes

The canonical report was parsed directly, then the full driver was rerun from an owned scratch copy with `--jobs 64`. The rerun report had the same SHA-256 as the canonical report: `577fa7896fb3f69145e5ff1898cbe5656992ac5646f6faa63d9323eff1eee4b4`.

- **13,474 generated = 13,474 executed**, **147 categories**, **0 skipped**, all cases passed.
- **13,472 PRE_OWNED_CHAIN** rejections and **2 POST_OWNED_CHAIN** comparisons.
- Case names, order, and categories exactly matched the canonical generator; all names were unique.
- The unchanged benign control passed both public entrypoints.
- The chain-coherent control passed offline internal consistency, then failed fresh replay at `receipts[18].raw.logs[0].data`.
- Both owned-chain controls recorded process-group reaping, listener removal, and log closure; `scratchCleanup=true` and the scratch mutation directory was absent.

Four additional coordinated probes, distinct from the retained single-span/single-contract cases, all failed `verify` and `replay` in `PRE_OWNED_CHAIN` with no owned-chain startup:

| New probe | Coordinated mutation | Rejection |
|---|---|---|
| Router manager/owner cross-swap | Swapped the independent values across all 17 Router manager/owner spans in both phases and both raw readbacks, with values/hashes/actual bindings coordinated | `immutable binding value mismatch EnsembleRouter:58498:448` |
| Hook/Vault fixed-PoolId mutation | Changed all Hook `54533` and Vault `60637` spans plus both phases/readbacks/annotations; constructors unchanged | `immutable binding value mismatch EnsembleHook:54533:1372` |
| Alternate-chain token identity | Changed both tokens' chain-ID spans to 31338 and recomputed both domain separators for 31338, coordinating both phases/readbacks/annotations while evidence chain/constructors stayed unchanged | `immutable binding value mismatch TokenA:42288:2275` |
| Token/Vault decimal mutation | Changed both token decimals and both Vault token-decimal immutables to 6, coordinating both phases/readbacks/annotations while constructors stayed unchanged | `immutable binding value mismatch TokenA:42274:1507` |

## Final decision and boundary

**PASS.** No CRITICAL, IMPORTANT, or MINOR specification gap remains in the repaired integrated demo basis reviewed here. The sole new repository artifact is this report. All owned scratch was removed after final hash and process checks. No Git operation, external RPC, credential use, testnet/mainnet action, publication, or submission occurred. Production/oracle/economic/target-chain claims remain outside scope, and quality/security review is still required before any later deployment or submission decision.
