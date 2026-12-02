# Kimi repair receipt — K01/K07 arithmetic

Status: repaired and locally verified; **not self-approved**. Fresh Kimi review is required.

Scope was limited to K01 fail-closed calibration rounding and K07 deterministic fixture precision. Runtime: Python 3.12.6 (`backend/.venv/bin/python` and `python3`), Ruff 0.15.0. No Git metadata exists; no commit, deployment, credential, external, or chain action was performed.

## K01 — fail-closed calibration rounding

Root cause: `backend/ensemblelp/calibration.py` donated one WAD unit from the largest member whenever cumulative-boundary rounding produced a zero entry. MATH and `tools/math_fixture.py` instead require epoch failure.

Repair: zero-WAD roster output now raises `RequestError` with code `CALIBRATION_ROUNDING_FAILURE`, the bounded reference message, and root field `request`. Ordinary nonzero cumulative-WAD allocation, exact sum, saturation/sign behavior, and unrelated validation are unchanged. Exactly one WAD unit remains accepted.

Public regression priors are `["0.000000000000000001", "0.999999999999999999"]`, with `eta="1"`, `tau="0"`, and `loss_cap="2"`. The lower-scoring tiny-prior member makes the old backend donate a unit while the reference fails. A separate equal-score control preserves `["1", "999999999999999999"]` in both implementations.

### API error

```json
{
  "error": {
    "code": "CALIBRATION_ROUNDING_FAILURE",
    "message": "rounded roster weight vanished; epoch requires failure",
    "fields": ["request"]
  }
}
```

HTTP status is 400. `request` is the documented root path because this is epoch-level representability failure, not a malformed individual input field.

### RED evidence

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests/test_calibration.py::test_calibration_rounding_failure_matches_reference_fail_closed_policy backend/tests/test_calibration.py::test_calibration_preserves_smallest_representable_positive_weight -q -p no:cacheprovider
```

Exit 1; exact output:

```text
F.                                                                       [100%]
=================================== FAILURES ===================================
____ test_calibration_rounding_failure_matches_reference_fail_closed_policy ____

    def test_calibration_rounding_failure_matches_reference_fail_closed_policy():
        from backend.ensemblelp.api import app
        from tools.math_fixture import bounded_exponential_weights, relative_log_score
    
        payload = _wad_rounding_payload()
        scores = [
            relative_log_score(row["q"], payload["observed"], payload["reference"])
            for row in payload["predictions"]
        ]
        with pytest.raises(ValueError, match="^rounded roster weight vanished; epoch requires failure$"):
            bounded_exponential_weights(
                scores,
                [Decimal(value) for value in payload["prior_weights"]],
                Decimal(payload["eta"]),
                Decimal(payload["tau"]),
                Decimal(payload["loss_cap"]),
            )
    
        response = TestClient(app).post("/api/v1/calibration/preview", json=payload)
    
>       assert response.status_code == 400
E       assert 200 == 400
E        +  where 200 = <Response [200 OK]>.status_code

backend/tests/test_calibration.py:90: AssertionError
=========================== short test summary info ============================
FAILED backend/tests/test_calibration.py::test_calibration_rounding_failure_matches_reference_fail_closed_policy
1 failed, 1 passed in 0.11s
```

The unmodified scratch reproduction also printed `backend_status: 200`, `updated_weights_wad: ['1', '999999999999999999']` in the backend body, and `reference_error: ValueError: rounded roster weight vanished; epoch requires failure`.

Only after this RED, four existing extreme-eta cases that explicitly expected donor-repaired HTTP 200 weights were changed to the structured failure. Their test identities were retained:

- `test_calibration_handles_extreme_finite_eta_without_decimal_overflow`
- `test_extreme_finite_eta_selects_lower_loss_through_public_api`
- `test_extreme_finite_eta_rewards_more_negative_loss_even_with_tau`
- `test_extreme_finite_eta_selects_most_negative_loss_when_tau_is_zero`

### GREEN evidence

- Same two-test command: exit 0, **2 passed in 0.10s**.
- `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests/test_calibration.py backend/tests/test_calibration_boundaries.py backend/tests/test_calibration_fixture.py backend/tests/test_calibration_validation.py -q -p no:cacheprovider`: exit 0, **31 passed in 0.15s**.
- Final `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider`: exit 0, **66 passed in 0.20s**.
- Final scratch reproduction: backend HTTP 400 with the exact error above; reference raises the same message.

## K07 — deterministic fixture precision

Root cause: fixture construction and JSON serialization inherited ambient Decimal precision. The canonical bytes were produced at precision 28.

Repair: `build_fixture()` and the construction/serialization section of `main()` establish local precision 28. Standalone synthetic reference arithmetic outside fixture generation retains its caller context. No canonical value or WAD assertion was changed.

The regression executes the actual `tools/math_fixture.py` script path in fresh subprocesses under ambient precisions 6, 28, and 50, then compares emitted bytes and SHA-256 with `research/integrator/math-fixture.json`.

### RED evidence

Initial unmodified reproduction:

```text
canonical: 1347 3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93
precision=6: exit=0 bytes=1235 sha256=6a22c95b65a136f7421188179c4ecae169cd6b8496c324aeadb647dd5ce4d8a7 identical=False
precision=6 stderr: NOTE: canonical fixture now uses the corrected Hedge sign
precision=28: exit=0 bytes=1347 sha256=3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93 identical=True
precision=50: exit=0 bytes=1435 sha256=461f8cc9c660b16df8bedbecf2a1b592326631089390a501675ce0e0a0fb18bf identical=False
```

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_math_fixture.MathematicalFixtureTests.test_fixture_cli_bytes_are_canonical_under_ambient_decimal_precisions -v
```

