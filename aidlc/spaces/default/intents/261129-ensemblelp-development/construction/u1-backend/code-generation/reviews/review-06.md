# U1 backend independent specification acceptance — literal curator IDs

**Verdict: PASS — U1 specification acceptance only.** This fresh review accepts the clarified literal-ID rule on the exact hash-bound snapshot below. Whitespace-only nonempty curator IDs are preserved byte-for-byte at the decoded JSON-string level in both public preview routes; empty strings remain invalid, and exact duplicates remain rejected. The corrected README no longer names a numbered review as current and does not claim specification approval. **A separate independent quality/security review remains required and is not granted by this PASS.**

## Scope and snapshot binding

Read the current source, tests, API contract, frontend/backend mapping, U1 design/plan/test instructions, source manifest, backend README, root README, and prior reviews 01–05. No source, tests, fixture, contract, mapping, README, instructions, or prior review was changed. This file is the only review artifact written. The workspace has no root Git metadata, so the review is bound to measured SHA-256 hashes, not a Git commit or diff.

The manifest's 16 source/test entries and the contract and canonical fixture (18 checks total) all match the current bytes: **18/18 matched**. Manifest itself: `1fc890a8137505d71cafd53257c099c00b549646e21a4d6209c240924aee3a84`.

| File | SHA-256 |
|---|---|
| `docs/development/API-CONTRACT.md` | `d225c41f8ed6ccee4e238d1b2ba6aec502f8988888c9fe26450eab932f7939a7` |
| `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/ensemblelp/api.py` | `e1212661b1dd1cab2352636610dd0f639bc6d07c750714b8dee3f68d65d986d1` |
| `backend/ensemblelp/calibration.py` | `22266fd957275c7390b5fabde886dab55fc0c98b11f0bd4b009023894460aba7` |
| `backend/ensemblelp/domain.py` | `76d6f32b21c04f1647b69b670d33a5f37e25d9ec7e632c6b508881b2bcea1221` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/requirements.txt` | `b16e51cf6d62b51dcf35f6369f94aea0a797a5272937269ed5f53f4dae9b4f42` |
| `backend/requirements.lock.txt` | `7f23b4e9aa04e4a7ac53de9e9f6e3f65b1e8842ab16aee28fb464d902b67b45c` |
| `backend/README.md` | `9b07814e5a44009f00252ee9c34df27c31ef2e6ebe410c43501a75613a68f75a` |
| `backend/tests/test_api.py` | `6b5975d33c90046dd6e63f0e630db9727ca2f29a855763c7c9b499bf3288fbe8` |
| `backend/tests/test_calibration.py` | `700495bd0feba586d7bd618774508d66a92dcbaad9ad6bc51805fbb950beaa4c` |
| `backend/tests/test_calibration_boundaries.py` | `69b81383f684d9bc4509e65eed1b848d83589e8989bec90d4fd969a26b2785f6` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `906ba5853e3ed7697b1b7e6ac4425a6d5dbb64d12d5afd8dd5b70ff96fe28ccc` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `6ec12e578aff39438ddf5965d717dcbc20e864929ee5b73db9c1cc24acccbe11` |
| `backend/tests/test_forecast_validation.py` | `de85bd7521fe34d0f7eba3ca10a9e7bdbef4269a81a856a6ca9d4b361a2e2d27` |
| `docs/FRONTEND-BACKEND-MAPPING.md` | `c931750d398737ae46730843a6784c866b463a5dabee535927bb621d0f0945cb` |
| `MATH.md` | `9eb78791160ce7b0a70e2c7b2773d2f228e7b5519775e5f0df8bf65b37e6ebba` |
| `DEVELOPMENT.md` | `0a14998a32851be994097dbe9df640e4ea8e931719aa14c41656268c7850a79a` |
| `PRD.md` | `d06c268e59a71b0b7a2e21a0eaed97bebdad510cd5b273296cd06190569a306b` |
| U1 functional design | `119f60ea2f24c5ed4853cde9b5fa5f38222ed4b8481836f644d60fbc7852a987` |
| U1 code-generation plan | `ad92f6669ff0d9dc096cec15f93170985402d53a4c3741e2ac65ee837a5d3e29` |
| U1 unit-test instructions | `2a92445d560fafffc4429d261d8f8ffba2f2c667afe94df8185cc267d2080b44` |
| `source-manifest.json` | `1fc890a8137505d71cafd53257c099c00b549646e21a4d6209c240924aee3a84` |
| Prior `reviews/review-05.md` | `36c32f5a80350650c42c87f6bd07e981a0c1509ffb5ec9ebf544905fa5bbcb12` |

## Independent public endpoint results

Raw JSON requests were sent to the public FastAPI `TestClient` routes with `raise_server_exceptions=False`; raw ASCII JSON used `ensure_ascii=True`. Every successful response below was ASCII-only JSON and parsed successfully.

- Forecast and calibration accepted IDs consisting only of spaces (`"   "`), tabs (`"\\t\\t"`), newline/tab (`"\\n\\t\\n"`), and mixed spaces/tabs/newlines. Each returned HTTP 200 and the decoded ID exactly as submitted; neither route trims or normalizes it.
- For each whitespace case, the forecast `preview_digest` exactly matched independently computed SHA-256 over canonical compact, sorted-key, `ensure_ascii=True` JSON of the original request. An additional ID containing `café`, a non-BMP test-tube character, newline, tab and NUL also returned 200 with the exact ID and independently matching digest (`6756256d4faf85a3c573261d3c2cec6ee96318eb909acfc24ae1dfe85bfab363`).
- Separate `café`, non-BMP, and escaped lone-surrogate IDs each returned 200 from both endpoints, preserved the exact decoded ID, and rendered ASCII-safe JSON; the forecast digests matched the independently canonicalized original payload.
- Empty forecast ID returned HTTP 400 `INVALID_SCHEMA`, `fields=["forecasts.0.curator_id"]`; empty calibration ID returned HTTP 400 `INVALID_SCHEMA`, `fields=["predictions.0.curator_id"]`.
- Duplicate whitespace-only IDs (spaces in forecast; tab in calibration) returned HTTP 400 `DUPLICATE_CURATOR` with the second ID's indexed field path. Thus literal preservation does not disable uniqueness validation.

## Prior acceptance requirements rechecked

- **Tests:** `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **58 passed**. `python -m unittest discover -s tools/tests -v` — exit 0, **55 tests passed**.
- **Dependency lock:** `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0; `backend/.venv/bin/python -m pip check` — exit 0, `No broken requirements found`. Independent installed-distribution audit found **24 expected, 24 exact**, no missing or mismatched versions.
- **Aggregation/WAD:** repeating-decimal public forecast returned `aggregate_q` exactly rendered from `aggregate_q_wad`; WAD entries summed to `1000000000000000000`.
- **Calibration numeric behavior:** independent 100-digit Decimal oracle on public calibration input agreed with scores/losses to maximum absolute difference `1.413421189562996988428018108E-62`; updated WAD values matched and summed to `10^18`. Public `tau=0`, `tau=1`, equal-loss nonuniform prior, and extreme finite eta cases returned 200 with defined output and exact WAD totals. Unequal-loss extreme-eta request returned the lower-loss-dominant `["999999999999999999", "1"]` WAD weights.
- **Demo/fixture:** health and demo returned 200; repeated demo response bytes were identical. Initial/changed target centre remained `0.3` / `0.35`; execution remained `NOT_ATTEMPTED`, observation `NOT_STARTED`, economics `UNAVAILABLE`, with null transaction and empty actual-position/liquidity arrays. Mutating only the synthetic observation in memory changed returned observation, scores, losses and updated weights; the canonical fixture bytes/hash were unchanged. Synthetic explanation and named capabilities/closed integration gates remain present.
- **Error envelope:** malformed JSON and invalid UTF-8 returned structured ASCII-safe 400 `INVALID_JSON` on both endpoints. Root-array calibration, duplicate curator, wrong bin count, bad weight sum, and bad observation sum returned structured 400 envelopes with the expected allowed codes and nonempty usable field arrays. No HTTP 500 was observed.
- **Scope/boundaries:** reviewed source and docs continue to characterize the service as local/synthetic; no chain, wallet, external provider, transaction or economic-result path is implemented or claimed.

## README traceability

`backend/README.md:68` now points to the reviews directory and says the latest hash-bound completed review governs; it does not designate review-03 or another numbered report as current. Historical RED/GREEN entries and prior run counts are labeled as execution receipts/history, and the README explicitly says they are not specification or quality approval. The root README continues to state that this is a researched specification, not an implemented/deployed product; no current review pointer or approval claim was found. Current `backend/README.md` SHA-256 is recorded above.

## Commands and results

Run from `/Users/aaryanguglani/Projects/ensemble-lp`:

- `backend/.venv/bin/python -m pytest backend/tests -q` — **58 passed**, exit 0.
- `python -m unittest discover -s tools/tests -v` — **55 passed**, exit 0.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt && backend/.venv/bin/python -m pip check` — exit 0; no broken requirements.
- Independent lock audit — **24/24 exact**.
- Independent manifest hash check — **18/18 source/test/contract/fixture entries matched**; other review-surface hashes were measured and listed above.
- Public raw-JSON whitespace, empty, duplicate, Unicode, surrogate, and digest probes — results above; all expected statuses, literal IDs, error envelopes and digest bytes verified.
- Public WAD/calibration oracle, tau/extreme eta, demo mutation/determinism, malformed JSON/UTF-8 and error-envelope probes — results above.
- `git rev-parse --show-toplevel` — exit 128, `fatal: not a git repository`; no repository-root Git metadata is present.

**Disposition:** clarified U1 specification accepted on the exact snapshot and manifest above. This PASS is not quality/security approval; the independent quality/security review remains a separate required gate.
