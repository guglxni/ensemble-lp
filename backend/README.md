# EnsembleLP synthetic local backend

This backend is a deterministic, local-only walking skeleton. It has no persistence, external network dependency, chain integration, transaction submission, or economic result.

## Run

From the repository root, create/use the backend virtual environment and install the complete resolved dependency lock:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt
backend/.venv/bin/uvicorn backend.ensemblelp.api:app --reload
```

`requirements.txt` records the direct requirements; `requirements.lock.txt` pins the full tested dependency graph, including transitive Starlette and its `httpx2` TestClient transport.

The API is rooted at `/api/v1`. All probability, score, and weight values are decimal strings. Preview values are synthetic calculations only and do not commit to a chain.

## Endpoints

- `GET /api/v1/health` returns service/mode readiness.
- `GET /api/v1/demo` returns the unmodified canonical `research/integrator/math-fixture.json`, deterministic initial/changed synthetic forecasts, calibration example, and explicit unavailable execution/economics status.
- `POST /api/v1/forecast/preview` accepts `{schema_version, forecasts:[{curator_id,q,weight}]}`; each q has exactly five bins, q values are at least `0.000001`, vectors and positive weights must sum exactly to one, and the roster contains 1..8 unique curator IDs.
- `POST /api/v1/calibration/preview` accepts `{schema_version,predictions:[{curator_id,q}],observed,reference,prior_weights,eta,tau,loss_cap}`. Predictions require at least two members, weights match the roster, and the relative-log Hedge update is reported in exact WAD units.

Invalid requests return HTTP 400 with `{error:{code,message,fields}}`; `fields` is an array of field paths. Domain failures use `INVALID_JSON`, `INVALID_SCHEMA`, `INVALID_FORECAST`, `DUPLICATE_CURATOR`, `INVALID_WEIGHT`, or `INVALID_OBSERVATION` as appropriate. `requirements.lock.txt` pins the resolved backend virtual-environment graph, including transitive Starlette and its `httpx2` TestClient transport. Install it with `python -m pip install -r backend/requirements.lock.txt` for reproducibility. `requirements.txt` remains the direct requirement list. Values are never normalized on input. Nulls denote unavailable values; unavailable execution fields are explicit in forecast responses.

## Tests

Run the backend tests from the repository root:

```bash
backend/.venv/bin/python -m pytest backend/tests -q
python -m unittest discover -s tools/tests -v
```

U1 red/green regression evidence (from the repository root, with `backend/.venv/bin/python`):

- RED: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_repeating_aggregate_q_is_exactly_the_canonical_wad_rendering backend/tests/test_forecast.py::test_positive_forecast_lane_too_small_for_wad_fails_closed -q` — exit 1, both expected assertions failed.
- RED: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_error_envelope_classifies_duplicate_curator_exactly backend/tests/test_forecast.py::test_error_envelope_classifies_malformed_json_exactly backend/tests/test_forecast.py::test_error_envelope_classifies_wrong_q_exactly backend/tests/test_forecast.py::test_error_envelope_classifies_bad_weight_exactly backend/tests/test_forecast.py::test_calibration_observation_error_envelope_is_exact -q` — exit 1, 5 expected envelope mismatches.
- RED: `backend/.venv/bin/python -m pytest backend/tests/test_calibration.py::test_calibration_returns_equal_weights_when_all_extreme_log_factors_are_negative_infinity -q` — exit 1, reproduced `decimal.InvalidOperation` from `-Infinity - -Infinity`.
- RED: `backend/.venv/bin/python -m pytest backend/tests/test_api.py::test_demo_calibration_recomputes_when_observation_fixture_changes backend/tests/test_api.py::test_demo_calibration_matches_the_fixture_values backend/tests/test_api.py::test_demo_declares_synthetic_observation_and_closed_integration_gates -q` — exit 1, mutation-masking and missing observation fields failed; canonical fixture test passed.
- GREEN: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py backend/tests/test_forecast_validation.py backend/tests/test_calibration.py backend/tests/test_calibration_boundaries.py backend/tests/test_calibration_validation.py backend/tests/test_api.py -q` — 27 passed.
- GREEN: `backend/.venv/bin/python -m pytest backend/tests/test_calibration.py::test_calibration_returns_equal_weights_when_all_extreme_log_factors_are_negative_infinity backend/tests/test_calibration_boundaries.py::test_calibration_handles_extreme_finite_eta_without_decimal_overflow backend/tests/test_calibration_fixture.py::test_calibration_scores_match_fixture_and_update_by_relative_log_hedge backend/tests/test_api.py::test_demo_calibration_matches_the_fixture_values -q` — 4 passed.
- GREEN: `backend/.venv/bin/python -m pytest backend/tests -q` — 29 passed.
- GREEN: `python -m unittest discover -s tools/tests -v` — 54 passed.
- GREEN: `backend/.venv/bin/python -m pip install -r backend/requirements.txt` — all pinned requirements satisfied; `backend/.venv/bin/python -m pip check` — no broken requirements. Pinned versions: fastapi 0.133.1, pydantic 2.14.1, uvicorn 0.54.0, httpx 0.28.1, httpx2 2.16.2, pytest 8.4.2.
- Repository has no Git metadata at the requested path, so a Git status/diff cannot be produced; changed-file scope is listed in the task report.