Exit 1; exact failure assertions after ordering the hash check before the stderr check:

```text
AssertionError: '6a22c95b65a136f7421188179c4ecae169cd6b8496c324aeadb647dd5ce4d8a7' != '3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93'
AssertionError: '461f8cc9c660b16df8bedbecf2a1b592326631089390a501675ce0e0a0fb18bf' != '3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93'
FAILED (failures=2)
```

The RED subprocess invoked `main()`. After GREEN, the same assertions were tightened to execute the actual script path with `runpy.run_path(..., run_name="__main__")`; the final focused and full helper runs use that stronger harness.

### GREEN evidence

- Focused regression: exit 0, **1 test, OK** (three ambient-precision subtests).
- Final `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_math_fixture -v`: exit 0, **18 tests, OK**.
- Final reproduction at precisions 6, 28, and 50: each exit 0, **1347 bytes**, SHA-256 `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`, `identical=True`.
- Canonical fixture was compared against stdout and was not rewritten.

## Lint and compile

- `ruff check --no-cache backend/ensemblelp/calibration.py backend/tests/test_calibration.py backend/tests/test_calibration_boundaries.py tools/math_fixture.py tools/tests/test_math_fixture.py`: exit 0, **All checks passed!**
- All five changed Python files passed `py_compile.compile(..., doraise=True)` with explicit `cfile` outputs under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-k01-k07/compiled-final`; no bytecode was emitted into the project.

## Final file hashes

| File | SHA-256 |
|---|---|
| `backend/ensemblelp/calibration.py` | `467f9dbb6a1d126b971b1e044e01dfa3f3ec01239e3286387ce2d8e72f272a2b` |
| `backend/tests/test_calibration.py` | `855dd97b6fbfdd4cc9ebf91c6b30846e4f548310af6e6f1e34a7e9dc416918a1` |
| `backend/tests/test_calibration_boundaries.py` | `c0bfc4ca7b0c22e2b1e0876298908fedf11efe5889d60e13104b70f048d59b3c` |
| `tools/math_fixture.py` | `efcb36954c06e2c130673ddf838067a065034c036b7f7b119534dfcbe6f744cc` |
| `tools/tests/test_math_fixture.py` | `d1db0aeef30b47bd3219534b9711727ed26370e5c590ff06abe3cc102c14f948` |
| `MATH.md` | `4363b9b9aa7e4e92545b2d55e2cae67dc766fb178a845df378a980520e74e8be` |
| `docs/development/API-CONTRACT.md` | `dd5f01aa4607e146540e57ead42c73735c8d5ba7dc470201b53053120963d668` |
| `backend/README.md` | `f789a803099218a07ebba322a1c9dd24f63eb4711f3b885f73d7ca863db57753` |
| `research/integrator/math-fixture.json` (unchanged) | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |

## Remaining limits

Verification covers the local synthetic backend and helper paths only. Frontend files, other backend modules, `tools/audit_docs.py`, its tests, other review findings, and the canonical fixture were not edited. Per concurrent-ownership limits, the workspace-wide documentation audit and full helper suite were not run. No real socket, browser, protocol, wallet, deployment, economic, security-certification, or chain behavior is claimed. This receipt is execution evidence, not approval.
