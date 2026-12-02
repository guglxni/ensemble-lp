# HOOK-6 integrated Vault demo verifier repair 01

## Status: IMPLEMENTED_PENDING_INDEPENDENT_REVIEW

This repairs the two findings in `verification/HOOK-6-VAULT-DEMO-SPEC-REVIEW.md` (SHA-256 `cf4a93aac6f160daebbf791a63c17ce46180294cce308a8bfb5946a3032fca2b`). It is not self-acceptance. Fresh independent specification review is required, followed by quality/security review if the specification review passes.

The repair is limited to the owned Vault-demo runner/tests/README, regenerated `demo/vault/**` evidence, and this receipt. Production sources, all Solidity tests, the core demo, the binding design, and prior reviews were not edited. No Git, external RPC, credentials, testnet/mainnet action, publication, or submission occurred.

## IMPORTANT-01: independent immutable identity binding

`validate_preflight` now authenticates every deployment's linked creation input and ABI constructor encoding before deriving immutable expectations. `derive_immutable_bindings` independently computes every declared value from those authenticated arguments, fixed chain/pool/deployment identity, or the library's own deployment address. It never uses the runtime's existing value as its own expectation. `bind_immutable_spans` checks deployment/final actual bytes and hashes against those expectations; unknown, missing, extra, or unbound AST IDs fail closed.

Each runtime now records `immutableBindings`: AST ID, start, length, independent `sourceIdentity`, expected value/SHA-256, and actual value/SHA-256. The validator recomputes the complete list. The six runtimes with no declared immutables record an empty list.

All 115 declared spans are covered:

| Runtime | AST IDs and independent source | Spans |
|---|---|---:|
| DirectExitExecution, DirectExitLegacy, DirectExitEvidenceLib | `library_deploy_address`: own deployment address | 1 each |
| PoolManager | `43089`: own deployment address / `NoDelegateCall.original` | 1 |
| TokenA, TokenB | `42274`: constructor decimals; `42288`: fixed chain ID; `42290`: independently computed Solmate EIP-712 domain separator from constructor name, chain ID, and own address | 3 each |
| EnsembleRouter | `58498`: constructor `manager_`; `58500`: constructor `owner_` | 12 + 5 |
| EnsembleHook | `54531`: owner; `54533`: PoolId recomputed from authenticated PoolKey and Hook address; `54535`: router; `56374`: manager; `56377`: scoring | 8 + 18 + 11 + 4 + 2 |
| LocalSwapRouter | `52326`: constructor `manager_` | 4 |
| EnsembleVault | `42274/42288/42290`: quote decimals, chain ID, independently computed ERC20 domain separator; `60632/60635`: router/Hook; `60637`: fixed Hook PoolId; `60639/60641`: Hook token currencies; `60643/60645`: token constructor decimals; `60647`: quote decimals | 41 |
| ForecastValidation, FiveRangeAllocationExecution, DirectExitComparatorMath, EnsembleScoring, LocalVaultClaimSource, LocalVaultStateReader | no declared immutable references | 0 |

Every `immutable-inside-byte` mutation now changes the same declared span in deployment and final runtime code, both raw `eth_getCode` readbacks, runtime/value/hash annotations, expected spans, and actual binding evidence while leaving constructor input unchanged. All must fail both public entrypoints during `PRE_OWNED_CHAIN`. Five additional cases per span mutate binding source, expected value/hash, and actual value/hash.

## MINOR-01: narrow current-rebuild normalization

Captured artifact files still require their exact recorded whole-file SHA-256. Current rebuild comparison now normalizes away only:

- top-level `id`;
- `bytecode.sourceMap`;
- `deployedBytecode.sourceMap`.

Every other field must be semantically identical, including ABI, executable `object`, link references, immutable references, `metadata`, `rawMetadata`, `methodIdentifiers`, and all other top-level fields. Tests prove shifted compiler IDs/source maps are accepted; creation/runtime bytecode, links, immutables, ABI, metadata/raw metadata, method identifiers, and unrelated-field drift are rejected; captured-hash mutation remains rejected.

The matrix adds eight honestly whole-hash-rebound negative controls for each of 16 artifacts. These controls reach `current artifact semantic mismatch <name>` rather than stopping at captured-hash authentication or failing in the mutation harness.

## Exact RED reproduction

Old runner SHA-256: `b3c8117458a04cc92fccf099e6f3df0f07099e15fecd9d16f1819cd1e98720b1`.

The reviewer-coordinated Router mutation was independently rerun against that old runner: AST `58498`, offset `448`, length `32`, with deployment/final runtime bytes and both raw readbacks coordinated and constructor input unchanged. Mutant evidence SHA-256 was `69cef0551cb3c3dbc852ba657e9ed652b3a64ad8329e9a9b2cdd356d1f1f9839`.

- `verify`: exit **0**, `status=success`, `offlineOnly=true` — the defect.
- `replay`: exit **1**, `POST_OWNED_CHAIN`, `readbacks[9].decoded.sha256`; process-group reaping, listener removal, and log closure were all true.

