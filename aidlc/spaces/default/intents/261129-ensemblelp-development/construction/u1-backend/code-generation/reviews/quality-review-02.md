# U1 backend independent quality/security re-review — repaired snapshot

**Verdict: APPROVED — local U1 quality/security only.** The repaired extreme-`loss_cap` path preserves clamp signs and returns defined public results; the pinned dependency lock installs cleanly, and the full locked set audited without known vulnerabilities. I found no remaining critical or important correctness/security issue for the documented loopback-only synthetic service. This is **not** production, protocol, economic, deployment, public-network, or full penetration-test approval. U2 may proceed subject to its own gates.

## Scope and snapshot binding

Reviewed the current source and tests named by `source-manifest.json`, direct and resolved requirements, backend and root READMEs, API contract, frontend/backend mapping, canonical math fixture, `review-07.md`, and `quality-review-01.md`. No source, tests, fixture, docs, manifest, prior review, or other project file was edited. This review is the sole file written. The workspace has no root Git metadata; evidence is bound by SHA-256.

Manifest SHA-256: **`17d7f6bb83ae3107e53d9c443b5b30b71807e41a7ed13fb7858551c41830c3a3`**. Recomputed all manifest-bound source/test/contract/fixture hashes immediately before acceptance: **18/18 match**; no mismatches.

