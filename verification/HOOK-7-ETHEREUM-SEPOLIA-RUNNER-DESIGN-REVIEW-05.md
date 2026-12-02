# HOOK-7 Ethereum Sepolia runner independent design review 05

## Verdict

**FAIL — 0 CRITICAL, 0 IMPORTANT, 1 MINOR.**

**Writer A and Writer B may not start.** All three review-04 findings are repaired, both retained validators reproduce PASS, and the real freeze is complete and reproducible. One new normative schema-version contradiction remains. A fresh independent design review is required after that contradiction is repaired and the affected frozen artifacts are regenerated.

## External design-freeze binding

I independently recomputed the canonical 279-member array, sorted by UTF-8 path bytes, and hashed its compact UTF-8 JSON serialization without a trailing LF. The result is:

`fef4e1eff7f866bcca1b7407521b25aba9d8aede3e36ccd933aa7a0d14d8897e`

This equals the root in `design-freeze-05.json`. Every recorded member hash matched the current exact file bytes. The member set exactly equals the required union of design/example/schema/inventory/validator/static reports, router and production evidence, all 214 inventory files, the fixture index, and every indexed workflow artifact/input. Paths are ordered and unique; the freeze record and freeze-validation report are not members, and the real root occurs in no freeze member.

```json
{
  "schema": "ensemblelp.ethereum-sepolia.design-review-binding.v5",
  "verdict": "FAIL",
  "review": "design",
  "designFreezeRootSha256": "fef4e1eff7f866bcca1b7407521b25aba9d8aede3e36ccd933aa7a0d14d8897e",
  "design05Path": "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-05.md",
  "design05Sha256": "93e44bc41833da6eb6075077dcb0157430c1bbf725e947884361c2606603eafd",
  "example05Sha256": "eac2a5f4976f17e5b45b4f4cbd33dbcbd7069357b1d36e8ecdec3d43671c9453",
  "schemaSha256": "8276fcc7b54f36819b510b78512b31e06d0ca9cbbeb9229820da95b1bac807eb",
  "sourceInventorySha256": "f298970c2f3af4b64c9e9b459f2ef7c1d89eeacb0e476c304ba9ac63cc338760",
  "validatorSha256": "8c17df4ebc637457d57ea47a7de6511ab66e57f13ebd7858db8726ac840bfab0",
  "validationReportSha256": "85ce62b087b332f597cd40794ec4fa40940243abffa37ef3a21c2c61ee168551",
  "validationReportRerunSha256": "85ce62b087b332f597cd40794ec4fa40940243abffa37ef3a21c2c61ee168551",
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

- Freeze record: `57f1d8eb50599f36ff050f1c5d487b00f64e0a57ba18ef694008a745cb2fa2fe`.
- Freeze-validation report: `ef1620af1f0075e8ed591688d48adfe39da9f4bc267f209a1cdecfc5d99d55d3`.
- Accepted 47-file production manifest: `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`.
- Router evidence manifest: `527e5951c305b84ac669fdcf8439fb89fcc1eaddb14d5d2f8de25b0bee995cd4`.

## Finding

### MINOR-01 — Design 05 requires freeze schema v5, but the normative validator and retained freeze use v4

**Locations:** design 05 line 104; `validate_design05.py` lines 423 and 448; `design-freeze-05.json` top-level `schema`.

Design 05 says the real record has `schema=ensemblelp.ethereum-sepolia.design-freeze.v5`. The retained record instead has `schema=ensemblelp.ethereum-sepolia.design-freeze.v4`, and `verify_freeze_document` and `write_freeze` both require/write that v4 value. Thus the retained freeze passes the executable validator but does not satisfy the design's explicit normative schema declaration.

This is a documentation/artifact consistency defect, not a root-computation or review-binding bypass: the v4 record is internally canonical and its independently recomputed root is correct. It nevertheless prevents a zero-finding PASS because two binding artifacts disagree on the required schema identifier.

**Required repair:** make the design, validator, and freeze record agree on one deliberate schema identifier, regenerate the affected static/freeze artifacts, and obtain a fresh independent review binding the resulting root.

## Review-04 finding closure and verified controls

- **Review-04 IMPORTANT-01 repaired:** the accepted fixture has four distinct review paths in exact required role order, and `reviewPaths` exactly equals the ordered writer-review paths. Each referenced document has the exact permitted keys, v5 review schema, role-correct `review`, PASS status and verdict, exact design/router/proposed/source-root/artifact-root bindings, and no forward binding. Independent full-path duplicate-path and swapped-role probes were rejected at `reviewPaths must contain four distinct paths` and `review role runnerSpec`, respectively.
- **Review-04 IMPORTANT-02 repaired:** the example's 21 ordered unique path/owner records exactly equal the inventory. I independently recomputed `9f986c352151ed9ec0d9cfa1a8384ebf843c20cb510c32fc3a92bf30591a27dc` from the example list itself. Replacement and duplication controls still rejected after recomputing the mutated pending root; owner mutation and root mismatch reached their intended ordered-record and example-list-root assertions.
- **Review-04 MINOR-01 repaired:** retained named controls now cover missing writer, manifest review status FAIL, referenced review status/verdict FAIL, and final proposed-hash/chain-ID value mutations. My independent repetitions all reached the intended error categories.
- Fresh static validation returned **707/707 PASS**. The freshly generated report was byte-identical to both retained static reports, SHA-256 `85ce62b087b332f597cd40794ec4fa40940243abffa37ef3a21c2c61ee168551`.
- Fresh freeze validation returned **9/9 PASS**. The reconstructed fresh report was byte-identical to the retained freeze report, SHA-256 `ef1620af1f0075e8ed591688d48adfe39da9f4bc267f209a1cdecfc5d99d55d3`.
- The pending, proposed-freeze, and accepted-for-execution schema branches remained mutually enforcing in independent omission/forbidden-field probes. Both complete real-shaped positives passed; their writer and current-artifact records use only fixture paths.
- The 47-file accepted baseline, 214 existing inputs, 128-file import closure, 235-file execution target, 12 artifacts, 39 exact stages, five-field router encoding, locking/payout/observation/secrecy/RPC controls remained validated. No synthetic reveal canary occurs in the public example/workflow bytes.
- All 21 actual Writer A/B paths remain absent, and none occurs as a writer path in either real-shaped fixture. No writer implementation or execution authorization is inferred from the synthetic fixtures.

## Scope and required decision

This review changed no repository file other than this report. The fresh static report was written only to the scratch directory. No design/source edit, Forge/Anvil run, Git operation, network call, wallet/Keychain access, signing, broadcast, publication, or submission occurred.

Repair MINOR-01 and obtain another independent review binding the new root. **Writer A and Writer B remain blocked until that review returns PASS with zero CRITICAL, IMPORTANT, or MINOR findings.** HOOK-6 final integrated acceptance and all implementation, review, rebuild, fork, simulation, broadcast, receipt, and finality gates remain separate later requirements.
