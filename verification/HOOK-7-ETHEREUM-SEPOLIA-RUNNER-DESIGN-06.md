---
document: hook-7-ethereum-sepolia-runner-design-06
date: 2026-12-02
status: repaired proposed design; fresh independent DESIGN_REVIEW 06 required; no implementation or execution
model: Kimi K3.1 Pro only
supersedes: verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-05.md
---

# HOOK-7 Ethereum Sepolia runner repaired design 06

## 0. Decision, reviewed inputs, and inheritance

This revision repairs MINOR-01 in independent review 05 against design 05 SHA-256 `93e44bc41833da6eb6075077dcb0157430c1bbf725e947884361c2606603eafd`. Design 05, example 05, every design-05 fixture and report, and every prior review remain unchanged. The accepted 47-file production manifest remains `verification/HOOK-5B-REVIEW-MANIFEST-03.json`, SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`.

The deliberate real design-freeze schema identifier is `ensemblelp.ethereum-sepolia.design-freeze.v5`. Design 06, `verify_freeze_document`, `write_freeze`, and the retained `design-freeze-06.json` all require or write that same value. The freeze member algorithm and required source closure are unchanged; all affected revisioned fixtures, static reports, freeze members, and the canonical root are regenerated from exact bytes rather than patched by hash text substitution.

Except where this revision expressly replaces a rule, design 05 and its inherited design-04/design-03/design-02 rules remain binding. In particular, this revision preserves the 47/214/128/235 source tiers, 12 retained plus 12 pending/current artifact records, all 39 exact stages, the five-field Universal Router encoding, descriptor-held locking, operation-specific payout/min-out oracles, the 900-second observation rule, reveal secrecy/canaries, strict RPC validation, role freeze, deployment topology, secret/filesystem controls, gas/fee rules, receipt/finality rules, negative controls, and non-goals. The old pending-only real-manifest schema and synthetic-only design-freeze substitute remain withdrawn.

**Writer A and Writer B remain blocked until a fresh independent design review 06 returns PASS and externally binds the resulting real `designFreezeRootSha256`, the exact design 06 bytes, the resolved router ABI, the accepted production/evidence baseline, and both deterministic static-validation reports.** That review must not require Writer A/B files, a source-complete real proposed manifest, writer reviews, a coordinator final execution manifest, or an acceptance ledger to exist. HOOK-6 final integrated acceptance remains a separate later blocker.

No Writer A/B implementation, real proposed manifest, coordinator final execution manifest, acceptance ledger, Forge/Anvil run, Git operation, wallet/Keychain access, network call, signing, broadcast, publication, or submission is created or authorized here. Every record under `design-06/workflow/` is a synthetic, non-executable construction fixture. The two full real-shaped manifests use only design-06 fixture paths for writer and current-artifact content; they do not use or create actual Writer A/B paths.

## 1. Review-04 repairs: status schemas, writer reviews, and pending writers

### 1.1 States and ownership

The only permitted pre-execution sequence remains:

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

Runner specification precedes runner quality; Solidity specification precedes Solidity quality. The disjoint writer workstreams may implement in parallel only after design review PASS. Execution retains `SIMULATED -> SIGNING -> SUBMITTED -> INCLUDED -> READBACK_VERIFIED -> FINALIZED`; no execution stage rewrites a review binding.

`manifest-schema.json` is normative Draft 2020-12 and uses explicit root-level `if`/`then`/`else` branches for all three statuses. The base schema contains only shared fields. Status-specific required and forbidden fields live in `$defs.nonExecutableExampleState`, `$defs.realImplementationState`, `$defs.proposedFreezeState`, and `$defs.acceptedForExecutionState`.

### 1.2 `PROPOSED_EXAMPLE_NON_EXECUTABLE`

The non-executable example must have revision 6 and:

- exactly 21 `sources.pendingWriterFiles` entries, each with a null hash and `PENDING_WRITER_IMPLEMENTATION`;
- pending path/owner records exactly equal to the inventory's ordered 21-writer Writer A/B list, with unique paths and correct owners;
- `sources.pendingWriterFilesRootSha256` recomputed from the example's own ordered pending path list and checked against the independently recomputed inventory root, with `sources.writerFiles` and `sources.writerFilesRootSha256` forbidden;
- null `sources.executionRootHash` and `reviewBinding.executionArtifactSetRootSha256`;
- exactly 12 execution artifact records with null hashes and `PENDING_IMPLEMENTATION_BUILD`;
- `designReview.status=PENDING_DESIGN_REVIEW` with null hash;
- `hook6Acceptance.status=PENDING_FINAL_INTEGRATED_ACCEPTANCE` with null hash; and
- null `finalizedFrom`, with `writerReviews` and `finalExecutionBindings` forbidden.

Pending-only definitions are unreachable from the two real statuses. Null means absent/not computed, never a zero digest or fabricated hash.

### 1.3 `PROPOSED_FREEZE`

A real proposed freeze must instead contain a **different** `sources.writerFiles` map with exactly 21 path keys. Each value has an owner, a non-null SHA-256, and `status=IMPLEMENTED`. `pendingWriterFiles`, `pendingWriterFilesRootSha256`, and every pending writer placeholder are forbidden. The map contributes exactly 21 entries to the 235-file execution root.

A proposed freeze also requires:

- non-null `executionRootHash` and `writerFilesRootSha256` recomputed over exact bytes;
- exactly 12 current artifact records with non-null file/ABI/creation-template/runtime-template hashes and `CURRENT_BUILD_VALIDATED`;
- non-null `executionArtifactSetRootSha256`;
- `designReview.status=PASS` with an existing review path and exact non-null file hash;
- `hook6Acceptance.status=ACCEPTED` with an existing acceptance path and exact non-null file hash; and
- null `finalizedFrom`, with writer reviews and final execution bindings not yet present.

The retained 12 demo artifacts remain historical evidence and cannot substitute for current build records.

### 1.4 `ACCEPTED_FOR_EXECUTION`

Accepted-for-execution includes every proposed-freeze requirement and additionally requires:

- exactly four `writerReviews` entries in required role order `runnerSpec`, `runnerQuality`, `soliditySpec`, `solidityQuality`, each with `status=PASS` and a distinct path;
- `reviewPaths` exactly equal to `[writerReviews[role].path for role in requiredRoleOrder]`, with four unique entries;
- each referenced review document having exactly the permitted review-binding keys, `schema=ensemblelp.ethereum-sepolia.review-binding.v5`, `review` equal to its manifest role, `status=PASS`, `verdict=PASS`, the exact design 06 and resolved-router bindings, the proposed manifest path/hash, and the execution source/artifact roots;
- no writer-review forward binding: `bindsFinalExecutionManifest=false`, `finalExecutionManifestSha256=null`, and no final-manifest, acceptance-ledger, self, or other additional hash key;
- non-null `finalizedFrom={proposedManifestPath,proposedManifestSha256}`; and
- `finalExecutionBindings` containing chain ID 11155111, the same execution source/artifact roots, and the resolved router ABI hash.

To preserve one-way review bindings, the accepted manifest's `writerReviews` entries contain path and PASS status but **no review hashes**. `writerReviewsEmbedded=false` and `finalExecutionManifestReviewHashesEmbedded=false` remain mandatory. The later acceptance ledger remains the sole record joining the final-manifest hash with all five exact review hashes. No manifest contains its own hash.

### 1.5 Complete positive fixtures and non-vacuous negatives

`workflow/proposed-manifest-real-shaped.json` and `workflow/accepted-manifest-real-shaped.json` are complete manifest-v5 documents, not toy records. They retain the full 214-file inventory binding, 12 retained/current artifact records, 39 stages, lifecycle requests/plans/rows, and all router/payout/observation/secrecy/RPC fields. Their 21 writer entries and 12 current artifacts resolve to actual fixture bytes under `workflow/inputs/`; their design/HOOK-6 and four writer-review bindings resolve to actual fixture review bytes. Both are explicitly non-executable and neither uses an actual Writer A/B source path.

`validate_design06.py` validates the pending example and both real-shaped positives through Draft 2020-12 plus cross-field file/hash/root/review checks. It retains every prior negative and adds named full-path controls with required error categories for: pending-path replacement, duplication, owner mutation, and example-list root mismatch; missing writer; accepted manifest review status `FAIL`; referenced review document status/verdict `FAIL`; duplicate review paths; swapped roles with `reviewPaths` kept consistent with the swapped records; reordered `reviewPaths`; wrong review `review`/`schema`; design, router, proposed, source-root, and artifact-root mutations; forward flag/hash and extra ledger-key bindings; and final-binding proposed-hash and chain-ID value mutations. Replacement and duplication controls recompute the mutated pending root so they cannot pass by reaching only a stale-root error. Duplicate and swapped-role accepted controls run the complete schema-plus-cross-field path. The pending-writer-at-proposed-freeze control starts from the otherwise valid proposed positive and requires the explicit cross-field `writer implementation assertion` to be reached; an early status error cannot satisfy that control.

## 2. Preserved real canonical design freeze

### 2.1 Concrete record and exact root algorithm

The real record is:

```text
verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/design-freeze-06.json
```

It has `schema=ensemblelp.ethereum-sepolia.design-freeze.v5`, `status=DESIGN_FREEZE`, `synthetic=false`, `executable=false`, an `algorithm` descriptor, a `members` array, and `designFreezeRootSha256`. It is canonical compact UTF-8 JSON with sorted keys plus one LF.

The root algorithm is exact and independent of the freeze record's own bytes:

1. Each member record is exactly `{"path":"<repo-relative-path>","sha256":"<lowercase SHA256 of exact file bytes>"}`; no other member key is permitted.
2. Sort member records by the UTF-8 bytes of `path`, ascending. Paths must be unique, contained regular files, and non-symlinked.
3. Serialize the **member array alone** as compact UTF-8 JSON with recursively sorted object keys, `ensure_ascii=false`, separators `(',',':')`, and **no trailing LF**.
4. `designFreezeRootSha256 = SHA256(those canonical member-array bytes)`.
5. The root input has no freeze-record field, no `designFreezeRootSha256` field, and no self-member. The freeze record's own path and the freeze-validation report are forbidden as members.

In Python notation:

```python
member_bytes = json.dumps(members, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
root = hashlib.sha256(member_bytes).hexdigest()
```

### 2.2 Required membership and acyclic generation

The member set is the deduplicated union of:

1. design 06 and example 06;
2. `manifest-schema.json`, `source-inventory.json`, `validate_design06.py`, `synthetic-reveal-canaries.json`, `validation-report.json`, and byte-identical `validation-report-rerun.json`;
3. the router ABI resolution, router evidence manifest, exact router calldata fixtures, accepted 47-file manifest, and HOOK-6 production manifest;
4. every one of the 214 existing source/evidence files listed by the inventory; and
5. `workflow/fixture-index.json` and **every** indexed workflow artifact and input, including both full real-shaped manifests, all fixture writer/current-artifact bytes, and all fixture review bytes.

Generation order is acyclic:

```text
design 06 + schema + inventory + validator + workflow fixtures
  -> static validation run 1 -> validation-report.json
  -> static validation run 2 -> validation-report-rerun.json (byte-identical)
  -> hash all required members -> design-freeze-06.json
  -> independent design review 06 externally binds the resulting root
```

The static reports are generated before the freeze record, contain no freeze root, and are freeze members. Design 06 defines the freeze path and algorithm but does not embed its own resulting root. The separate `freeze-validation-report.json` may verify the freeze but is not a freeze member. The synthetic `workflow/design-freeze-constructibility.json` remains only a one-way workflow fixture and is not a substitute for the real freeze.

The freeze validator recomputes the exact expected member union, every member hash, canonical serialization, and root. Executable controls reject a removed member, an unknown/self member, a mutated member byte string, a mutated recorded hash, and a mutated root. The omission and byte-mutation controls call the same freeze verification path as the positive control.

## 3. Preserved isolated source/proposed controls

The deterministic validator retains all prior source/artifact/router/stage controls and these isolated full-path controls:

1. **Accepted-47 omission:** remove an accepted-47-only entry from an in-memory inventory overlay while leaving the complete proposed positive unchanged; schema validation still runs and cross-field validation must raise `accepted-47 omission` for that path.
2. **Non-null root with pending writers:** set only `sources.executionRootHash` to a non-null digest in the pending example; the complete schema-plus-cross-field path must reject the pending-state root assertion.
3. **Pending writers at otherwise valid proposed freeze:** replace only the 21 implemented writer values in the proposed positive with null/pending values; the complete path must report the explicit writer implementation assertion, and the unmutated positive must pass immediately before the mutation.

The validator reports the actual error category for these controls so an unrelated early failure cannot masquerade as coverage.

## 4. Preserved source closure and artifact rules

The closure remains derived from the accepted 47-file manifest plus the statically resolved Solidity import graph. Import roots are every current `protocol/src/**/*.sol`, `protocol/script/**/*.sol`, and `protocol/test/**/*.sol`; relative imports and the four pinned remappings are recursively resolved. Unresolved imports, symlinks, non-regular files, duplicate paths, path escapes, omissions, and unknown additions fail closed.

The existing import closure is **128 files**: 21 first-party production, two existing demo scripts, 37 existing tests, 45 v4-core, 20 forge-std, and three Solmate files. Union with the accepted baseline and required toolchain/demo/review/wallet-metadata/router evidence yields **214 existing files**. The exact execution target remains **235 = 214 existing + 21 writers**. The validator independently recomputes all 214 inventory hashes, all 47 accepted-manifest hashes, and all 58 router-evidence file hashes.

The 21 pending design-time Writer A/B paths and disjoint ownership are unchanged from design 03. They are declared only in the non-executable example/inventory, not created by this task. Real writer imports may resolve only inside the reviewed closure; any new external tier or unknown addition requires a new design and fresh reviews. HOOK-6 final integrated acceptance is separate execution evidence, not a source file.

For any exact path-to-SHA256 map, the existing source root remains:

```text
SHA256(concat(for each path sorted by UTF-8 bytes:
  UTF8(path) || 00 || ASCII(lowercase_file_sha256) || 0a))
```

`writerFilesRootSha256` uses that algorithm over the 21 implemented entries. `executionRootHash` uses it over all 235 entries. The design-time pending path root retains the literal `PENDING_WRITER_IMPLEMENTATION` framing and is never a file-content root.

All 12 retained artifacts remain under `demo/vault/artifacts/`, including `TokenA.json` and `TokenB.json`. Their exact file, canonical ABI, zero-linked creation-template, and zero-linked runtime-template hashes remain binding. Real proposed/final states require 12 distinct current execution records; retained bytes cannot satisfy them. Artifact-set roots remain SHA-256 of canonical compact JSON mapping each name to its five path/hash fields.

## 5. Preserved router, stage, payout, observation, secrecy, and RPC rules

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

No six-field tuple, two-argument execute, alternate action order, SDK fallback, or writer-selected encoding is permitted. Router resolution SHA-256 remains `c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6`; evidence manifest SHA-256 remains `527e5951c305b84ac669fdcf8439fb89fcc1eaddb14d5d2f8de25b0bee995cd4`.

All 39 stage records and typed values remain binding: unique sequential IDs, exact operation/sender/dependency/nonces/zero values, 37 public calldata records and two private reveal-hash records, deployment linking/constructor encoding, CREATE/CREATE2 addresses, hook flags, function re-encoding, complete request/plan/row hashes, and operation-specific payout/removal min-out arithmetic. Descriptor-held locking and the exact 900-second observation relation remain mandatory. Public reveal records contain hashes only; synthetic raw reveal canaries must remain absent from public example/workflow bytes. Strict RPC chain/content/receipt validation, role freeze, secret/filesystem controls, gas/fee limits, receipt/readback/finality rules, and non-goals remain unchanged.

## 6. One-way artifact bindings and review-06 contract

| Artifact | Required backward bindings | Forbidden forward bindings |
|---|---|---|
| Real design freeze | design 06, example 06, schema, inventory, validator, both static reports, router/accepted production/evidence, fixture index and every workflow fixture | design review 06, proposed-manifest, writer-review, final-manifest, ledger, freeze-validation report, or self hashes |
| Independent design review 06 | exact real design-freeze root and named member hashes | proposed-manifest, writer-review, final-manifest, or ledger hashes |
| Proposed manifest | design-review path/hash; complete implementation source/artifact roots | its own hash, writer-review hashes, final-manifest hash, ledger hash |
| Four writer reviews | proposed hash and complete source/artifact roots | final-manifest or ledger hashes |
| Accepted/final manifest | proposed path/hash, four PASS review paths, final source/artifact/router bindings | all review hashes, its own hash, ledger hash |
| Acceptance ledger | proposed hash, final hash, design review plus four writer review hashes, roots, HOOK-6 and router evidence | its own hash |

Every hash is SHA-256 over exact retained bytes. The independent design review 06 carries this machine-readable binding block; unknown keys are invalid:

```json
{
  "schema": "ensemblelp.ethereum-sepolia.design-review-binding.v5",
  "verdict": "PASS",
  "review": "design",
  "designFreezeRootSha256": "<64 lowercase hex computed from design-freeze-06.json members>",
  "design06Path": "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-06.md",
  "design06Sha256": "<64 lowercase hex>",
  "example06Sha256": "<64 lowercase hex>",
  "schemaSha256": "<64 lowercase hex>",
  "sourceInventorySha256": "<64 lowercase hex>",
  "validatorSha256": "<64 lowercase hex>",
  "validationReportSha256": "<64 lowercase hex>",
  "validationReportRerunSha256": "<64 lowercase hex>",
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

The review is external to the freeze and is not created by this design task.

## 7. Reproducible validation and remaining gates

Run from the repository root:

```bash
python3 verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validate_design06.py \
  --write-report verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validation-report.json
python3 verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validate_design06.py \
  --write-report verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validation-report-rerun.json
python3 verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validate_design06.py \
  --write-freeze verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/design-freeze-06.json
python3 verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validate_design06.py \
  --verify-freeze \
  --write-freeze-report verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/freeze-validation-report.json
```

The validator uses local retained bytes only. It validates Draft 2020-12 status branches, recursively unique JSON keys, RFC3339 values, both complete real-shaped positives and named negatives, exact inventory/source roots/counts, all existing and retained-artifact hashes, the 39-stage graph/calldata, router fixtures, reveal-canary absence, the synthetic one-way workflow, and the real freeze through a separate report. Static reports contain actual executed counts only and no freeze root. The two static reports must be byte-identical. The validator never invokes Forge/Anvil, Git, network, wallet/Keychain, signing, or broadcast functionality.

Remaining gates, none claimed passed here, are:

1. fresh independent design review 06 binding the real design-freeze root;
2. final integrated HOOK-6 acceptance;
3. creation of all 21 actual Writer A/B files and both-parser validation;
4. zero-placeholder 235-file implementation closure and current 12-artifact rebuild;
5. runner specification then quality reviews, and Solidity specification then quality reviews;
6. real proposed manifest, coordinator final execution manifest, and non-circular acceptance ledger;
7. fresh preflight/funding and target-fork rehearsal;
8. live read-only simulations and explicit broadcast authorization; and
9. receipts, readbacks, finality, and coordinator execution acceptance.

**Writer dispatch is permitted only after gate 1. No static design PASS, synthetic fixture, or freeze-validation PASS authorizes implementation by itself, execution, signing, broadcast, publication, or submission.**