## Fourth-repair RED/GREEN receipt — JSON-safe Unicode digest and serialization

Forecast canonical digests and every JSON response now use deterministic compact ASCII-safe JSON with `ensure_ascii=True`; response rendering also sets `allow_nan=False`. Public regressions post raw request bytes (including escaped lone surrogates), parse response JSON, and verify curator IDs are preserved without normalization. This retains the nonempty-string ID rule.

- RED: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_forecast_json_strings_have_ascii_safe_digest_and_response backend/tests/test_forecast.py::test_calibration_preview_round_trips_lone_surrogate_from_ascii_json -q` — exit 1; all four cases failed against old behavior: forecast lone surrogate returned 400, UTF-8/control response bytes were not ASCII-escaped, and calibration raised `UnicodeEncodeError` while rendering its 200 result.
- RED: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_error_response_escapes_surrogate_from_raw_ascii_json_key -q` — exit 1; expected INVALID_SCHEMA error raised an unhandled `UnicodeEncodeError` during error JSON serialization.
- GREEN focused: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_forecast_json_strings_have_ascii_safe_digest_and_response backend/tests/test_forecast.py::test_error_response_escapes_surrogate_from_raw_ascii_json_key backend/tests/test_forecast.py::test_calibration_preview_round_trips_lone_surrogate_from_ascii_json -q` — exit 0, **5 passed** (the forecast parametrization covers lone surrogate, UTF-8 non-ASCII, and a non-BMP/control string).
- GREEN malformed-input controls: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_malformed_raw_json_and_utf8_return_safe_json_error -q` — exit 0, **2 passed** for malformed JSON and invalid raw UTF-8.


The earlier 29-backend/54-helper entries above are retained as historical first-repair evidence, not the current acceptance claim. After the exponent-boundary, root-path, and lockfile repairs, the coordinator independently ran:

