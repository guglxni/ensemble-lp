# HOOK-6 integrated Vault/direct-exit demo independent specification review

## Verdict: FAIL — 0 CRITICAL, 1 IMPORTANT, 1 MINOR

The real execution, accounting, replay, gas, negative, and reported mutation gates are substantially green, but the implementation does not satisfy the binding immutable-identity and coordinated-mutation requirements. A new coordinated probe made offline `verify` accept an altered Router immutable/runtime payload without changing the constructor identity that must authenticate it. Fresh replay rejected the mutant, but that does not close the independently required offline gate.

This is a local demo specification review only. It is not production security, oracle, economic, target-chain, testnet/mainnet, publication, or submission approval. Quality/security review remains gated. No production/test/tools/docs source, canonical demo evidence, design, prior review, or other manifest file was edited.

## Finding IMPORTANT-01 — immutable values are reconstructed but not independently bound to constructor/deployment identity

**Binding requirements:** design §4.3 normative step 5 requires deployment/final immutable-span bytes to be identical **and independently bound** to constructor arguments, fixed pool/deployment identity, or the library's own deployment address. Design §9.1(3) carries that requirement into shared preflight. Design §10.3 requires raw-byte, recorded-value/hash, deployment/final, and coordinated runtime/immutable mutations to fail closed through both public entrypoints.

**Code basis:**

- `tools/vault_demo/local_vault_demo.py:232-280` masks every artifact-declared immutable span and accepts whatever value is present there.
- `tools/vault_demo/local_vault_demo.py:1891-1911` checks raw-readback agreement, reconstruction, recorded span equality, and deployment/final equality, but never compares those values with constructor arguments or another independent deployment identity.
- The generated `immutable-inside-byte` cases at `tools/vault_demo/local_vault_demo.py:3318-3328` alter the runtime record without coordinating the corresponding raw `eth_getCode` readback. They therefore fail earlier with `runtime raw result mismatch` and do not exercise the missing constructor/identity binding.

**Independent scratch reproduction:**

1. Selected Router's first immutable span, AST ID `58498`, offset `448`, length `32`. Its canonical value is the PoolManager address `0x0165878a594ca255338adfa4d48449f69242eb8f`, also present as constructor argument `manager_`.
2. Flipped one byte inside that declared span in both deployment and final runtime records **and both corresponding raw readbacks**.
3. Recomputed the raw response hashes, runtime code hashes, immutable value/hash annotations, expected code views, and expected immutable-span set so every self-consistency check could succeed. Left the creation input and constructor arguments unchanged.
4. Ran the real public commands against the scratch mutant:
   - `verify`: **exit 0**, `status=success`, `offlineOnly=true` — an impermissible offline acceptance.
   - `replay`: **exit 1**, `POST_OWNED_CHAIN`, rejecting at `readbacks[9].decoded.sha256`; process-group reaping, listener removal, and log closure were all true.
5. The unchanged benign control passed offline verification and complete fresh replay.

Fresh replay therefore authenticates the original chain, but shared offline preflight can accept a runtime that the recorded creation input/constructor identity could not produce. The canonical 12,771-case matrix and its successful independent rerun do not cover this coordinated case. This is an IMPORTANT specification gap in evidence validation, not a claim of a production contract exploit.

**Required direction for a later reviewed repair:** independently derive and check every immutable value against its constructor/fixed-deployment identity and add coordinated raw-readback/runtime/value mutations through both public entrypoints. No repair was made in this review.

## Finding MINOR-01 — whole-artifact verification is compilation-order-sensitive

The required full Forge run independently reproduced the artifact reproducibility problem reported by the coordinator:

