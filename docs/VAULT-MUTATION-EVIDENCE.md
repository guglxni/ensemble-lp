# Vault mutation evidence hashes

Recomputed on commit `35131ec6a2e694b5a71e173ad67e9d20686aedc2` from the file bytes in git. Nothing in the mutation corpus, the manifests, or the summary was edited to force these numbers to agree.

## What a reviewer should trust

Trust the retained file `demo/vault/mutation-report.json`.

| Item | Value |
|---|---|
| Git blob | `8f8c929df1f915eb18480a081aec6fbfb3f9ee84` |
| Introducing commit | `fcc69bb79ea1ee1994c8769ad95917c9b0bd6d5a` |
| SHA-256 of the file bytes | `660f27da8e9fb24d200dc5f41fea66d26d058a5f1158cd55f6af0d9066fbddaf` |
| Size | 11,773,666 bytes |
| `generatedCases` / `attemptedCases` / `executedCases` | 14,708 / 14,708 / 14,708 |
| `skippedCases` | 0 |
| Distinct `category` values | 190 |

That blob is the only committed version of the path. Its SHA-256 is `660f27da8e9fb24d200dc5f41fea66d26d058a5f1158cd55f6af0d9066fbddaf`.

`demo/vault/final-verification-summary.json` records the same mutation-report hash and the same 14,708 counts. The summary file itself hashes to `2152dc4f03e0f05c9cfb84387f1dffe48c9187661c23b95876e25a7fcca708f5`.

## What does not describe the retained file

`verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-06.json` binds `demo/vault/mutation-report.json` to `9ac1027ad2e8aa7226af082ea6835c1b1e46b352ce1f4014cdf1e9cc0205125a`. That digest is not the hash of the retained file. The same digest is quoted in `verification/HOOK-6-VAULT-DEMO-TOOLING-REPAIR-04.md`. It does not appear as the content of `demo/vault/mutation-report.json` in this commit.

Manifest 06 is a broader mismatch, not a one-file typo. Of its 91 bound paths, 35 match the current tree, 55 do not, and `demo/vault/adversarial-repair-04.log` is absent. Its status remains `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`.

`verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-07.json` binds the mutation report to `660f27da8e9fb24d200dc5f41fea66d26d058a5f1158cd55f6af0d9066fbddaf`, which matches the retained file, and it binds the summary file to the hash above, which also matches. Manifest 07 is still not a description of the whole tree. These eight of its 21 paths differ from the current bytes:

- `demo/vault-replay/evidence.json`
- `demo/vault-replay/replay-report.json`
- `demo/vault/core-demo-tests.log`
- `demo/vault/evidence.json`
- `demo/vault/python-helpers.log`
- `tools/vault_demo/README.txt`
- `tools/vault_demo/local_vault_demo.py`
- `tools/vault_demo/test_local_vault_demo.py`

Manifest 07's status is also `IMPLEMENTED_PENDING_INDEPENDENT_REVIEW`. The summary's `independentReview` fields are `PENDING_FRESH_INDEPENDENT_REVIEW`. No final integrated-demo review is closed by this note.

Older writeups, including repair 01, quote 13,608 cases for an earlier report. Those historical sentences were left in place. They are records of that earlier report, not the hash of the file in the tree.
