# U1 backend independent quality/security review — exact accepted snapshot

**Verdict: REQUEST_CHANGES.** One reproducible public-input arithmetic failure returns HTTP 500 instead of a structured validation response. The issue is limited to this synthetic local API, but it is a correctness and input-validation defect that must be fixed before local U1 quality/security acceptance. No source, tests, fixture, contract, mapping, README, or manifest was changed; this report is the only file written.

This review is limited to local U1 quality/security. It is not protocol deployment approval, economic safety, a full penetration test, or production readiness.

## Scope and snapshot binding

Reviewed the source and test files named by `source-manifest.json`, `backend/requirements.txt`, `backend/requirements.lock.txt`, `README.md`, the API contract, frontend/backend mapping, canonical math fixture, and `reviews/review-06.md`. Specification review-06 is treated as a separate PASS, not quality approval. There is no Git metadata at the workspace root; this review is bound to hashes.

Current manifest SHA-256 is **`1fc890a8137505d71cafd53257c099c00b549646e21a4d6209c240924aee3a84`**, exactly the manifest hash recorded by review-06. I independently recomputed every source/test/contract/fixture hash: **18/18 matched**. Current review-06 SHA-256: `59d48c3b049c89a41b118eaa6461aec9becd5cc7b006c2eeb7eab567db44fbd5`.