Focused test-first RED command:

```text
python3 -m unittest tools.vault_demo.test_local_vault_demo.RuntimeIdentityTests tools.vault_demo.test_local_vault_demo.ArtifactRebuildTests -v
```

Result: 7 tests, **3 intended failures**, 0 errors: coordinated Router immutable acceptance, missing independent deriver/unknown-AST guard, and rejection of an ID/source-map-only rebuild. The negative drift and captured-hash controls already rejected.

Additional matrix RED showed missing binding cases, missing normalization cases, and uncoordinated raw readbacks. The first complete matrix attempt also exposed 16 rebuild-mutation harness errors. A focused regression then failed on `rebuild-immutable-references-DirectExitComparatorMath` before the harness fix and passed all 128 rebuild cases after it. An interrupted foreground attempt and a background attempt with the wrong Python interpreter were discarded; neither is evidence.

## GREEN execution and counts

Final focused runtime/artifact tests: **7/7 passed**. Final full gates:

| Gate | Actual result |
|---|---|
| `python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json` | Exit 0; 37 stages, 75 transactions/receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments/runtimes, six libraries |
| Original and fresh `verify` | Both exit 0 |
| `replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault/replay/evidence.json` | Exit 0; semantic comparison true, first difference null, external RPC false, cleanup all true |
| `/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 64` | Exit 0; **13,474 generated = 13,474 executed**, **147 categories**, zero skips, 13,472 pre-owned-chain rejections, two post-owned-chain comparisons, scratch cleanup true |
| `/usr/local/bin/python3 -m unittest tools.vault_demo.test_local_vault_demo -v` | **34/34 passed**, zero skips |
| `/usr/local/bin/python3 -m unittest discover -s tools/tests -v` | **77/77 passed**, zero skips |
| `/usr/local/bin/python3 -m unittest tools.demo.test_local_demo -v` | **17/17 passed**, zero skips |
| `forge test --json --offline` from `protocol/` | Exit 0; **288 unique identities, 288 Success**, exact manifest identity order, zero reasons/failures/skips |
| `forge fmt --check` from `protocol/` | Exit 0 |
| `forge build --force --sizes --offline` from `protocol/` | Exit 0; 128 files, Solc 0.8.26; existing warnings remain; Hook 24,318, Router 24,095, Vault 24,064 runtime bytes |
| Accepted production manifest | **47/47 hashes matched** |
| Core-demo controls | **4/4 hashes matched** |
| Cleanup | No Anvil process; no mutation or RED scratch remains |

Mutation count derivation: prior 12,771 + `(115 spans × 5 binding-field cases)` + `(16 artifacts × 8 rebuild-negative cases)` = **13,474**. The existing 115 inside-byte cases were strengthened rather than duplicated. The final report's baseline evidence hash equals the regenerated original evidence hash, and every generated name is unique and executed.

## Final hashes

- `tools/vault_demo/local_vault_demo.py`: `48d0e894b0fa0e1892facb7adcbf78f4a4d52e73f275aa2cddbaf16edacf3830`
- `tools/vault_demo/test_local_vault_demo.py`: `2eb1d1fdf1fc4453baa6e9e6e183b77a81daf13cffcd427493f20f46f82440d9`
- `tools/vault_demo/README.txt`: `ac8798574fb8d6f35d60f1b51731025b0055f8e240eeeae2ebb8c38aa42b93bb`
- `tools/vault_demo/abi_support.py` (unchanged): `0789385535e8e10cba36bd8c0fac0849af8630041c6003191cc09b1c75164278`
- `demo/vault/evidence.json`: `7de53cfd89ec76145252dce8b410dea8af1e81d4e9e337a724fd128150622860`
- `demo/vault/replay/evidence.json`: `29a5fd8a4fe5ae1adb6abf494b73a6072ca095531a454b41f875f5211fcea5ca`
- `demo/vault/mutation-report.json`: `577fa7896fb3f69145e5ff1898cbe5656992ac5646f6faa63d9323eff1eee4b4`
- `demo/vault/full-forge-final.json`: `234481a2fb9bf3b957991bd8c259bd689fa049be5792794f152f75e3a7e257d6`
- `demo/vault/final-verification-summary.json`: `81dbab632c961d14d1a92b08ecd8ebd5f5247a59af657a651ec70a545987be0c`
- Binding design (unchanged): `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c`
- Design review 03 (unchanged): `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`
- Prior specification review (unchanged): `cf4a93aac6f160daebbf791a63c17ce46180294cce308a8bfb5946a3032fca2b`

## Residual scope

`canonical=true` means only `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`. This is local owned-Anvil implementation evidence, not production security, oracle authenticity, economic performance, target-chain gas, testnet/mainnet deployment, publication, or submission approval. Fresh independent specification re-review of the repaired implementation and regenerated evidence is still required; no self-acceptance is claimed.
