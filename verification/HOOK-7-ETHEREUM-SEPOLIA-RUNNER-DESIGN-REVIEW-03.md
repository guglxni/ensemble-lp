# HOOK-7 Ethereum Sepolia runner independent design review 03

## Verdict

**FAIL — 1 CRITICAL, 1 IMPORTANT, 1 MINOR.**

**Writer A and Writer B may not start.** The three review-02 findings are substantially repaired and the deterministic static validator reproduces 619/619 PASS checks, but the normative schema cannot represent the real source-complete `PROPOSED_FREEZE` that the design requires. The real design-freeze root is also not reproducibly defined, and several claimed mutation controls are absent or vacuous.

Reviewed inputs matched their delegated SHA-256 values exactly:

- Design 03: `41c2e947840cad8d3df2106d5388ddabd32f8e09da2ab2320f3b656faf28b583`
- Proposed example 03: `a5126b7d70ca57d4d51093f6c2afb22a024c8868b496b364fbef1828035ddab2`
- Validation report: `b8073d232944a3652c834f0372864cabbe3da34df5a6662b5fd559406a00462e`
- Prior review 02 FAIL: `3b01a77165af93f0f0df3f00685ed6d4f1ec8edda5f057a7570ff20bc1fd192f`
- Resolved router ABI: `c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6`

This was read-only with respect to the repository except for this review. The validator wrote its rerun report only to the scratch directory. No design/source edit, Forge/Anvil, Git, wallet/Keychain, network, signing, broadcast, publication, or submission action occurred.

## Findings

### CRITICAL-01 — The normative schema makes a real proposed/final manifest unsatisfiable

**Locations:** design 03 lines 43, 58, 100-102, and 218-224; `manifest-schema.json` `$defs.pendingWriter`, `$defs.pendingReview`, `properties.sources`, and `properties.reviewBinding`; validator lines 260-264.

The design requires a real `PROPOSED_FREEZE` to contain all 21 real writer hashes, non-null execution roots/current build records, prerequisite approvals, and no pending/null closure values. The standalone normative schema instead applies these rules to every manifest status:

- `$defs.pendingWriter.properties.sha256` is exactly `{"type":"null"}`.
- `$defs.pendingWriter.properties.status` is exactly `PENDING_WRITER_IMPLEMENTATION`.
- `sources.pendingWriterFiles` requires 21 entries of that pending-only type and provides no alternative real writer-file map.
- `$defs.pendingReview.properties.status`, used for both `designReview` and `hook6Acceptance`, permits only `PENDING_DESIGN_REVIEW` or `PENDING_FINAL_INTEGRATED_ACCEPTANCE`; neither field can represent its required completed approval.

This directly contradicts `real_proposed_gate`, which requires non-null writer hashes. An independent in-memory mutation set the example to `PROPOSED_FREEZE`, filled both execution roots, and supplied a 64-hex hash for every writer. Draft 2020-12 validation then produced exactly 21 errors, one for every writer hash: each value “is not of type 'null'.” Leaving the hashes null instead violates the design and the real-proposed gate. There is no set of real proposed bytes that satisfies both.

The same pending-only review statuses prevent a schema-valid real manifest from recording the already-required design PASS and final integrated HOOK-6 acceptance without retaining a pending placeholder. The synthetic one-way workflow does not close this defect: its toy proposed/final records use a different minimal shape and never validate a filled real manifest against `manifest-schema.json`.

**Required repair:** add explicit status-dependent real-manifest definitions. The non-executable example may require null/pending values; `PROPOSED_FREEZE` and `ACCEPTED_FOR_EXECUTION` must require real 21-writer hashes, non-pending writer state, non-null execution roots/current artifacts, and the appropriate completed design/HOOK-6 approval bindings. Add positive schema-plus-cross-field fixtures for a fully populated real proposed manifest and final manifest, not only negative checks against the non-executable example. Re-review the repaired schema and all affected hashes before writer dispatch.

### IMPORTANT-01 — The required real `designFreezeRootSha256` is not reproducibly defined

**Locations:** design 03 lines 47-56, 62-71, 75-98, and 104-108; `workflow/design-freeze.json`; validator lines 237-241 and 531-540.

The design freeze must include the design, example, schema, inventory, validator, validation report, router/accepted-production evidence, and every workflow fixture. The independent design review must bind its `designFreezeRootSha256`. However, the design provides neither a real design-freeze artifact path nor a canonical serialization/root algorithm covering that complete set.