- Before the run, all 88 manifest files matched.
- After `forge test --json --offline`, offline verification failed with `current artifact differs from captured artifact ForecastValidation`.
- Current `protocol/out/ForecastValidation.sol/ForecastValidation.json` had SHA-256 `85385aced7409408c297a969aa32c9961bc96eaa497f43f3e5f446fbee3581bb`, while the captured artifact retained `180895b9bdaa6211647ae89ac5b05e3f7c610a54b25796e061769ee709ce47b0`.
- Read-only recursive comparison found changes only in the compiler-assigned top-level `id` (`80` to `83`) and the two source maps' source indices. `object`, link references, immutable references, metadata, and raw metadata were unchanged.
- The required `forge build --force --sizes --offline` subsequently restored the exact captured SHA-256 `180895b9…`, and offline verification then exited 0. Fresh replay and the complete scratch mutation rerun also succeeded from that state.

Thus the failure is reproducible after the full test command, while the exact forced-build command restored reproducibility in this environment. Verification/mutation remains operationally dependent on compilation order even though executable bytecode and declared metadata are unchanged. This is recorded as a MINOR reproducibility limitation, not hidden by the final green commands and not the basis for the FAIL verdict.

## Verified execution and evidence gates

### Integrity and unchanged controls

| Control | Result |
|---|---|
| Review manifest | SHA-256 `89ac85ccc8684237b87ee9f98c7097febe9d1f7ff6881d1603231fa10b7ce4a2`; **88/88** files matched initially, after all tests, and after scratch cleanup |
| Binding design | SHA-256 `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c`; matched |
| Design review 03 | SHA-256 `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`; matched |
| Accepted production manifest 03 | SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** files matched before and after |
| Core-demo controls | **4/4** actual source/evidence hashes matched the recorded accepted hashes |
| Canonical paths | No canonical evidence/artifact was overwritten; replay, mutation, and adversarial outputs used owned scratch only |

### Forge, Python, formatting, and sizes

- `forge test --json --offline`: exit 0; **288 unique identities, 288 `Success`, zero failures, skips, reasons, duplicates, missing identities, or unexpected identities**. The set and order exactly matched the review manifest: 255 accepted identities + 3 gas identities + 30 negative identities.
- `VaultDemoGasTest` normal and `--gas-report`: each exit 0 with **3 passing tests and 13 valid `gasleft()` records**, for **26 records** total. Every value satisfied `before > after` and `gas == before - after`; labels/test identities matched across modes and canonical evidence.
- `VaultDemoNegativeTest` text and JSON runs: each exit 0 with **30 distinct `Success` identities and 30 semantic categories**. Text/JSON identities and canonical records matched.
- Python: **26/26 vault-demo**, **77/77 helpers**, and **17/17 core-demo** tests passed.
- `forge fmt --check`: exit 0.
- `forge build --force --sizes --offline`: exit 0; 128 files with Solc 0.8.26; existing warnings remained. Runtime sizes were exactly **Hook 24,318**, **Router 24,095**, and **Vault 24,064** bytes.

### Real production path and independent arithmetic

The evidence uses the real production `EnsembleVault.deposit`/`exit`, `EnsembleRouter`, `EnsembleHook`, and pinned PoolManager, with 37 stages, 16 deployments/runtimes, six explicit libraries, nine derived library edges, 75 transactions/receipts, 165 logs, 791 readbacks, and 84 sequential blocks. No Vault subclass, direct-library settlement, code etching, mocked core, or Python-invented payout was found.

An independent scratch decoder, not the implementation's receipt annotations, redecoded all successful historical calls, raw events, and transaction calldata from the captured ABIs. It also recomputed creation inputs, CREATE2 identity, library links, declared immutable masks, K0 equations, K1/K5 pinned TickMath/SqrtPriceMath/fee-growth arithmetic, core takes, token deltas, residual rows, and raw original/fresh projections.

