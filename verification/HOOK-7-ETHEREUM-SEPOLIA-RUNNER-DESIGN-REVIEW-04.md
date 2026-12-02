# HOOK-7 Ethereum Sepolia runner independent design review 04

## Verdict

**FAIL — 0 CRITICAL, 2 IMPORTANT, 1 MINOR.**

**Writer A and Writer B may not start.** Review 03's three findings are repaired, and both retained validators reproduce PASS, but the full schema-plus-cross-field path still accepts two invalid manifest constructions. A further fresh independent design review is required after repair.

## External design-freeze binding

I independently recomputed the canonical 279-member array, sorted by UTF-8 path bytes, and hashed its compact UTF-8 JSON serialization without a trailing LF. The result is:

`a6b5519667283ffd467ee5fcda000fba2e4a082d1849f3f9bfa3a7e00967857c`

This equals the root in `design-freeze-04.json`. Every recorded member hash matched the current exact file bytes. The member set exactly equals the required union of design/example/schema/inventory/validator/static reports, router and production evidence, all 214 inventory files, the fixture index, and all 55 indexed workflow artifacts/inputs. Thus all 56 files under `workflow/` are covered when the separately required fixture index is included. Neither the freeze record nor its validation report is a member, and the real root occurs in no freeze member.

```json
{
  "schema": "ensemblelp.ethereum-sepolia.design-review-binding.v4",
  "verdict": "FAIL",
  "review": "design",
  "designFreezeRootSha256": "a6b5519667283ffd467ee5fcda000fba2e4a082d1849f3f9bfa3a7e00967857c",
  "design04Path": "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-04.md",
  "design04Sha256": "eba19a62d29a1ddd4fe4b29f7ac8442284315ae4ea8b33fc8027d02c0600cbc5",
  "example04Sha256": "9d7ca778a5f2449a383e776f60b53246c4c1412887dad210637095310f80ab4b",
  "schemaSha256": "58fcafd3d3e663500673f696b6a6f17201830556d9cb25964b863e237b02b1f5",
  "sourceInventorySha256": "39326e18046efeac991b3bdb0f68ee8b2b20a7d8b7c3bf26c3feb4467aff7f25",
  "validatorSha256": "790a6fb1aa7ebddb1c54ed81a846be23977ff7613089417b9497ec0df2521464",
  "validationReportSha256": "af6e7d4171966a8148f70511b837a84c22acc9a7a24bb02359e6ded2bd0c4376",
  "validationReportRerunSha256": "af6e7d4171966a8148f70511b837a84c22acc9a7a24bb02359e6ded2bd0c4376",
  "existingSourceSetRootSha256": "c5221bb91291ba1b20ab890c0c9dd998e594dd8e20e46d7d5bd6e91a850310b2",
  "retainedArtifactSetRootSha256": "2e549db3a01a6cd476435f437e56807ed5cd8b45f0e74668408a7a808d3f2658",
  "routerAbiResolutionSha256": "c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6",
  "pendingWriterFilesRootSha256": "9f986c352151ed9ec0d9cfa1a8384ebf843c20cb510c32fc3a92bf30591a27dc",
  "bindsProposedManifest": false,
  "proposedManifestSha256": null,
  "bindsFinalExecutionManifest": false,
  "finalExecutionManifestSha256": null
}
```

Other reviewed exact-byte hashes:

- Freeze record: `831b75db63c0f146f597e7e7487d50fb39acbdc85ba061983215973432f2fabd`.
- Freeze-validation report: `037c8de246bffc2df56f3468a1d19c460586b87e40173f7521f9b0aaee1df250`.

## Findings

### IMPORTANT-01 — Accepted review paths are neither role-bound nor required to be distinct

**Locations:** `validate_design04.py` lines 343-352; `manifest-schema.json` `$defs.acceptedForExecutionState` and `$defs.passingWriterReviewPath`; design 04 lines 76-82.

The accepted-state loop checks each named `writerReviews` record's PASS status and then checks the referenced document's verdict, proposed hash, and roots. It never checks that `review_doc["review"]` equals the manifest role, never requires four distinct review paths, and never ties `writerReviews` to the separate unique `reviewPaths` array.

I applied two in-memory mutations to the otherwise valid full accepted fixture and ran `validate_manifest_complete`:

1. Point all four roles to the existing `reviews/runnerSpec.json`: **ACCEPTED**.
2. Swap only the runnerSpec and runnerQuality paths: **ACCEPTED**.

Consequently, one runner-specification review can satisfy all four purported review slots, and swapped review roles also pass. This does not establish the required runner-specification, runner-quality, Solidity-specification, and Solidity-quality review sequence.

**Required repair:** require four distinct role-correct review documents; check each document's `review`, schema, PASS status/verdict, design/router bindings, proposed hash, roots, and forbidden forward bindings; require the paths to agree with `reviewPaths`. Add full-path duplicate-path and swapped-role negative controls.

