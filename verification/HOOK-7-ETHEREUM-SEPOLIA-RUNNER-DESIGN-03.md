---
document: hook-7-ethereum-sepolia-runner-design-03
date: 2026-12-02
status: repaired proposed design; fresh independent DESIGN_REVIEW required; no implementation or execution
model: Kimi K3.1 Pro only
supersedes: verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-02.md
---

# HOOK-7 Ethereum Sepolia runner repaired design 03

## 0. Decision, reviewed inputs, and inheritance

This revision repairs all three findings in independent review 02, SHA-256 `3b01a77165af93f0f0df3f00685ed6d4f1ec8edda5f057a7570ff20bc1fd192f`, against design 02 SHA-256 `318a8a271a438b57dda34e9f918322894a01c2b0f5dd34baf3bec830c95a926d` and proposed example SHA-256 `6fc68893a7a8d67917045cfa5f066aad80e7bd52def29058307d35c596fc0d04`. Those artifacts remain unchanged. The accepted 47-file production manifest is `verification/HOOK-5B-REVIEW-MANIFEST-03.json`, SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; all 47 listed files and hashes were revalidated for this design.

Except where this revision expressly replaces a rule, design 02 remains inherited. In particular, the resolved five-field Universal Router ABI, all 39 exact stage fixtures, complete allocation/exit requests and plans, operation-specific min-out oracles, descriptor-held locking, 900-second observation rule, reveal secrecy, RPC validation, role freeze, deployment topology, secret/filesystem controls, gas/fee rules, receipt/finality rules, negative controls, and non-goals are preserved. Design 02 sections 1, 5, 7, and 9 are replaced where they conflict with this document; its old 81-file set, nonexistent `protocol/out` artifact bindings, and pre-implementation proposed-freeze requirement are withdrawn.

**Writer A and Writer B remain blocked until a fresh independent `DESIGN_REVIEW` PASS binds this exact design, the resolved router ABI, the accepted production/evidence baseline, and the design-time validation fixtures.** That review must not require Writer A/B files, a source-complete proposed manifest, writer reviews, a final execution manifest, or an acceptance ledger to exist. HOOK-6 final integrated acceptance is also absent and remains a separate later blocker.

No Writer A/B implementation, coordinator final execution manifest, Forge/Anvil run, Git operation, wallet/Keychain access, signing, broadcast, publication, or submission is created or authorized here. All workflow records under `design-03/workflow/` are synthetic, non-executable construction fixtures.

## 1. CRITICAL-01 repair: constructible split-phase review workflow

### 1.1 States and ownership

The only permitted pre-execution sequence is:

```text
DESIGN_FREEZE
  -> DESIGN_REVIEW_PASS
  -> WRITER_IMPLEMENTATION
  -> PROPOSED_FREEZE
  -> RUNNER_SPEC_REVIEW_PASS
  -> RUNNER_QUALITY_REVIEW_PASS
  -> SOLIDITY_SPEC_REVIEW_PASS
  -> SOLIDITY_QUALITY_REVIEW_PASS
  -> ACCEPTED_FOR_EXECUTION
  -> FORK_VERIFIED
  -> AUTHORIZED_FOR_BROADCAST
```

Runner specification precedes runner quality; Solidity specification precedes Solidity quality. The two writer workstreams may implement in parallel only within their disjoint path ownership, but a later review cannot pass while an earlier required review is absent, FAIL, stale, or bound to different bytes. Execution stages then retain design 02's `SIMULATED -> SIGNING -> SUBMITTED -> INCLUDED -> READBACK_VERIFIED -> FINALIZED` sequence and never rewrite review bindings.

`DESIGN_REVIEW_PASS` authorizes only writer implementation. It does not authorize a build claim, fork claim, simulation, signing, broadcast, publication, or submission. `PROPOSED_FREEZE` is created only after all 21 writer files exist and the complete import/source/artifact closure has been recomputed. The coordinator final execution manifest is created only after all four writer reviews pass. The acceptance ledger is created last and is the sole record joining the final-manifest hash with all five review hashes.

### 1.2 Design freeze versus implementation freeze

The design freeze consists of exact bytes for:

1. this design 03;
2. `verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-03.json`;
3. `verification/testnet-readiness/ethereum-sepolia/router-abi/design-03/manifest-schema.json`;
4. `source-inventory.json`, `validate_design03.py`, and the resulting `validation-report.json` in the same directory;
5. the router ABI resolution, evidence manifest, exact router fixtures, accepted 47-file manifest, and existing source/evidence inputs listed in the inventory; and
6. every workflow fixture byte string indexed by `workflow/fixture-index.json`.

The design review binds the design-freeze root and the individual design/router/inventory/report hashes. It also binds `existingSourceSetRootSha256` and `retainedArtifactSetRootSha256`. Writer paths are declared as an exact 21-path pending set with null hashes. They are not inputs to either design-time root.

The implementation freeze additionally requires exact current Writer A/B bytes, their recursively derived imports, current rebuilt artifacts, fresh timestamps/nonces/chain inputs, all prerequisite approvals, and zero placeholders. A real `PROPOSED_FREEZE` or `ACCEPTED_FOR_EXECUTION` with a null source/artifact hash, a `PENDING_*` value, an absent required file, an unknown addition, or a synthetic status is invalid.

### 1.3 One-way artifact bindings

| Artifact | Required backward bindings | Forbidden forward bindings |
|---|---|---|
| Design freeze | design 03, example 03, schema, inventory, validator/report, router and accepted production/evidence | proposed-manifest, writer-review, final-manifest, or ledger hashes |
| Design review | exact design-freeze root and its named members | proposed-manifest, writer-review, final-manifest, or ledger hashes |
| Proposed manifest | design-review path/hash; complete implementation source/artifact roots | its own hash, writer-review hashes, final-manifest hash, ledger hash |
| Four writer reviews | proposed hash, complete source/artifact roots, design 03 and router resolution | final-manifest or ledger hashes; `finalExecutionManifestSha256` must be null |
| Final execution manifest | `finalizedFrom={proposedManifestPath,proposedManifestSha256}` | all review hashes and its own hash |
| Acceptance ledger | proposed hash, final hash, design review plus four writer reviews, roots, HOOK-6 and router evidence | its own hash |

Every hash is SHA-256 over exact retained UTF-8 file bytes. No artifact contains its own hash. The workflow fixture contains actual bytes for every row, not hash-only stand-ins.

### 1.4 Review binding schemas

The independent design review carries exactly this machine-readable binding block; unknown keys are invalid:

```json
{
  "schema": "ensemblelp.ethereum-sepolia.design-review-binding.v3",
  "verdict": "PASS",
  "review": "design",
  "designFreezeRootSha256": "<64 lowercase hex>",
  "design03Path": "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-03.md",
  "design03Sha256": "<64 lowercase hex>",
  "example03Sha256": "<64 lowercase hex>",
  "schemaSha256": "<64 lowercase hex>",
  "sourceInventorySha256": "<64 lowercase hex>",
  "validationReportSha256": "<64 lowercase hex>",
  "existingSourceSetRootSha256": "<64 lowercase hex>",
  "retainedArtifactSetRootSha256": "<64 lowercase hex>",
  "routerAbiResolutionSha256": "c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6",
  "pendingWriterFilesRootSha256": "<64 lowercase hex>",
  "bindsProposedManifest": false,
  "proposedManifestSha256": null,
  "bindsFinalExecutionManifest": false,
  "finalExecutionManifestSha256": null
}
```

Each writer review retains design 02's writer-review shape with `design02Sha256` replaced by `design03Sha256`, and uses `ensemblelp.ethereum-sepolia.review-binding.v3`. It binds the real proposed hash, the exact 235-file execution source root, and the current 12-artifact execution root. It sets both `bindsFinalExecutionManifest=false` and `finalExecutionManifestSha256=null`.

The final execution manifest and acceptance ledger retain design 02's schemas except that the ledger's `reviews` object also contains the independent `design` review and binds `designFreezeRootSha256`. The ledger remains the only artifact containing both the final hash and review hashes. `FORK_VERIFIED` and `AUTHORIZED_FOR_BROADCAST` retain all prior evidence and authorization requirements; publication and submission remain false.

