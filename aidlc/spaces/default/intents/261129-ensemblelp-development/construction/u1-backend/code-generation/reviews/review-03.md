# U1 backend independent specification review — final routine gate

**Verdict: REQUEST_CHANGES**

Fresh read-only review of the exact snapshot below against the frozen U1 API contract, development plan, U1 design, and retained reviews. One reproducible validation-path HTTP 500 remains. No implementation, tests, fixture, or other documentation were changed; this report is the only file written. The checkout has no root `.git` metadata, so this report is bound to measured file hashes rather than a Git revision/diff.

## Hash-bound review surface

SHA-256 measured from current bytes during this review:

| File | SHA-256 |
|---|---|
| `docs/development/API-CONTRACT.md` | `df644844aa9f995338dab67122b7ad8f641ae954a94ebb55d3338590ea489d8b` |
| `DEVELOPMENT.md` | `0a14998a32851be994097dbe9df640e4ea8e931719aa14c41656268c7850a79a` |
| `MATH.md` | `9eb78791160ce7b0a70e2c7b2773d2f228e7b5519775e5f0df8bf65b37e6ebba` |
| `PRD.md` | `d06c268e59a71b0b7a2e21a0eaed97bebdad510cd5b273296cd06190569a306b` |
| `docs/CONTRACTS.md` | `002594b42a23dac6c6a7a3b724b90932024bb926d2a8d3c9069f63c1ccaea7ee` |
| `docs/ALLOCATION.md` | `c1d55ee1df5987eb0dd0111d7bbc5cb222c9d22e536aa7f5e96a0613942e756b` |
| `docs/FRONTEND-BACKEND-MAPPING.md` | `3df016734a8b59f2dc1c94d6ce100faae28ccaa231ba3402bde98643a9994261` |
| `aidlc/.../functional-design/functional-design.md` | `119f60ea2f24c5ed4853cde9b5fa5f38222ed4b8481836f644d60fbc7852a987` |
| `aidlc/.../code-generation/code-generation-plan.md` | `ad92f6669ff0d9dc096cec15f93170985402d53a4c3741e2ac65ee837a5d3e29` |
| `aidlc/.../code-generation/unit-test-instructions.md` | `2a92445d560fafffc4429d261d8f8ffba2f2c667afe94df8185cc267d2080b44` |
| Prior review `.../reviews/review-01.md` | `ee53a1b7e7e2729133412706570dc85ad0b416f806d2e24b2baf6044a595dacd` |
| Prior review `.../reviews/review-02.md` | `80297264be938ec2a4a9e55036935be7b9011dee2b02fe453d75964ce5b2c2bc` |
| `backend/ensemblelp/api.py` | `37d5184ccb3ea4fbd0265a0451a10d20cfdad53158ac046633994d0da1c7c185` |
| `backend/ensemblelp/domain.py` | `c6b567a484a8cd614b30e061f113d7cdff2a71d28d7e085cef31e31fc9fc0a12` |
| `backend/ensemblelp/calibration.py` | `d16f84349f131d56ed70f0c662bd6cc508e5ef62ebe80d00c864efa04aac8b60` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/tests/test_api.py` | `6b5975d33c90046dd6e63f0e630db9727ca2f29a855763c7c9b499bf3288fbe8` |
| `backend/tests/test_calibration.py` | `700495bd0feba586d7bd618774508d66a92dcbaad9ad6bc51805fbb950beaa4c` |
| `backend/tests/test_calibration_boundaries.py` | `69b81383f684d9bc4509e65eed1b848d83589e8989bec90d4fd969a26b2785f6` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `b3b46503198dcb561744d7751c9d59ec9ae2a6d0949663c34ec46de44c29849e` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `a00e3968864ec0e95b7336e339344d52abba10abf5c55fd7a1961262badb45ac` |
| `backend/tests/test_forecast_validation.py` | `bf3e3e5a2535cd8f310098471fc72094f7e4bb55af982c28d4f47ab3b6cd38ae` |
| `backend/requirements.txt` | `b16e51cf6d62b51dcf35f6369f94aea0a797a5272937269ed5f53f4dae9b4f42` |
| `backend/requirements.lock.txt` | `7f23b4e9aa04e4a7ac53de9e9f6e3f65b1e8842ab16aee28fb464d902b67b45c` |
| `backend/README.md` | `04fb31d07cb4a1f13dfd946d6fcc99fd5e763bb6f045eb0f1bb85641cbcee6e0` |
| Canonical `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |

## Findings

