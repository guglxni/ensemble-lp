# U1 backend independent specification re-acceptance — repaired snapshot

**Verdict: PASS — clarified U1 specification remains satisfied on this exact repaired snapshot.** The comparison-based `loss_cap` clamp preserves positive/negative score signs and accepts the two extreme finite caps without a newly imposed magnitude bound. The contract/mapping and prior literal-ID semantics remain intact. This is specification acceptance only: a separate fresh quality/security review is still required before U2; this report does not grant that approval.

## Scope and snapshot binding

Reviewed the current backend source and tests, direct and resolved dependency files, backend/root README, frozen API contract, frontend/backend mapping, U1 functional design, code-generation plan and test instructions, canonical math fixture, source manifest, review-06, and quality-review-01. No source, tests, fixture, docs, manifest, prior review, or other project file was edited. This report is the sole created/modified file. The workspace has no root Git metadata; review is bound to measured SHA-256 values.

The current source manifest says `IMPLEMENTED_PENDING_SPEC_REVIEW_07`; review fields remain pending and were not rewritten. Manifest SHA-256: **`17d7f6bb83ae3107e53d9c443b5b30b71807e41a7ed13fb7858551c41830c3a3`**. Independently recomputed all 18 bound files (8 source/dependency/README, 8 tests, contract, fixture): **18/18 match**. Current review-06 SHA-256 is `59d48c3b049c89a41b118eaa6461aec9becd5cc7b006c2eeb7eab567db44fbd5`; quality-review-01 SHA-256 is `9cb1bcc018bf9612298017f6c6431f322d730e6d4ae52e6838c38a5ad393fd4a`.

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

Other context hashes measured: `docs/FRONTEND-BACKEND-MAPPING.md` `c931750d398737ae46730843a6784c866b463a5dabee535927bb621d0f0945cb`; root `README.md` `ab8ffde6d22da7407740b3947213a2a15b589c17e54ddcf1fd446f77ca50af30`.

## Repair recheck: cap magnitude and sign

`backend/ensemblelp/calibration.py:81-86` clamps using comparisons: score above cap produces loss `-cap`; score below negative cap produces `+cap`; otherwise loss is `-score`. This avoids evaluating `-cap` for the formerly crashing huge cap. No cap magnitude/exponent validation was introduced; nonnegative remains required (`calibration.py:72-73`). The calibration log update continues consuming losses under its explicit high-range Decimal context.

Fresh public HTTP requests through `TestClient(app, raise_server_exceptions=False)`:

- `loss_cap="1e999999999"`: HTTP 200; equal-score WAD `500000000000000000, 500000000000000000`; sum `1000000000000000000`.
- `loss_cap="9.9e999999999999999999"`: HTTP 200; same exact equal-score WAD and sum. This is a larger finite exponent than the first probe; no arbitrary magnitude ceiling is imposed by this repair.
- Positive and negative score calibration controls each remained HTTP 200. For `score=+ln(2)`, caps `0.25`, `2`, and `1e999999999` yielded respectively losses `-0.25`, `-ln(2)`, and `-ln(2)`. For `score=-ln(2)`, cap `0.25` yielded `+0.25`, while caps `2` and `1e999999999` yielded `+ln(2)`. Uncapped and capped behavior therefore retains the required sign and magnitude.
- Two-prediction positive-vs-negative calibration produced WAD totals of exactly `10^18` in all controls; with caps `0.25`, `2`, and the huge cap, weights were respectively `[524729704403781310,475270295596218690]`, `[568191832039397775,431808167960602225]`, and `[568191832039397775,431808167960602225]`.
- Negative cap `-1` remains rejected as HTTP 400 `INVALID_SCHEMA`, field `loss_cap`.

## Core specification behavior rechecked

