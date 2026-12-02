# Independent helper quality closure

**APPROVED — scoped strictly to the four helper/test files whose hashes are in `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-helper-final-final-manifest.json`.** The two requested boundary corrections passed independent public API/CLI checks, the full unittest suite passed, and the canonical fixture remained byte-identical. This is not product, economic, source-truth, deployment, factual-citation, license, or general security approval.

## Snapshot and verified runtime

The four source hashes matched the final manifest at review start and end:

| File | SHA-256 |
|---|---|
| `tools/audit_docs.py` | `37a1e309b20d55ec0b3cb5e128bf60d1531698927d416eb86bce8986dc313bcc` |
| `tools/math_fixture.py` | `5280a02dfe615ac1c906ab1ff2762d66c244eaaf011fbc121977d6bab83ab315` |
| `tools/tests/test_audit_docs.py` | `e3950e3dc471099fad4c609e7c4d2dfedd01afad0ea8dfe7afa5fbbd760fb1a3` |
| `tools/tests/test_math_fixture.py` | `ced9e02084c7b21e3f7670ea0aa701558791a35b531a7621c434ee0ba0576ee0` |

Canonical `research/integrator/math-fixture.json`: `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` before/after. Python runtime: **3.12.6**.

## Tests and focused evidence

- `python3 -m unittest discover -s tools/tests -v`: **54 tests, 54 unique, exit 0**. The current 51-name saved identity set is preserved exactly; the three additional current identities are the malformed-URL direct/API controls and vanishing-weight regression. Test modules collected: `test_audit_docs` 37, `test_math_fixture` 17. The manifest's reported test-identity hash was not reproduced from ordinary sorted or discovery-order `TestCase.id()` newline encodings, so this report relies on exact set comparison to the saved 51-name list plus live collection, rather than claiming the manifest digest was independently confirmed. No zero-test run occurred.
- Focused six-test rerun (vanishing weight, equal-score nonuniform prior, exact near-tie apportionment, malformed captured URL API and CLI, outside-root mapping CLI): **6 passed, exit 0**.
- `python3 -m tools.math_fixture`: exit 0; emitted **18 JSON keys / 1,347 bytes**, exactly byte-equal to the canonical fixture. Fixture hash unchanged.
- `python3 tools/audit_docs.py --workspace`: latest rerun **exit 0** over 119 Markdown documents; `fixture_problems: []` and `document_problems: []`. An earlier run during review returned exit 1 for `ARCHITECTURE.md:121` → missing `ALLOCATION.md`; on the later run the link issue was absent (the independent cause of its resolution was not inspected). This whole-workspace result is separate from the four-file owned-helper verdict.

### Independent public math API probes

- `bounded_exponential_weights([0,0], [0.9,0.1], 0.2, 0.1, 2)` returns `[0.9, 0.1]`: equal scores preserve a nonuniform prior.
- For the small positive roster case `scores=[0,0]`, `old_weights=[1e-30,0.999999999999999999999999999999]`, `eta=0.2`, `tau=0.1`, `loss_cap=2`, the public function raises `ValueError: rounded roster weight vanished; epoch requires failure`. A representable one-WAD positive member (`[1e-18,0.999999999999999999]`) passes unchanged, guarding against over-rejection.
- `apportion_wad([1,1,1.0000000000000000000000000000000000000001])` returned `[333333333333333333,333333333333333333,333333333333333334]`, matching an independently computed `Fraction` quota/remainder oracle and exact WAD total.
- Public aggregation/scoring controls accepted valid five-bin inputs and rejected wrong cardinality, non-finite input, and a sub-floor explicit reference with `ValueError`. `full_fixture_problems()` accepted the canonical fixture and rejected an independent `losses[0]` mutation as `derived_value_mismatch`.

### Independent public CLI controls

Copied only `tools/audit_docs.py` and the named canonical synthetic fixture to temporary scratch workspaces.

- Benign same-origin captured URL returned **0**, structured JSON, and no problems.
- Malformed captured target `https://[::1` returned **1**, structured JSON and no traceback; exact row was `invalid_upstream_link` with that target. A same-origin URL in the same document remained accepted, while `https://evil.invalid/path` remained rejected as `invalid_upstream_link`.
- An artifact-origin mapping of `../outside` returned **1**, structured `invalid_artifact_origin` JSON and no traceback, confirming escaping paths remain rejected rather than being read or crashing.

## Findings and boundary

No Critical, Important, or Minor helper finding was reproduced in this finite scoped review. Previous reports and their red snapshots were treated as historical context, not current acceptance evidence; the relevant current public cases were rerun. Scope covers only the four manifest-bound documentation/reference helpers and associated tests. It does not establish universal mathematical correctness, complete corpus health, semantic truth of documents, external reachability, protocol/product behavior, economics, source provenance, Solidity behavior, deployment readiness, or security audit approval.

## Write record

Created only `verification/HELPER-QUALITY-CLOSED.md` in the project. Created `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-final-closure-probes.py` for the independent focused probes. The four manifest-bound files and canonical fixture were not modified. No documentation/configuration repair was attempted.