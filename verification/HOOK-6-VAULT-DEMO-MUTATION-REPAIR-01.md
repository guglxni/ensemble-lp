# HOOK-6 Vault demo evidence-mutation repair receipt

## Outcome and acceptance boundary

Replaced the representative 22-case mutation list with a programmatically generated, evidence-derived design §10.3 matrix. The final public driver generated and executed **12,068 cases in 114 categories**, with **12,068 executed, 0 skipped, and 0 failed**.

- **12,066 applicable offline mutations** failed both real `verify` and `replay` commands in `PRE_OWNED_CHAIN`, with `ownedChainStarted=false` and the recorded intended reason.
- The unchanged control passed `verify` and fresh `replay`.
- The single coordinated chain-coherent raw receipt/log/decoded control passed `verify`, failed fresh raw replay in `POST_OWNED_CHAIN`, and recorded `processGroupReaped=true`, `listenerGone=true`, and `logClosed=true`.
- `scratchCleanup=true`; all mutation and development scratch directories were removed. A final process check found zero Anvil processes.

This is an implementation and execution receipt, **not self-acceptance**. Evidence remains `canonical=false` and `acceptance=BLOCKED_DESIGN_DEVIATIONS`.

## Implemented coverage

The generator derives cases from the actual evidence arrays and artifact graph rather than a historical target count. Coverage includes:

- every listed raw transaction, receipt, log, historical readback, genesis/block, receipt/readback binding, and coordinated raw/decoded field;
- exact artifact/runtime/library names and all 16-by-15 ordered complete same-name runtime payload substitutions;
- all six library address/stage/transaction/receipt swaps, coordinated consumer links, and per-library record/stage/transaction/receipt/runtime/consumer/multi-record removals;
- falsified creation identity for Router, Vault, Hook, Scoring, Legacy, and both local fixtures, including honest artifact rehash/relabeling;
- artifact/source/ABI/bytecode/link/CREATE2/permissions bindings and every declared immutable AST/span/value/hash/raw-byte/deployment-final mutation;
- every K1/K5 and residual-removal pre/post oracle read leaf, receipt leg/aggregate leaf, block binding, ordered ModifyLiquidity identity, core-take transfer, tick rule, and zero-fee leg;
- Vault/generation/support/operation and runner metadata fields.

Independent pre/post raw-oracle-input SHA-256 digests now reject coordinated mutations even when integer rounding would hide their economic effect. Core-take oracle transfer cases are restricted to actual PoolManager-to-Router legs; other logs remain covered by the generic raw/decoded matrix. Scratch artifact capture uses atomic replacement so fresh replay cannot mutate another case through a hardlink.

The reviewed K1/K5 swap vectors were not changed. Evidence binds the frozen design and PASS review 03 and retains only the two unresolved deviations below.

## Exact final commands and results

All commands ran from `/Users/aaryanguglani/Projects/ensemble-lp`.

```text
python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault/replay/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/replay/evidence.json
```

All exited 0. Real original and fresh evidence each contain **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, 6 libraries, 16 runtimes, 6 negative results, and 10 operation-gas labels**. Fresh replay compared all raw transactions/receipts/logs/readbacks/runtimes/blocks plus 9 library edges, 37 stages, and semantic records; `semanticComparison=true`, `firstDifference=null`, and `externalRpcUsed=false`.

```text
python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 32
```

Exited 0. Final report: `status=success`, `generatedCases=12068`, `executedCases=12068`, `skippedCases=0`, `preOwnedChainRejections=12066`, and `postOwnedChainComparisons=2` (the unchanged control and the one post-chain rejection control). Every report row contains exact JSON paths, expected reason, both exit outcomes, phase, evidence SHA-256, artifact-bundle SHA-256, owned-chain startup, and cleanup evidence.

```text
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
python3 -m unittest discover -s tools/tests -v
python3 -m unittest tools.demo.test_local_demo -v
```

Results: **20/20 vault-demo tests**, **77/77 helper tests**, and **17/17 existing core-demo tests**, all `OK`. The tests assert generated coverage, applicability, exact report cardinality, zero skips, both controls, scalar-safe coordinated ABI mutations, and rejection of rounding-invisible oracle changes.

A final `pgrep -x anvil` found no process. `demo/vault/production-hashes.json` rechecked **47/47** accepted production files with no mismatch. No root Git operation, external RPC, credential, testnet/mainnet action, publication, submission, production edit, accepted-test edit, or core-demo edit was performed. No concurrent or full Forge gate was run; the separate gas worker owns that protocol/test integration path.

## Hash receipt

Binding inputs, verified again:

- Design SHA-256: `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c`.
- Design review 03 PASS SHA-256: `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51`.
- Accepted production hash report SHA-256: `3d00c30bafa5dcae3b7236a7a4dac0efa535a7a4faf085f9176825a8a24ba7e3` (47/47 match).

Source files:

| File | SHA-256 |
|---|---|
| `tools/vault_demo/local_vault_demo.py` | `b895d47a7ab0f4f8f69cfa3ee568619c717e3e4e2302351c0a45095afffe7cb1` |
| `tools/vault_demo/abi_support.py` | `0789385535e8e10cba36bd8c0fac0849af8630041c6003191cc09b1c75164278` |
| `tools/vault_demo/test_local_vault_demo.py` | `d28555a6160768651972dbabb984da3a3165ffc7ae29bcc9f28478e1d657b343` |
| `tools/vault_demo/README.txt` | `7fef77cb1a5a5ff578a824ff095e107452c7dfc2641d0d544aa4366c94a64107` |

Evidence and execution records:

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `b2374f9855b59c5ff8fc9c1f008114771de4fd1c34de97d729686a27c202c8c9` |
| `demo/vault/replay/evidence.json` | `2496af85e55227217b6259d3e69dd5395bf665e57dc238c093fe534f77504e28` |
| `demo/vault/replay/replay-report.json` | `f4341761dd3a50e35355bc33fe6e982c6a8ade1c8f2fb0232fb35ac6f82fd997` |
| `demo/vault/mutation-report.json` | `1696af3ea8d3a7f1639efb31d81b416cef9cc2c3dd3486aaa67f2027ea400b59` |
| `demo/vault/mutation-driver.stdout` | `7b60e264e8c1ba89a2e8f19751702a195f33ed7df010333736613bebc7acfe6f` |
| `demo/vault/mutation-driver.stderr` | `440b20c6a3e9764a32e41ae1713f0ace401c13e222de96d722731bf82f396a8a` |
| `demo/vault/python-helpers.log` | `77089a78c0dca1fd5b49757c692255b0eb9dc9a5513021ff0c39db0a8ac14672` |
| `demo/vault/core-demo-tests.log` | `2f16f07d94663babe075988c0fcc8cb95ab5b41ac50064d610ec885313063711` |
| `demo/vault/vault-demo-tests.log` | `0c873be560aed4b58e9c4321d3280f7dd394e11df9b356304036e01c4100572d` |

## Remaining blockers

1. Operation gas still uses real owned-Anvil `eth_estimateGas` at the operation pre-state, not the design's Forge `gasleft()` integration-test instrumentation. `receipt.gasUsed` remains separately labelled.
2. Separate fresh-chain negative lanes and final independent specification and quality/security reviews remain open. The completed offline evidence matrix does not close those gates.

No canonical acceptance, production security, economic, oracle-authenticity, target-chain gas, testnet, deployment, publication, or submission claim is made.