| Manifest-bound file | SHA-256 |
|---|---|
| `docs/development/API-CONTRACT.md` | `d225c41f8ed6ccee4e238d1b2ba6aec502f8988888c9fe26450eab932f7939a7` |
| `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/ensemblelp/api.py` | `e1212661b1dd1cab2352636610dd0f639bc6d07c750714b8dee3f68d65d986d1` |
| `backend/ensemblelp/calibration.py` | `56859615e8f706a15bc8174bcbfe7539738a718633708fb5d86dc7fd0e46fce9` |
| `backend/ensemblelp/domain.py` | `76d6f32b21c04f1647b69b670d33a5f37e25d9ec7e632c6b508881b2bcea1221` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/requirements.txt` | `dae09064c0a1684b58e47a2cae40b36f7d7e66a113dc7f974082006e47901bf0` |
| `backend/requirements.lock.txt` | `a85c3e1ffd9aeff7047c8e5e4d8d08a80cad5a6eaf30ffa24ff7b5ee6a1d8088` |
| `backend/README.md` | `46390840d9ff72d9b74b903f592ecb2c01a7cb337e24d01b7c79b7e3d3e2bbf7` |
| `backend/tests/test_api.py` | `6b5975d33c90046dd6e63f0e630db9727ca2f29a855763c7c9b499bf3288fbe8` |
| `backend/tests/test_calibration.py` | `700495bd0feba586d7bd618774508d66a92dcbaad9ad6bc51805fbb950beaa4c` |
| `backend/tests/test_calibration_boundaries.py` | `9e75515fa0c14b5103a0dbcaab6c7d472b3b7337c6a6d69dc84d1540a2d45c8b` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `906ba5853e3ed7697b1b7e6ac4425a6d5dbb64d12d5afd8dd5b70ff96fe28ccc` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `6ec12e578aff39438ddf5965d717dcbc20e864929ee5b73db9c1cc24acccbe11` |
| `backend/tests/test_forecast_validation.py` | `de85bd7521fe34d0f7eba3ca10a9e7bdbef4269a81a856a6ca9d4b361a2e2d27` |

Additional reviewed context hashes: `docs/FRONTEND-BACKEND-MAPPING.md` `c931750d398737ae46730843a6784c866b463a5dabee535927bb621d0f0945cb`; root `README.md` `ab8ffde6d22da7407740b3947213a2a15b589c17e54ddcf1fd446f77ca50af30`; `review-07.md` `fd55a9a2c706945fbd5c7deecae6c6ce5cbb3cb638501668d6c0abae504d667a`; `quality-review-01.md` `9cb1bcc018bf9612298017f6c6431f322d730e6d4ae52e6838c38a5ad393fd4a`.

## Repaired arithmetic and new public adversarial fixture

Inspected `backend/ensemblelp/calibration.py:65-86`. `parse_decimal` accepts finite, signed decimal/scientific values and limits fractional precision, not exponent magnitude. `cap < 0` remains rejected at lines 72-73. The repaired comparisons at 81-86 implement the required loss clamp by branching on score vs. cap, avoiding the prior overflow from eagerly evaluating `-cap` for very large finite caps. For bounded probability inputs, scores are finite; the comparison path correctly handles positive, negative, zero, capped, uncapped, and arbitrarily large accepted finite caps. The subsequent high-range Decimal context and eta saturation logic remain in place. Forecast aggregation and WAD apportionment still use exact `Fraction`/integer arithmetic; calibration allocates cumulative WAD and conserves `10^18`.

Constructed and ran a **new, bounded public API adversarial payload** (not merely repeating the existing extreme-cap regression): two opposing score signs in one request, with cap selected at runtime. Sent it through `POST /api/v1/calibration/preview` using `TestClient(app, raise_server_exceptions=False)`. The benign control uses the same predictions with the ordinary cap `0.25`; a zero-cap control checks the equality boundary, and a negative-cap request is the validation negative control.

- Predictions: positive-score `q=[0.4,0.15,0.15,0.15,0.15]`; negative-score `q=[0.1,0.225,0.225,0.225,0.225]`.
- Shared values: observed `[1,0,0,0,0]`; reference `[0.2]*5`; priors `[0.5,0.5]`; `eta=0.2`, `tau=0.01`.
- With `loss_cap="1e999999999"`: **HTTP 200**; scores `+ln(2)` and `-ln(2)` at returned precision; losses `-ln(2)` and `+ln(2)` respectively; WAD `[568191832039397775,431808167960602225]`, exact sum `10^18`.
- Benign `loss_cap="0.25"`: **HTTP 200**; losses `[-0.25,+0.25]`; WAD `[524729704403781310,475270295596218690]`, exact sum `10^18`.
- Boundary `loss_cap="0"`: **HTTP 200**; losses `[0,0]`; equal WAD halves summing to `10^18`.
- Negative `loss_cap="-1"`: **HTTP 400**, `INVALID_SCHEMA`, field `loss_cap`.
- Adversarial malformed/overlong cap `"1e" + "9"*1000` and `NaN`: each returned structured **HTTP 400** `INVALID_SCHEMA` on `loss_cap`, not a 500.

These results independently exercise opposite signs through the public endpoint and validate cap equivalence, sign, benign behavior, error shape, and WAD conservation. Existing boundary tests also cover two very large finite caps and ordinary score/cap sign combinations.

## Other code quality and security checks

- **Input/schema and JSON:** forecast/calibration routes validate shape and strict field types, reject extras, constrain roster/vector cardinality, and return structured domain errors. Replayed a raw ASCII-escaped ID containing `café`, a non-BMP symbol, newline, tab, and NUL through forecast preview: HTTP 200, ASCII-only response, exact decoded ID preserved. Malformed JSON and invalid UTF-8 controls both return structured HTTP 400 `INVALID_JSON`. Prior hash-bound tests cover literal whitespace IDs, empty/duplicate IDs, and digest behavior.
- **Unexpected exceptions:** normal invalid inputs above failed closed with 400; fixture failure still returns a generic 500 without an exception detail or stack trace (residual noted below). `SafeJSONResponse` uses ASCII JSON and disallows NaN. No source execution, subprocess, outbound-network, or credential access path was found in the reviewed backend modules; this is a narrow source check, not a general secret scan.
- **Tests and negative controls:** `backend/.venv/bin/python -m pytest backend/tests -q` collected and passed **64** tests. `python -m unittest discover -s tools/tests -v` ran and passed **55** tests. The current tests cover public routes, failure envelopes, fixture mutation/determinism, Unicode, arithmetic boundaries, signs and WAD invariants. The new independent public payload above supplements, rather than substitutes for, these tests. Ruff and compile checks also pass below.
- **Dependencies:** direct requirements correspond to the app/test stack: FastAPI, Pydantic, Uvicorn, pytest; Starlette's installed TestClient imports `httpx2` (with an `httpx` fallback), both locked test transport packages are therefore exercised/needed for the documented test setup. `pytest==9.0.3` is test-only and fixes the earlier reported 8.4.2 advisory. The lock includes 24 exact pins, no local paths, and installed versions match. Lock install and `pip check` pass. Precise advisory scan and its scope/warning appear under Commands.
- **Clarity/maintainability:** arithmetic helpers are small and domain-specific; score clamp is now straightforward comparison logic. The calibration path is longer (153 lines) but separates validation, scoring, extreme-eta/log-factor handling, and WAD output; I found no dead or unreachable branch material to acceptance. Ruff reports clean. No source changes were made.
- **Product claims:** contract/mapping and README continue to mark the API synthetic/local, without chain, wallet, transaction, deployment, or economic-result capability/claim. No protocol or economic inference was made in this review.

## Non-blocking residuals / optional improvements

1. **Fixture failure response:** `backend/ensemblelp/api.py:66-68` calls `load_fixture`; `backend/ensemblelp/fixtures.py:5-6` allows filesystem/JSON errors to escape. I reproduced a monkeypatched `FileNotFoundError`: `GET /api/v1/demo` returns generic `500 Internal Server Error`, with no leaked detail. The shipped fixture is hash-bound and missing/corrupt fixture is a packaging/runtime fault rather than an untrusted parameter path; this is fail-closed and is non-blocking for local U1. The frozen contract lists `FIXTURE_NOT_FOUND`/404, so consider a narrow handler and regression if the product wants that contract behavior for missing fixtures; never synthesize fallback data.
2. **Request/body and ID bounds:** there is no application-level body-size or curator-ID length limit. A new bounded public probe showed a 65,536-character valid ID round-trips in a 66,417-byte response; this is consistent with the frozen literal nonempty ID rule, and the documented Uvicorn command resolves to host `127.0.0.1`. For the current unauthenticated loopback-only synthetic service, this observation is accepted as an operational limit, not an important blocker. Before any shared/public service use, add an explicit ingress request-size bound and agree any ID cap through contract change; current probe is not a stress test and makes no broader DoS claim.
3. **Lock hashes:** the 24-package lock pins versions but contains no artifact hashes; pip-audit emitted its `--no-deps` unhashed-lock warning during the exact full-set audit. Hash-pinning would improve supply-chain reproducibility, but no install mismatch or advisory was observed, and it is not a local quality acceptance blocker.

## Commands and results

Run from `/Users/aaryanguglani/Projects/ensemble-lp`:

```text
backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt
  -> exit 0; all 24 locked requirements already satisfied
