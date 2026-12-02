# U1 backend independent specification review

**Verdict: REQUEST_CHANGES**  
**Scope:** read-only review of U1 backend, tests, frozen API contract, development plan, and canonical math fixture. No source or test files were changed.

## Hash-bound scope

SHA-256 hashes measured during this review:

| File | SHA-256 |
|---|---|
| `backend/ensemblelp/api.py` | `7d7dc952fa44c778c0b9fc99a8cad0cfc473608b25b76ba935811760542db978` |
| `backend/ensemblelp/domain.py` | `08b074a1180547618aab9947e47ea89b05340c39df53af982abebca3a552e6fe` |
| `backend/ensemblelp/calibration.py` | `07ae9b7d8e19610b250d270d971187e1dc8937a964b9a86f2b2619c2e1aae9bb` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/requirements.txt` | `1418671b7e2112db1e4de3b0295b33816f5fd6c27e176dc795983d4fcb7e4a47` |
| `backend/README.md` | `2d4cd1067e555e461fc0b01b7bfd7e8ef47a16dd92796472095f6672697a5ac6` |
| `backend/tests/test_api.py` | `07c7ec99ef65ca343a865a8be0afc5336c114ee02d807a5d204500ea68909f73` |
| `backend/tests/test_calibration.py` | `bc621cf7c9eb6f4cef02ed07af50f9377b424a1a4b72c98ec3da01b81b602c76` |
| `backend/tests/test_calibration_boundaries.py` | `3de3ca1a63afcbedf873dfec456bdc23a11907d25264691bb862d3cac9862357` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `31a9ae6df2c612cdcac8b5f3cdcb3b4b89c5762382b32768fc467ef1839ce507` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `7fc3967bcf209469c088216a60b8b86ac9d659cb9ed45453076700715cda927c` |
| `backend/tests/test_forecast_validation.py` | `240e3cf1c6894a31b9182610f22efa112a7c6b71a289e1995e3a3170f7ad2ff8` |
| `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |
| `docs/development/API-CONTRACT.md` | `df644844aa9f995338dab67122b7ad8f641ae954a94ebb55d3338590ea489d8b` |
| `DEVELOPMENT.md` | `0a14998a32851be994097dbe9df640e4ea8e931719aa14c41656268c7850a79a` |

The workspace root has no Git repository (`git rev-parse`/`git status` cannot provide a root diff); review is tied to the hashes above.

## Findings — specification blockers

1. **P1 — `aggregate_q` is not the canonical rendering of `aggregate_q_wad`.** `backend/ensemblelp/domain.py:41-52` computes/returns the unquantized aggregate for `aggregate_q`, but separately apportions it to WAD for `aggregate_q_wad`. Reproduction via `POST /api/v1/forecast/preview` with Alice `q=["0.3","0.1","0.2","0.2","0.2"]`, weight `"0.333333333333333333"`, and Bob `q=["0.1","0.3","0.2","0.2","0.2"]`, weight `"0.666666666666666667"`: response `aggregate_q` is `["0.1666666666666666666","0.2333333333333333334","0.2","0.2","0.2"]`; `aggregate_q_wad` is `["166666666666666667","233333333333333333","200000000000000000","200000000000000000","200000000000000000"]` (sum exactly `10^18`). Rendering those WAD entries yields `["0.166666666666666667","0.233333333333333333","0.2","0.2","0.2"]`, so the response violates contract §3's paired-value invariant. Return `aggregate_q` from the apportioned WAD entries (canonical decimal rendering), and test a non-terminating/repeating weighted result for exact equality to the WAD render. A minimum-positive-bin probe did pass and retained a positive WAD lane.