| Gate | Independently verified result |
|---|---|
| K0 cross-flow | Exact inception, non-divisible deposit, exact partial, later deposit, quarantine, blocked deposits, retirement, and fresh-generation vectors matched; all six full-precision identities held |
| K1 swaps | Raw exact inputs `-1e15` then `-1e15` with directions `true` then `false`; ticks `-120 -> -140 -> -120`; no allocated-boundary crossing |
| K1 exit/removal | Same-parent/post raw reads matched; attributable/collected fees were `2,999,999,999,999` on **each** token; one residual leg and owner-removal arithmetic matched |
| K5 swaps | Raw exact inputs `-1e20` then `-1e20` with directions `true` then `false`; ticks `-120 -> -125 -> -120`; no allocated-range boundary crossing |
| K5 exit/removal | Five ordered same-parent/post leg read sets matched; attributable/collected fees were `299,999,999,999,999,999` on **each** token; residual rows and all five removal legs matched |
| Claims/obligations/recovery | Exact claim/obligation consumption and payment, owner-removal zero-minimum calldata, K0 cache synchronization, retained quarantine, last-holder settlement, retirement history, and generations 1–4 matched |
| Negatives | Six canonical Anvil negatives plus 30 separate fresh-EVM negatives were present and correctly bound |

### Offline verification and fresh replay

- Final original offline `verify`: exit 0.
- Fresh replay to owned scratch: exit 0; `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false`.
- Fresh scratch offline `verify`: exit 0.
- Fresh scratch evidence SHA-256: `8d99e199f2a7a6aec3e439284f6394c7195a8f76c0c261f14d4cf590c03f358c`.
- Independent raw projection equality held for both the canonical fresh evidence and the new scratch fresh evidence, including transactions, complete receipts/logs, every readback, runtimes, genesis, and all 84 blocks.
- Owned-process cleanup reported process-group reaping, listener removal, and log closure; final process inspection found zero Anvil processes.

### Mutation matrix and new adversarial probes

The canonical report was parsed directly, then the complete driver was rerun from an owned scratch evidence/artifact/log copy with `--jobs 64`. Both reports contained **12,771 generated and executed cases in 141 categories, zero skips, 12,769 pre-owned-chain rejections, and two post-owned-chain comparisons**. The rerun had unique case names, identical names/categories to the canonical generator, all cases passed, the unchanged control passed both entrypoints, the designated chain-coherent control passed offline but failed fresh replay, and scratch cleanup was true.

Six additional coordinated probes were then executed with a benign control:

| New probe | Offline `verify` | Fresh `replay` | Assessment |
|---|---:|---:|---|
| Rounding-invisible K1 oracle input, with raw/decoded/expected and stage hash coordinated | Exit 1, raw oracle digest mismatch | Exit 1, pre-owned-chain | Passed fail-closed check |
| Router immutable runtime + raw readbacks + values/hashes coordinated, constructor unchanged | **Exit 0** | Exit 1, post-owned-chain | **IMPORTANT-01** |
| Artifact/deployment/runtime/readback name relabeling | Exit 1, exact name-set mismatch | Exit 1, pre-owned-chain | Passed fail-closed check |
| Gas record + raw Forge log + semantic/raw hashes coordinated | Exit 0 | Exit 1 at `operationGas[0].before`, post-owned-chain | Fresh authentication caught it |
| Negative record + raw Forge log + semantic/raw hashes coordinated | Exit 0 | Exit 1 at `negativeResults[0].revertReason`, post-owned-chain | Fresh authentication caught it |
| Raw receipt `gasUsed` mutation with receipt hash coordinated | Exit 0 | Exit 1 at `receipts[0].raw.gasUsed`, post-owned-chain | Fresh authentication caught it |

The last three controls reconfirm that offline verification is internal-consistency checking, not chain authentication. IMPORTANT-01 is different: the design expressly requires an independent offline immutable/constructor binding, and that binding is absent.

## Cleanup and final decision

All owned scratch was removed. Post-cleanup hashing again matched **88/88 review files, 47/47 accepted production files, and 4/4 core-demo controls**. No Anvil process remained. No Git, external RPC, credentials, testnet/mainnet action, publication, or submission occurred.

**Final decision: FAIL.** The integrated demo must not be marked specification-accepted while IMPORTANT-01 remains open. The green execution and replay evidence supports a later repaired review, but does not waive the missing immutable-identity gate or authorize quality/security review, deployment, publication, or submission.