backend/.venv/bin/python -m pip check
  -> exit 0; No broken requirements found
pip-audit --disable-pip --no-deps -r backend/requirements.lock.txt -f json
  -> exit 0; 24/24 lock pins represented; 0 known vulnerabilities
backend/.venv/bin/python -m pytest backend/tests -q
  -> exit 0; 64 passed
python -m unittest discover -s tools/tests -v
  -> exit 0; 55 passed
ruff check backend/ensemblelp backend/tests
  -> exit 0; All checks passed
backend/.venv/bin/python -m compileall -q backend/ensemblelp backend/tests
  -> exit 0
new public adversarial/benign probe (inline bounded TestClient harness)
  -> exit 0; huge/ordinary/zero cap paths returned expected 200 and exact WAD totals; negative and malformed cap controls returned structured 400
public Unicode/malformed JSON control (inline TestClient harness)
  -> exit 0; Unicode/control ID safely round-tripped; malformed JSON and invalid UTF-8 returned 400 INVALID_JSON
public ID-bound probe (inline TestClient harness)
  -> exit 0; 2-char and 65,536-char IDs returned 200 and round-tripped
fixture failure injection (inline TestClient harness)
  -> exit 0; generic 500 Internal Server Error, no detail leakage
```

Audit detail: pip-audit 2.10.0 ran with `--disable-pip --no-deps` against the complete 24-pin resolved lock, avoiding re-resolution and suppressing pip-audit's omission of the environment-tooling package `packaging`; the resulting JSON contained 24 package records, no missing/extra lock entries, and zero vulnerability records. It printed `No known vulnerabilities found` plus its advisory warning that the lock is not artifact-hash-pinned. This is evidence for the listed locked versions only, not a guarantee against undisclosed vulnerabilities or a scanner claim about unrelated environment packages. Installed versions independently matched all lock pins. The installed Uvicorn default host was verified as `127.0.0.1`. No root Git metadata exists, so no branch, commit, or Git diff is asserted.

**Disposition:** APPROVED for local U1 quality/security on the hash-bound snapshot only. Not approval for public exposure, deployment, protocol correctness, chain interaction, economic safety, or production use.