| Manifest-bound file | Current SHA-256 |
|---|---|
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
| `docs/development/API-CONTRACT.md` | `d225c41f8ed6ccee4e238d1b2ba6aec502f8988888c9fe26450eab932f7939a7` |
| `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |

Other reviewed snapshot context: `docs/FRONTEND-BACKEND-MAPPING.md` SHA-256 `c931750d398737ae46730843a6784c866b463a5dabee535927bb621d0f0945cb`; root `README.md` SHA-256 `ab8ffde6d22da7407740b3947213a2a15b589c17e54ddcf1fd446f77ca50af30`.

## Required change

### Important — accepted finite calibration parameter can crash into HTTP 500

**Location:** `backend/ensemblelp/calibration.py:65-73, 81`; public error handling is in `backend/ensemblelp/api.py:128-140`.

**Reproduced behavior:** `parse_decimal` accepts `loss_cap="1e999999999"` as a finite decimal. At line 81, evaluating `-cap` under the ambient Decimal context raises `decimal.Overflow` before the calibration precision context is entered. The public endpoint catches `RequestError` and `ValueError`, not this Decimal exception, and returns `500 Internal Server Error`. This short string is within the accepted decimal grammar and does not violate its 18-fractional-digit limit. The contract requires expected validation errors to use a structured 400 envelope; it reserves 500 for unexpected server failures.

Independent public API probe (`TestClient(app, raise_server_exceptions=False)`) with a benign payload using two identical `["0.2"]*5` predictions, observed `["1","0","0","0","0"]`, reference `["0.2"]*5`, priors `["0.5","0.5"]`, `eta="0.2"`, `tau="0.01"`, and `loss_cap="1e999999999"` returned **500**, body `Internal Server Error`. Changing only `loss_cap` to `"2"` returned **200** with `updated_weights_wad=["500000000000000000","500000000000000000"]`. A separate negative control with an empty curator ID returned the expected **400 INVALID_SCHEMA**.

**Required fix:** define and enforce supported magnitude/exponent limits for `eta` and `loss_cap` before Decimal arithmetic (and return the specified structured 400 with the parameter field path), or otherwise handle Decimal overflow/invalid-operation failures at the validated boundary without leaking a 500 for a syntactically accepted user value. Add public-endpoint regression coverage for this exact exponent, plus a benign control and WAD/error-envelope assertions. Any new numeric limit must be reflected in the API contract and re-reviewed.

## Non-blocking observations

- **Dependency scanner advisory (test-only dependency, follow-up recommended):** `pip-audit -r backend/requirements.lock.txt` (also run with `-f json`) scanned the full pinned lock, including development/test packages. It reported two records for one package/advisory: `pytest 8.4.2`, `PYSEC-2026-1845` / `CVE-2025-71176` / `GHSA-6w46-j5rx-g56g`, fixed in `9.0.3`. The advisory description says pytest through 9.0.2 on UNIX relies on `/tmp/pytest-of-{user}` directories and can allow local-user denial of service or possibly privilege gain. The duplicate records have the same ID/package/version. Other scanned lock entries had no reported advisories. Pytest is a test dependency, not imported by the API runtime; this is not the reproduced API defect and does not by itself establish remote exploitability. Update and verify the test dependency/lock when compatible, or document the accepted local test-environment risk. Do not characterize this lock as vulnerability-free.
- **Fixture failure path:** a controlled in-process probe replaced `load_fixture` with a `FileNotFoundError` and called public `GET /api/v1/demo` with server exceptions suppressed. It returned generic **500 Internal Server Error**, with no stack trace or internal message. This is fail-closed and the shipped fixture is hash-bound, so it is not a blocker. If missing packaged fixture is intended to use the contract's `FIXTURE_NOT_FOUND`/404 semantics, add a narrow handler and a regression; do not fabricate demo data.
- **Input resource bounds:** the contract intentionally accepts literal nonempty curator IDs and current code preserves them; an independently submitted 100,000-character ID returned 200 and round-tripped, with a 100,881-byte response. This bounded test did not indicate slow execution, but there is no API-level request-body or identifier-size bound. Consider an ASGI/server request-size cap for any shared service, and only add an ID limit through an explicit contract change. The reviewed development command's installed Uvicorn default host was `127.0.0.1`; documentation describes the service as loopback-only and unauthenticated, and this review makes no public-deployment claim.

## Invariants and controls checked

- Forecast aggregation uses exact `Fraction(Decimal(...))`; WAD apportionment is deterministic largest remainder with input-order tie break. A separate benign forecast endpoint probe returned 200; a negative empty-ID probe returned the structured 400. Existing 58-test suite includes WAD sum and exact-rendering coverage.
- Calibration runs log/scoring and update calculations under explicit local Decimal contexts, handles documented extreme-eta cases in existing tests, and uses cumulative WAD allocation with a final remainder; reproduced ordinary calibration conserved exactly `10^18` WAD. The uncovered overflow is specifically the unbounded accepted `loss_cap`, outside that protected arithmetic path.
- JSON response serialization uses ASCII escaping and disallows NaN. Public invalid-ID and accepted forecast controls produced parseable JSON; prior review-06's Unicode/raw-JSON probes remain snapshot-bound evidence, not recast as this review's independent testing.
- Source search over `backend/ensemblelp/*.py` for dynamic eval/exec, process execution, outbound networking, and credential-access patterns returned **0 hits**. This is a narrow static check, not a secret scan or proof of absence.
- `backend/README.md` labels the backend local/synthetic, and the API contract says unauthenticated service is loopback-only. Uvicorn's current installed default host was verified as `127.0.0.1`; the root README continues to state the product is not implemented/deployed.
- Dependency direct requirements and the exact lock installed successfully; `pip check` reported no broken requirements. The lock includes pytest and test-client stack dependencies as described in the backend README; the scanner advisory above remains an explicit exception.

## Commands and results

Run from `/Users/aaryanguglani/Projects/ensemble-lp`:

- `backend/.venv/bin/python -m pytest backend/tests -q` — **58 passed**, exit 0.
- `python -m unittest discover -s tools/tests -v` — **55 passed**, exit 0.
- `ruff check backend/ensemblelp backend/tests` — **All checks passed!** (Ruff 0.15.0.)
- `backend/.venv/bin/python -m compileall -q backend/ensemblelp backend/tests` — exit 0, passed.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt && backend/.venv/bin/python -m pip check` — exit 0; `No broken requirements found`.
- `pip-audit -r backend/requirements.lock.txt` — exit 1; two reported advisory records for pytest 8.4.2 / `PYSEC-2026-1845` (fix `9.0.3`). JSON form confirmed same advisory twice for pytest and no findings in other lock entries.
- Independent manifest verification — current manifest hash exactly review-06's `1fc890a...`; **18/18 matched** (complete hashes above).
- Independent public API controls and adversarial probe — benign calibration 200 with exact WAD total; empty-ID negative control 400; accepted `loss_cap="1e999999999"` returned 500; controlled missing-fixture probe returned generic 500; 100,000-character ID probe returned 200 and preserved the identifier.
- `git status --short` / Git revision binding could not be used because this workspace has no root Git repository; hashes are the snapshot binding.

**Disposition:** do not accept U1 quality/security until the calibration overflow is handled and regression-tested on the public endpoint, then bind a fresh review to the updated hashes. The independent manifest match and specification PASS do not waive this finding.