2. **P1 — Every validation error violates the frozen error envelope and allowed code taxonomy.** `backend/ensemblelp/api.py:43-44` always emits `code: INVALID_REQUEST` and a `fields` object/map. Contract §4 requires `fields` to be an array of field paths and an appropriate allowed code, including `DUPLICATE_CURATOR`, `INVALID_FORECAST`, `INVALID_WEIGHT`, `INVALID_SCHEMA`, `INVALID_JSON`, and `INVALID_OBSERVATION`. Reproduction: duplicate two forecast rows with ID `a` and valid half weights; actual response is HTTP 400 `{"error":{"code":"INVALID_REQUEST",...,"fields":{"forecasts.1.curator_id":"must be unique"}}}`. Malformed JSON and boolean/JSON-number q values likewise return `INVALID_REQUEST` and map-shaped fields. Map each validation class to its contract code and serialize field paths as an array; assert the exact envelope in public API tests.

3. **P1 — Demo replaces computed calibration with fixture constants, masking mismatches.** `backend/ensemblelp/api.py:70-73` invokes `calculate_calibration`, then overwrites its scores, losses, and weights with fixture values. Independent mutation check: patched only the demo fixture's `observed_outcome_for_math_example` to `["0.10","0.10","0.40","0.25","0.15"]` while leaving its stored derived outputs alone; demo returned the changed `calibration.observed` but kept the original scores and losses exactly. Thus displayed derived values need not correspond to the returned inputs; the existing test merely checks equality to the fixture constants (`backend/tests/test_api.py:26-34`). Remove the overwrites and make tests independently verify recomputation and a fixture-input mutation that changes the derived result.

4. **P1 — A valid calibration input can produce an unhandled HTTP 500.** `backend/ensemblelp/calibration.py:54-55` permits `tau=0`; lines 95-98 fail to normalize when every log factor is `-Infinity`, evaluating `-Infinity - -Infinity`. Reproduction: valid two-member predictions both `["0.05","0.2375","0.2375","0.2375","0.2375"]`; observed `["1","0","0","0","0"]`; reference `["0.8","0.05","0.05","0.05","0.05"]`; prior weights `0.5/0.5`; `eta="1e100"`, `tau="0"`, `loss_cap="2"`. The request passes input validation but public endpoint returns HTTP 500 `Internal Server Error` (same result from default test client). Use numerically stable relative log factors with a defined equal-factor limit, or explicitly constrain the parameter domain in the contract and validator; do not allow a valid documented request to escape as an unexpected server failure. Add this exact regression.

5. **P1 — Demo omits required observation explanation and named capabilities/closed gates.** `backend/ensemblelp/api.py:79-80` returns only `{"observed": ...}` for `observation_example` and three booleans for `capabilities`. Contract §3 requires a synthetic-only explanation plus five outcome values, and named local capabilities plus closed integration gates. Add explicit synthetic/non-protocol interval explanation and outcome, and structured named capabilities and gate status. Test required names and truthful closed-gate values.

## Additional reproducibility finding

6. **P2 — Dependency set is not adequately justified/pinned for a reproducible local install.** `backend/requirements.txt:5-6` leaves pytest ranged (`>=8,<9`) and adds unbounded `httpx2>=1.0`; source/tests use `httpx` (already pinned at line 4), and a repository search found no `httpx2` import or use. The installed `httpx2` is a separate next-generation client package, not required by this backend. Remove the unexplained package and pin the direct test dependency (or use an explicit constraints/lock strategy) so the documented pip-install command is reproducible. This is a secondary blocker to the contract/runtime findings above.

## Checks run

- `python -m pytest backend/tests -q` — **19 passed**.
- `python -m unittest discover -s tools/tests -v` — **54 passed**.
- Independent public API probes covered repeating weighted decimals, a minimum-positive q lane, boolean/number q values, valid and malformed exponent syntax, exponent overflow, duplicate IDs, malformed JSON, valid calibration mutation, and the valid extreme-eta/zero-tau failure. `"1e-1"` is accepted as a finite decimal string; malformed `"1e"` and an overflowing exponent are rejected, though with the wrong error envelope/code.
- Source review found no chain, wallet, credential, external API, or economic execution path in U1; documented `uvicorn` default binding remains loopback. No scope-creep blocker found.

**Disposition:** do not accept U1 until findings 1–5 are fixed and re-reviewed against fresh hashes. Finding 6 should be corrected as part of reproducibility cleanup.