1. **P1 — Finite but out-of-domain decimal magnitudes escape validation as HTTP 500.** `backend/ensemblelp/domain.py:115-120` sums accepted forecast weights using the ambient Decimal context; `backend/ensemblelp/calibration.py:57-59` does the same for prior weights. `parse_decimal` accepts these finite exponent forms at `domain.py:65-77`, while endpoint handlers catch `RequestError` and `ValueError`, not `decimal.Overflow` (`api.py:103-112`, `123-126`). Contract §1 says domain validation uses HTTP 400 and reserves 500 for unexpected server failures. These are user-input domain failures, not unexpected server faults.

   Exact public reproductions, run with `TestClient(app, raise_server_exceptions=False)`:

   **Forecast** — `POST /api/v1/forecast/preview`, JSON:
   ```json
   {"schema_version":1,"forecasts":[
     {"curator_id":"a","q":["0.1","0.2","0.4","0.2","0.1"],"weight":"9.9e999999999999999999"},
     {"curator_id":"b","q":["0.1","0.2","0.4","0.2","0.1"],"weight":"9.9e999999999999999999"}
   ]}
   ```
   Observed: `500 Internal Server Error` (plain body `Internal Server Error`); direct `validate_forecasts(payload)` raises `decimal.Overflow` while checking the weight sum. Expected: structured HTTP 400 `INVALID_WEIGHT` with a usable `fields` path.

   **Calibration** — `POST /api/v1/calibration/preview`, JSON:
   ```json
   {"schema_version":1,
     "predictions":[
       {"curator_id":"a","q":["0.1","0.2","0.4","0.2","0.1"]},
       {"curator_id":"b","q":["0.1","0.2","0.4","0.2","0.1"]}],
     "observed":["0.2","0.2","0.2","0.2","0.2"],
     "reference":["0.2","0.2","0.2","0.2","0.2"],
     "prior_weights":["9.9e999999999999999999","9.9e999999999999999999"],
     "eta":"0.2","tau":"0.01","loss_cap":"2"}
   ```
   Observed: `500 Internal Server Error`; direct `calculate_calibration(payload)` raises `decimal.Overflow` while checking prior sum. Expected: structured HTTP 400 `INVALID_WEIGHT`.

   Fix by making finite decimal parsing and subsequent comparisons/sums safe for the documented input domain (for example, exact rational comparison or explicit magnitude bounds mapped to the specified validation error); do not merely add a broad catch that hides arithmetic defects. Add both regressions through the public endpoints and assert status, allowed code, nonempty path array, and absence of 500.

## Re-review checklist and dispositions

- **Prior review-01 fixes:** independently exercised. Repeating weighted aggregate returns matching canonical decimal/WAD pairs and WAD sum `1000000000000000000`; smallest allowed q lane `0.000001` returns `1000000000000` WAD. Duplicate IDs, wrong q cardinality, malformed JSON, invalid weight sum, and calibration invalid observation / bad prior / bad q paths returned structured 400s with the expected codes and nonempty field arrays. Scalar/array forecast JSON roots also return structured `INVALID_SCHEMA` 400s.
- **Demo and fixture:** `GET /api/v1/health` and `/api/v1/demo` returned 200. Demo targets were initial centre `0.3`, changed centre `0.35`; execution remained `NOT_ATTEMPTED` / `NOT_STARTED` / `UNAVAILABLE` with null transaction and empty actual arrays. Patched only the observed fixture input: calibration observation, score, and updated WAD weights changed on the demo response. Its observation explanation and five values are synthetic; named local capabilities and closed gates were present. Canonical fixture is returned unmodified.
- **Calibration mathematics:** independent 100-digit Decimal oracle agreed with reported scores/losses and updated weights within WAD rounding for nonuniform priors. `tau=0`, `tau=1`, equal/unequal losses, positive and negative saturated products, the review-02 finite exponent request, and nonuniform prior behavior returned HTTP 200 and WAD sum exactly `10^18` in the exercised cases. The second-repair exponent-boundary request returned WAD strings `["999999999999999999", "1"]`; no new fallback-result defect reproduced in these probes.
- **Lock/documentation:** documented install uses `backend/requirements.lock.txt`. `pip install -r backend/requirements.lock.txt` exited 0; `pip check` reported no broken requirements. All 24 locked package versions matched installed distribution metadata. Current README counts are explicitly marked as historical where older and followed by coordinator’s post-repair receipts (36 backend, 55 helper tests); they do not present the older run as the current count.
- **Scope and claims:** no chain client, wallet, transaction submission, external API, or economic-result path found in U1. Health/demo/preview payloads and README preserve the synthetic-only and unavailable boundaries; no chain or financial claim regression found.

## Commands and results

From `/Users/aaryanguglani/Projects/ensemble-lp`:

- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **36 passed**.
- `backend/.venv/bin/python -m unittest discover -s tools/tests -v` — exit 0, **55 passed**.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0.
- `backend/.venv/bin/python -m pip check` — exit 0, `No broken requirements found`.
- Installed-vs-lock metadata audit — **24/24** versions matched; no missing/mismatched locked distributions.
- Fresh public `TestClient` probes and independent calibration calculation — results as described above; the two oversized-weight reproductions returned 500.
- `shasum -a 256` over all listed implementation, test, documentation, dependency and fixture files — hashes recorded above.

**Disposition:** do not accept U1 on this snapshot. Fix the reproducible weight-sum overflow and add the public regressions; then obtain a fresh review bound to the repaired hashes. All prior-review repairs checked here otherwise remained working.