### 1.5 Executable synthetic workflow fixture

`workflow/fixture-index.json` indexes actual canonical-JSON-plus-newline bytes for a design freeze, design review, proposed manifest, four simulated writer reviews, final execution manifest, and acceptance ledger. It also indexes synthetic source/artifact/HOOK-6 input bytes. Every expected hash is externally stored in the index and recomputed by `validate_design03.py`.

The validator constructs the states in order and checks both directions of every reference: each child points to the exact preceding bytes, and the referenced parent does not point forward. It rejects writer dispatch before design PASS, pending writers at proposed freeze, a writer review with a mutated proposed/source/artifact hash, a final manifest embedding a review hash, a ledger with a mutated final or review hash, self-hashes, and any attempt to execute the synthetic records. The fixture proves constructibility only; it is not a real manifest, review, acceptance, or authorization.

## 2. IMPORTANT-01 repair: exact current source and evidence closure

### 2.1 Derivation and actual counts

The closure is derived from the accepted 47-file manifest plus the statically resolved Solidity import graph, not from the old HOOK-5B slice count. Import roots are every current `protocol/src/**/*.sol`, `protocol/script/**/*.sol`, and `protocol/test/**/*.sol` file. Relative imports and the four pinned remappings in `protocol/remappings.txt` are recursively resolved. Unresolved imports, symlinks, non-regular files, duplicate paths, and path escapes fail closed.

The resulting existing import closure is **128 files**: 21 first-party production, two existing demo scripts, 37 existing tests, 45 v4-core, 20 forge-std, and three Solmate files. The Solmate tier explicitly includes `src/test/utils/mocks/MockERC20.sol`, `src/tokens/ERC20.sol`, and `src/auth/Owned.sol`. No OpenZeppelin file is reached by the current graph; adding one later is an unknown addition requiring a new reviewed design, not a silent manifest edit.

Unioning that import closure with all accepted 47 files and the required current toolchain, demo, review, wallet-metadata, and router ABI/evidence inputs yields **214 existing files**. Disjoint classes are:

| Class | Existing count |
|---|---:|
| First-party production | 21 |
| Existing demo scripts | 2 |
| Existing tests/fixtures | 37 |
| v4-core imports | 45 |
| forge-std imports | 20 |
| Solmate imports, including MockERC20 | 3 |
| Toolchain/dependency configuration | 4 |
| Demo tools | 4 |
| Demo evidence | 1 |
| Specification | 1 |
| Review/evidence documents | 17 |
| Router ABI resolution evidence, including manifest and fixtures | 59 |
| **Total existing** | **214** |

The 21 production files include every omission named by review 02: `EnsembleEpochController.sol`, `EnsembleScoring.sol`, `AllocationMath.sol`, `CommitReveal.sol`, `DirectPositionRegistry.sol`, `FixedPointScoring.sol`, `ForecastValidation.sol`, `OccupancyMath.sol`, `AllocationExecutionTypes.sol`, and `EnsembleTypes.sol`. The inventory records every path, byte length, SHA-256, class, accepted-47 membership, and import-closure membership. The static validator recomputes every one of the 214 hashes and lengths, verifies all 47 accepted-manifest hashes independently, and verifies all 58 files listed by the router evidence manifest.

### 2.2 Pending writer set and final closure

Exactly 21 writer paths are pending at design time:

```text
protocol/script/DeployEthereumSepolia.s.sol
protocol/script/VerifyEthereumSepolia.s.sol
protocol/test/testnet/EthereumSepoliaDeployment.t.sol
protocol/test/testnet/EthereumSepoliaForkLifecycle.t.sol
protocol/test/testnet/EthereumSepoliaNegative.t.sol
tools/testnet/README.md
tools/testnet/__init__.py
tools/testnet/artifacts.py
tools/testnet/ethereum_sepolia.py
tools/testnet/evidence.py
tools/testnet/journal.py
tools/testnet/keystore.py
tools/testnet/manifest.py
tools/testnet/plan.py
tools/testnet/rpc.py
tools/testnet/test_ethereum_sepolia_evidence.py
tools/testnet/test_ethereum_sepolia_journal.py
tools/testnet/test_ethereum_sepolia_keystore.py
tools/testnet/test_ethereum_sepolia_manifest.py
tools/testnet/test_ethereum_sepolia_plan.py
tools/testnet/test_ethereum_sepolia_rpc.py
```