- **IDs and Unicode:** Raw-JSON forecast ID `café🧪` plus newline, tab, and NUL returned HTTP 200, exact decoded ID, ASCII-only response, and independently matched canonical SHA-256 digest. Whitespace-only ID containing space/tab/newline returned 200 unchanged through both forecast and calibration routes; forecast digest matched. Empty ID remains 400 `INVALID_SCHEMA`; exact duplicate whitespace ID remains 400 `DUPLICATE_CURATOR` with indexed field path.
- **Forecast arithmetic/WAD:** Representative forecast returned HTTP 200 with WAD `[100000000000000000,150000000000000000,300000000000000000,225000000000000000,225000000000000000]`, exact sum `10^18`, and matching rendered decimals. This preserves deterministic weighted occupancy aggregation and WAD representation.
- **Errors:** Malformed JSON and invalid UTF-8 returned structured HTTP 400 `INVALID_JSON` on forecast/calibration. Wrong bin count returned HTTP 400 `INVALID_FORECAST` with `forecasts.0.q`; bad weight total returned HTTP 400 `INVALID_WEIGHT` with `forecasts`; negative cap returned its structured validation envelope. No new magnitude boundary or 500 was observed in these probes.
- **Health/demo/boundaries:** Health returned the documented synthetic-only response. Repeated demo response bytes were identical; initial/changed center targets were `0.3`/`0.35`; calibration fixture scores/losses and updated weights agreed with canonical fixture within its tests' precision; updated WAD summed to `10^18`. Execution remained `NOT_ATTEMPTED`, transaction hash null, observation `NOT_STARTED`, economics `UNAVAILABLE`, actual arrays empty; observation remains a synthetic math example and every integration gate reports `CLOSED`.
- **Contract/mapping/docs:** Contract and frontend/backend mapping hashes are unchanged from review-06; no API field or ID rule changed. Contract error/status semantics and synthetic-only boundary continue to match public results. Root README still calls the repository a researched specification, not an implemented/deployed product. Backend README says local-only synthetic and that the latest hash-bound completed review governs; it does not claim this spec re-acceptance is quality approval.

## Dependency lock and execution checks

- `backend/requirements.txt` retains direct pins, including test-only `pytest==9.0.3`; lock pins 24 resolved distributions. `pip install -r backend/requirements.lock.txt` exited 0. Independent metadata check found **24/24** locked packages installed at exact locked versions; all six direct pins are present and exact; no local path/editable entries.
- `backend/.venv/bin/python -m pip check` — exit 0, `No broken requirements found`.
- `pip-audit -r backend/requirements.lock.txt` — exit 0, `No known vulnerabilities found`; prior pytest advisory is absent.
- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **64 passed**.
- `python -m unittest discover -s tools/tests -v` — exit 0, **55 passed**.
- `ruff check backend/ensemblelp backend/tests` — exit 0, `All checks passed!`.
- `backend/.venv/bin/python -m compileall -q backend/ensemblelp backend/tests` — exit 0.

## Commands and result binding

Executed from `/Users/aaryanguglani/Projects/ensemble-lp`:

```text
backend/.venv/bin/python -m pytest backend/tests -q                         -> 64 passed
python -m unittest discover -s tools/tests -v                               -> 55 passed
ruff check backend/ensemblelp backend/tests                                 -> All checks passed
backend/.venv/bin/python -m compileall -q backend/ensemblelp backend/tests -> exit 0
backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt   -> exit 0
backend/.venv/bin/python -m pip check                                       -> No broken requirements found
pip-audit -r backend/requirements.lock.txt                                  -> No known vulnerabilities found
independent manifest SHA-256 check                                          -> 18/18 matched
independent installed lock metadata comparison                              -> 24/24 exact
```

The two cap extremes, four ordinary cap/sign cases, negative-cap rejection, Unicode/whitespace ID behavior, digest, WAD, malformed-input, health and deterministic demo checks were exercised through public HTTP routes as detailed above. No root Git metadata exists, so no revision or Git diff is asserted.

**Disposition:** U1 specification PASS for this hash-bound repaired snapshot. A separate fresh quality/security review remains a mandatory gate before U2; do not infer it from this PASS, the test suite, or the dependency audit.