The only concrete design-freeze record is `workflow/design-freeze.json`, whose externally indexed SHA-256 is `9c5596b3c7e4023e37f5b78dadc192a9e3997aa42f868579b851ed297b68244f`. That record is explicitly synthetic. Its hash covers only its own bytes; the record does not bind the validator, validation report, fixture index, or every indexed workflow byte. The validator merely checks that the synthetic design review contains that synthetic file's hash. The report's own input list also omits the validator's hash.

Consequently, a real reviewer cannot recompute a root that binds the complete mandated design freeze. Reusing the synthetic fixture hash would not satisfy that requirement, while the separately listed review fields still leave the validator and complete workflow set outside the binding.

**Required repair:** define a real canonical design-freeze record and exact root algorithm covering every required member, including the validator/report and fixture index or every workflow fixture. Bind that real root in the design review and add member-omission/mutation controls. This can remain entirely independent of absent writer files and later proposed/review/final/ledger artifacts.

### MINOR-01 — Three claimed source/proposed mutation controls are not actually exercised

**Locations:** design 03 line 181; validator lines 260-264, 307-320, and 349-360; validation-report check labels.

The 619 checks are real and reproducible, but the following specific claims are not supported by their implementations:

1. No negative control removes an accepted-47-only input and requires rejection. The validator has 47 positive accepted-file checks, ten omitted-production root-difference controls, and other tier/root controls, but no accepted-47 omission mutation.
2. No negative control sets a non-null execution root while writers remain pending, despite that exact control being named in design line 181.
3. `pending-writer-at-proposed-freeze-negative` calls `real_proposed_gate(example)` on the unchanged `PROPOSED_EXAMPLE_NON_EXECUTABLE` example. The gate fails immediately at its status check, before reaching either root or writer checks. The passing label therefore does not demonstrate rejection of pending writers at an otherwise valid proposed freeze.

These gaps do not change the verified 214/128/235 counts, but they overstate the claimed mutation coverage.

**Required repair:** add isolated mutations for each named condition. In particular, use a proposed-status fixture with the other prerequisites satisfied so the pending-writer control reaches the writer assertion, and require the complete validator/schema path to reject each mutation.

## Prior-finding closure and checks that passed

- **Review-02 CRITICAL-01:** the split-phase authorization order and one-way proposed/review/final/ledger references are constructible as synthetic workflow fixtures. All nine workflow artifacts and five input files matched their external hashes; all nine artifacts were independently confirmed to be canonical compact JSON plus LF. The validator executed the transition and listed mutation controls successfully. CRITICAL-01 above is a separate real-schema blocker.
- **Review-02 IMPORTANT-01:** closed. The accepted 47-file baseline, 214 existing inputs, 128-file import closure, all 21 production files and previous ten omissions, 21 pending writers, and 235-file execution target revalidated. All 58 router-evidence files matched. Omissions and unknown additions are normative rejection conditions.
- **Review-02 MINOR-01:** closed for retained artifacts. Exactly 12 real retained artifacts exist, including `TokenA.json` and `TokenB.json`; all file/ABI/zero-linked template hashes matched. All 12 execution records are null/`PENDING_IMPLEMENTATION_BUILD`, `validatedCurrentBuildArtifacts=0`, and no current `protocol/out` build or retained `MockERC20.json` existence is claimed.
- The schema itself is valid Draft 2020-12 and the non-executable example validates with RFC3339 checking. The defect is the real-status transition, not example parseability.
- All 39 exact stages, 37 public calldata records and two private reveal-hash records, nonces/dependencies/zero values, CREATE/CREATE2 addresses, hook flags, function/deployment re-encoding, request/plan/row hashes, payout/removal min-out arithmetic, and the 900-second relation passed.
- The resolved five-field Universal Router fixtures remain binding: two positive and five negative fixtures passed exact byte/hash checks. Descriptor-held locking, operation-specific payout oracles, observation duration, reveal secrecy/canaries, and strict RPC validation rules remain preserved.
- All 21 Writer A/B paths remain absent. The coordinator final execution manifest, real proposed manifest, acceptance ledger, and four writer review files also remain absent.

## Required decision

Return the design for repair of **CRITICAL-01, IMPORTANT-01, and MINOR-01**. **Writer A and Writer B may not start.** A fresh independent review must bind the repaired real schema and design-freeze bytes before dispatch. HOOK-6 final integrated acceptance, writer implementation/parser checks, current rebuilds, four writer reviews, real manifests/ledger, fork/preflight/simulation, explicit broadcast authorization, receipts/readbacks/finality, publication, and submission remain separate later gates.