- `backend/.venv/bin/python -m pytest backend/tests -q` — **36 passed**.
- `python -m unittest discover -s tools/tests -v` — **55 passed**.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0.
- `backend/.venv/bin/python -m pip check` — **No broken requirements found**.
- Resolved lock includes Starlette `1.10.0` and httpx2 `2.16.2`; the canonical fixture hash remains `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.

These are execution receipts, not independent specification or quality approval. See the `aidlc/spaces/default/intents/261129-ensemblelp-development/construction/u1-backend/code-generation/reviews/` directory; the latest hash-bound completed review governs. Historical RED/GREEN receipts are execution evidence only, not approval.

## Third-repair RED/GREEN receipt — extreme domain magnitudes

The third bounded repair rejects probability/weight entries greater than one before Decimal summation. Each test is exercised through its public preview endpoint; vector failures include the indexed field path and domain-specific code. Earlier receipts above remain unchanged historical evidence.

- RED: `backend/.venv/bin/python -m pytest backend/tests/test_forecast_validation.py::test_forecast_rejects_extreme_out_of_domain_weights_before_sum backend/tests/test_forecast_validation.py::test_forecast_rejects_huge_probability_entry_before_sum backend/tests/test_calibration_validation.py::test_calibration_rejects_extreme_out_of_domain_prior_weights_before_sum backend/tests/test_calibration_validation.py::test_calibration_rejects_huge_observed_entry_before_sum -q` — exit 1; all four public requests returned HTTP 500 instead of the expected structured HTTP 400.
- GREEN focused: the same four-test command — exit 0, **4 passed**; `backend/.venv/bin/python -m pytest backend/tests/test_forecast_validation.py backend/tests/test_calibration_validation.py -q` — exit 0, **16 passed**.
- Boundary regressions: `backend/.venv/bin/python -m pytest backend/tests/test_forecast_validation.py::test_forecast_accepts_single_member_boundary_weight_one backend/tests/test_calibration_validation.py::test_calibration_accepts_boundary_observation_one_and_preserves_equal_scores -q` — exit 0, **2 passed**; confirms the valid value 1 and existing equal-score calibration behavior remain accepted.
- GREEN full backend: `backend/.venv/bin/python -m pytest backend/tests -q` — final exit 0, **42 passed**.
- GREEN helper suite: `python -m unittest discover -s tools/tests -v` — final exit 0, **55 passed**.
- The canonical fixture was not modified; its SHA-256 remains `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.

These are contributor execution receipts, not an independent spec approval; a fresh review remains required.

## Current Unicode-repair acceptance gates

These results include the Unicode repair and supersede earlier suite counts as current acceptance evidence. The canonical fixture remains unchanged.

- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **49 passed**.
- `python -m unittest discover -s tools/tests -v` — exit 0, **55 passed**.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0; all locked requirements satisfied.
- `backend/.venv/bin/python -m pip check` — exit 0, **No broken requirements found**.
- Canonical fixture SHA-256: `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.
- Runtime used for backend tests: `backend/.venv/bin/python`, Python 3.12; helper suite launcher: `python` (Python 3.12.6).
- These are execution receipts, not self-approval; fresh spec review remains required.

## Literal nonempty curator-ID repair receipt

Both public preview endpoints now accept any string other than `""` as a curator ID, preserving whitespace, case, and exact contents. Raw-JSON regressions cover spaces, tab, and newline-plus-tab, require HTTP 200 and ASCII-safe responses, and verify forecast digest against the original request. Empty IDs remain invalid; duplicate exact whitespace IDs remain rejected.

- RED: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_forecast_preserves_whitespace_only_curator_ids_from_raw_json backend/tests/test_calibration_validation.py::test_calibration_preserves_whitespace_only_curator_ids_from_raw_json -q` — exit 1; all 6 parametrized public cases received HTTP 400 before the fix.
- GREEN focused: `backend/.venv/bin/python -m pytest backend/tests/test_forecast.py::test_forecast_preserves_whitespace_only_curator_ids_from_raw_json backend/tests/test_calibration_validation.py::test_calibration_preserves_whitespace_only_curator_ids_from_raw_json backend/tests/test_forecast_validation.py::test_forecast_rejects_empty_curator_id backend/tests/test_calibration_validation.py::test_calibration_rejects_empty_curator_id backend/tests/test_forecast_validation.py::test_forecast_duplicate_curator_ids_are_rejected backend/tests/test_calibration_validation.py::test_calibration_rejects_roster_mismatch_duplicate_and_wrong_bins -q` — exit 0, **11 passed**.
- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **58 passed**.
- `python -m unittest discover -s tools/tests -v` — exit 0, **55 passed**.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0; `backend/.venv/bin/python -m pip check` — exit 0, no broken requirements.
- Canonical fixture SHA-256: `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.
- These receipts verify execution only; they are not specification or quality approval. A fresh review is required.

## Current quality-repair receipt — extreme loss cap and pytest advisory

Calibration clamps each score by comparisons rather than negating `loss_cap`. This preserves the ordinary `min(cap, max(-cap, -score))` result for positive and negative scores without overflowing on a finite cap with an extreme exponent; no magnitude limit was added. The public regression checks `loss_cap="1e999999999"` and a larger finite exponent with identical predictions, exact equal WAD weights, and exact WAD conservation. Ordinary cap/sign controls cover both score signs and capped/uncapped cases. The eta saturation behavior is unchanged. Pytest remains a direct test-only dependency and is not imported by API runtime modules.

- RED: `backend/.venv/bin/python -m pytest backend/tests/test_calibration_boundaries.py::test_public_calibration_accepts_extreme_finite_loss_cap backend/tests/test_calibration_boundaries.py::test_ordinary_loss_caps_preserve_score_and_clamped_loss_signs -q` — exit 1 before the production fix; both extreme finite cap cases reproduced HTTP 500, while all four ordinary cap/sign controls passed.
- GREEN focused: the same command after the minimal clamp — exit 0, **6 passed**.
- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **64 passed**.
- `python -m unittest discover -s tools/tests -v` — exit 0, **55 passed**.
- `ruff check backend/ensemblelp backend/tests` — exit 0, **All checks passed** (Ruff 0.15.0).
- `backend/.venv/bin/python -m compileall -q backend/ensemblelp backend/tests` — exit 0.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0; `backend/.venv/bin/python -m pip check` — exit 0, **No broken requirements found**.
- `pip-audit -r backend/requirements.lock.txt` — exit 0, **No known vulnerabilities found**; the pytest 8.4.2 `PYSEC-2026-1845` / `CVE-2025-71176` / `GHSA-6w46-j5rx-g56g` finding is absent after upgrading the direct test dependency and lock to pytest **9.0.3**. No remaining findings were reported.
- The complete pinned runtime/test lock was regenerated from the installed environment's distribution metadata, excluding pip's environment-management package; it contains only resolved package pins and no local paths.
- Canonical fixture SHA-256: `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` (unchanged).
- These receipts verify execution only; they are not specification or quality approval. Fresh spec and quality reviews remain required.

## K01/K07 arithmetic repair notes

Calibration now follows the reference and MATH fail-closed rounding policy: if any positive roster member rounds to zero WAD, `POST /api/v1/calibration/preview` returns HTTP 400 with code `CALIBRATION_ROUNDING_FAILURE`, message `rounded roster weight vanished; epoch requires failure`, and fields `["request"]`. No WAD unit is donated from another member. Exactly one WAD unit remains valid. Four extreme-eta expectations that previously required donor repair were intentionally changed only after the new public regression failed against the old HTTP 200 behavior; their test identities remain present.

Fixture construction and serialization now use a local Decimal precision of 28. The canonical fixture is regenerated byte-identically under ambient precisions 6, 28, and 50; standalone synthetic reference arithmetic outside fixture generation is unchanged.

- K01 RED: `backend/.venv/bin/python -m pytest backend/tests/test_calibration.py::test_calibration_rounding_failure_matches_reference_fail_closed_policy backend/tests/test_calibration.py::test_calibration_preserves_smallest_representable_positive_weight -q -p no:cacheprovider` — exit 1, **1 failed / 1 passed**; the new failure case returned HTTP 200 instead of 400 and the one-WAD control passed.
- K01 GREEN: the same command — exit 0, **2 passed**; focused calibration suites — **31 passed**; complete backend suite — **66 passed**.
- K07 RED: `python3 -m unittest tools.tests.test_math_fixture.MathematicalFixtureTests.test_fixture_cli_bytes_are_canonical_under_ambient_decimal_precisions -v` — exit 1; ambient precisions 6 and 50 emitted noncanonical hashes.
- K07 GREEN: the same command — exit 0, **1 passed**; `python3 -m unittest tools.tests.test_math_fixture -v` — exit 0, **18 passed**.
- Scoped Ruff and scratch-only compile checks passed for all changed Python files. Canonical fixture SHA-256 remains `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.
- These are contributor execution receipts, not approval. Fresh Kimi review remains required.