### IMPORTANT-02 — The example's pending-writer list is not bound to its path root or inventory

**Locations:** `validate_design04.py` lines 291-301 and 560-565; `manifest-schema.json` `$defs.nonExecutableExampleState`; design 04 lines 47-57 and 151-166.

The validator checks the inventory's pending paths against the exact Writer A/B set, but for the example it checks only that `pendingWriterFiles` is a 21-item list with null hashes and pending statuses. `pendingWriterFilesRootSha256` is compared with the root computed from the **inventory** paths, not recomputed from the example's own list. The schema also does not require unique pending-list items.

Starting from the valid example while leaving its root unchanged, the complete schema-plus-cross-field path produced these results:

- Replace one pending path with `synthetic/not-a-writer.txt`: **ACCEPTED**.
- Duplicate the first pending path over the second: **ACCEPTED**.
- Swap only the first entry's owner: **ACCEPTED**.

The retained example currently matches the inventory exactly, but the normative validation path does not enforce that requirement and accepts a list inconsistent with its own binding root.

**Required repair:** require the example's ordered path/owner records to equal the inventory's exact 21-writer set, require uniqueness, and recompute `pendingWriterFilesRootSha256` from the example list itself. Add replacement, duplication, owner-mutation, and root-mismatch controls.

### MINOR-01 — Three negative-mutation claims remain absent from the retained validator

**Locations:** design 04 line 88; `validate_design04.py` lines 577-606; static-report check labels.

Design 04 says the validator executes negative mutations for missing writers, accepted-review failure, and final-binding omission/mutation. The retained 681-check report contains pending-writer values, accepted-review omission, and `finalizedFrom` omission controls, but no missing-writer control, no accepted-review-FAIL control, and no final-binding value-mutation control.

My additional probes confirmed that the current implementation rejects a missing writer, `writerReviews.runnerSpec.status=FAIL`, a mutated `finalizedFrom.proposedManifestSha256`, and a mutated final chain ID. The defect is therefore the false coverage claim and absent retained regressions, not non-executable rejection logic.

**Required repair:** add named full-path controls for each claimed mutation and require their intended error categories, or narrow the design's coverage claim.

## Review-03 finding closure and verified controls

- **Review-03 CRITICAL-01 repaired:** the full synthetic `PROPOSED_FREEZE` and `ACCEPTED_FOR_EXECUTION` positives both pass Draft 2020-12 and cross-field validation. Each has 21 implemented fixture writer entries with real file hashes, 12 current fixture artifacts with all four hashes, non-null source/artifact roots, completed design and HOOK-6 fixture states, and no pending placeholders. The accepted fixture additionally has four PASS review records, a valid proposed back-reference, and the required final bindings.
- **Review-03 IMPORTANT-01 repaired:** the real freeze is canonical, acyclic, complete, and independently reproducible as bound above. Positive verification and member-omission, member-byte, recorded-hash, root, unknown-member, and self-member controls all reached their intended assertions.
- **Review-03 MINOR-01's three named controls repaired:** accepted-47 omission reached `accepted-47 omission: MATH.md`; the pending-example non-null root reached `pending execution root assertion`; and the otherwise valid proposed fixture with pending writers reached `writer implementation assertion: pending writer` rather than an early status error.
- Fresh static validation returned **681/681 PASS**. Its newly generated report was byte-identical to both retained static reports, SHA-256 `af6e7d4171966a8148f70511b837a84c22acc9a7a24bb02359e6ded2bd0c4376`.
- Fresh freeze validation returned **9/9 PASS**. The report reconstructed from that run was byte-identical to the retained freeze report, SHA-256 `037c8de246bffc2df56f3468a1d19c460586b87e40173f7521f9b0aaee1df250`.
- The 47-file accepted baseline, 214 existing inputs, 128-file import closure, 235-file execution target, 39 exact stages, five-field router encoding, payout/removal oracles, 900-second relation, locking/RPC rules, and reveal-hash shapes remained validated. A separate scan of the example and every workflow file found neither synthetic reveal canary.
- All 21 actual Writer A/B paths remain absent. No writer implementation or execution authorization is inferred from the synthetic fixtures.

## Scope and required decision

This review changed no repository file other than this report. The fresh static report was written only to the scratch directory. No design/source edit, Forge/Anvil run, Git operation, network call, wallet/Keychain access, signing, broadcast, publication, or submission occurred.

Repair IMPORTANT-01, IMPORTANT-02, and MINOR-01, regenerate the affected static/freeze artifacts, and obtain another independent review binding the new root. **Writer A and Writer B remain blocked until that review returns PASS with zero CRITICAL, IMPORTANT, or MINOR findings.** HOOK-6 final integrated acceptance and all implementation, review, rebuild, fork, simulation, broadcast, receipt, and finality gates remain separate later requirements.