Writer B owns the five `protocol/script`/`protocol/test/testnet` paths; Writer A owns the 16 `tools/testnet` paths. At implementation freeze, all 21 become required regular files with real hashes and the import graph is rerun over the five new Solidity roots. The exact execution source/evidence set is **235 files = 214 existing + 21 writers**. Writer imports may resolve only within the reviewed closure; any new external import tier or other unknown addition requires a new design revision and fresh reviews. Omissions and unknown additions both fail before implementation review or execution.

HOOK-6 final integrated acceptance is not a writer source and is not hidden in this count. It remains a separate pending execution-evidence input bound by the final ledger. Writer review files, the proposed/final manifests, and the ledger are likewise review artifacts, not source files.

### 2.3 Root algorithms and negative controls

For any exact path-to-SHA256 map, the root is:

```text
SHA256(concat(for each path sorted by UTF-8 bytes:
  UTF8(path) || 00 || ASCII(lowercase_file_sha256) || 0a))
```

`existingSourceSetRootSha256` covers exactly the 214 existing inventory entries. `executionSourceSetRootSha256` is null only in the non-executable design example and later covers exactly 235 non-null entries. `pendingWriterFilesRootSha256` uses the same path/hash framing over the 21 paths with the literal ASCII string `PENDING_WRITER_IMPLEMENTATION` in place of a hash; this root identifies the pending path set and is never represented as a file-content root.

The validator has positive and negative controls for every previously omitted production file, MockERC20 and its two imports, each external dependency tier, an omitted accepted-47 input, an unknown addition, a hash mutation, a missing writer at proposed freeze, and a non-null execution root while writers remain pending.

## 3. MINOR-01 repair: retained artifacts versus current build artifacts

All 12 declared artifact names have real retained files under `demo/vault/artifacts/`: six libraries, `TokenA`, `TokenB`, `EnsembleRouter`, `EnsembleScoring`, `EnsembleHook`, and `EnsembleVault`. The correct existing token artifacts are `demo/vault/artifacts/TokenA.json` and `TokenB.json`; both are retained Solmate MockERC20 build outputs and have SHA-256 `8d61b0f0200447a3501414e79ce59f6d8547455118c649755d936a09785e555c`. No nonexistent `MockERC20.json` path is declared.

The example binds each retained file's actual path, file SHA-256, canonical-ABI SHA-256, zero-linked creation-template SHA-256, and zero-linked runtime-template SHA-256. Zero-linking uses the artifact's own `linkReferences` byte spans and changes no other byte. These are **retained historical demo artifacts**, not a current build, not Writer A/B output, and not execution approval.

Separately, every artifact has an `execution` record naming its future canonical `protocol/out/...` path. All execution hashes are null and `execution.status=PENDING_IMPLEMENTATION_BUILD` in design example 03. A real proposed/final manifest requires all 12 current build records to be non-null, regular files whose hashes, ABIs, link references, creation inputs, runtime sizes, and source closure revalidate. Retained bytes cannot substitute for that rebuild.

`retainedArtifactSetRootSha256` is SHA-256 of canonical JSON mapping the 12 names to their five retained fields. `executionArtifactSetRootSha256` is null only in the design example and later uses the same algorithm over current execution fields. Any path, status, hash, link, or set change requires a new proposed revision and affected reviews.

No 418-check or historical PASS claim is retained. `validation-report.json` contains only checks actually executed by the retained Python validator, with one outcome per unique label. Static design-fixture PASS is disjoint from later Forge build/tests, writer parser checks, fork/preflight, live simulation, receipts, readbacks, and finality.

## 4. Preserved router ABI and 39-stage fixture

The only authenticated Universal Router encoding remains:

```text
execute(bytes,bytes[],uint256) selector 0x3593564c
commands = 0x10
actions = 0x060c0f
ExactInputSingleParams = ((address,address,uint24,int24,address),bool,uint128,uint128,bytes)
minHopPriceX36 = null (field absent)
SETTLE_ALL = (inputCurrency,uint256 amountIn)
TAKE_ALL = (outputCurrency,uint256 amountOutMinimum)
hookData = 0x
msg.value = 0
recipient = original external execute caller
```

No six-field tuple, two-argument execute, alternate action order, SDK fallback, or writer-selected encoding is permitted. The router resolution SHA-256 remains `c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6`, and its evidence manifest SHA-256 remains `527e5951c305b84ac669fdcf8439fb89fcc1eaddb14d5d2f8de25b0bee995cd4`.

Example 03 preserves all 39 stage records and typed values from reviewed example 02. The validator checks unique sequential IDs, exact operation/sender/dependency/nonces, zero value, all 37 public calldata SHA-256 and Keccak-256 values, both private reveal records, deployment linking/constructor encoding, CREATE/CREATE2 addresses, function ABI encoding, both five-field Universal Router calls, complete request/plan/row references, min-out arithmetic, and the exact 900-second relation. Public reveal records contain hashes only. `synthetic-reveal-canaries.json` contains nonsecret synthetic raw reveals solely to prove those canaries are absent from public example/workflow bytes.

These are static public-fixture checks, not a live RPC, writer-parser, Forge, fork, or execution result.

## 5. Normative schema and non-executable example

`manifest-schema.json` is the standalone normative Draft 2020-12 schema. It preserves design 02's field-level rules except for the explicit version 3 source, artifact, review-binding, and revision changes described here. Cross-field rules in this document remain normative. JSON must have recursively unique keys; unknown keys, floats, booleans as integers, malformed addresses/hex, noncanonical ABI values, duplicate names/stages, and hash placeholders are invalid.

Example 03 is `PROPOSED_EXAMPLE_NON_EXECUTABLE`, revision 3. It contains real hashes for all 214 existing inputs and all 12 retained artifacts through their referenced inventory/artifact records. Writer file hashes, execution source/artifact roots, current build hashes, design-review hash, and HOOK-6 final acceptance hash are explicitly null with named `PENDING_*` statuses. Null means not yet computed or not yet existing; it is never a zero hash or a fabricated digest. The example is forbidden for preflight, simulation, signing, and broadcast.

A real `PROPOSED_FREEZE` must change to the real manifest path, contain no pending/null closure values, and bind the exact 235-file and current 12-artifact roots. `ACCEPTED_FOR_EXECUTION` additionally requires non-null `finalizedFrom`; other statuses require null. The coordinator does not create either real manifest in this design task.

## 6. Reproducible static validation and remaining gates

Run from the repository root:

```bash
python3 verification/testnet-readiness/ethereum-sepolia/router-abi/design-03/validate_design03.py \
  --write-report verification/testnet-readiness/ethereum-sepolia/router-abi/design-03/validation-report.json
```

The validator uses local retained bytes only. It validates the schema itself, recursively unique JSON keys, example 03 against the schema with RFC3339 format checking, exact inventory/source roots and counts, all listed existing file hashes, all retained artifact hashes/templates, the 39-stage graph and calldata, router fixtures, synthetic reveal-canary absence, and every workflow transition/binding plus negative mutation. It writes a deterministic report and exits nonzero on any failed check. It does not invoke Forge/Anvil, Git, network, wallet/Keychain, signing, or broadcast functionality.

Remaining gates, none claimed passed here, are:

1. fresh independent design review 03 binding the exact design-freeze bytes;
2. final integrated HOOK-6 acceptance;
3. creation of all 21 Writer A/B files and both-parser validation;
4. recomputation of the zero-placeholder 235-file implementation closure and current 12-artifact rebuild;
5. runner specification then quality reviews, and Solidity specification then quality reviews;
6. real proposed manifest, coordinator final execution manifest, and non-circular acceptance ledger;
7. fresh preflight/funding and target-fork rehearsal;
8. live read-only simulations and explicit broadcast authorization; and
9. receipts, readbacks, finality, and coordinator execution acceptance.

Writer dispatch is permitted only after gate 1. No later gate is implied by a design-time static PASS.
