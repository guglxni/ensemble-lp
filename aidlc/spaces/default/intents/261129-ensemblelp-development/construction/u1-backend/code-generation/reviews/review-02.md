# U1 backend independent specification re-review

**Verdict: REQUEST_CHANGES**  
**Scope:** fresh, read-only review of U1 against the frozen API contract and development plan after repair. This verdict applies to the exact hashes below. Only this review file was created; no implementation, tests, fixtures, or other project documents were modified.

## Hash-bound scope

The repository root has no Git metadata, so there is no trustworthy base/HEAD or diff to report. Hashes were measured against current bytes during this review. Relevant implementation, test, dependency, and fixture hashes:

| File | SHA-256 |
|---|---|
| `backend/ensemblelp/api.py` | `d6276710784173a8f1937eaae7b8ae3301c4948a2afab79bcba014092357728f` |
| `backend/ensemblelp/domain.py` | `c6b567a484a8cd614b30e061f113d7cdff2a71d28d7e085cef31e31fc9fc0a12` |
| `backend/ensemblelp/calibration.py` | `47cf2f99af27c23e28fa48467d40509e2588eab7800546b07dd1a03dc7eb5a21` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/requirements.txt` | `b16e51cf6d62b51dcf35f6369f94aea0a797a5272937269ed5f53f4dae9b4f42` |
| `backend/README.md` | `d8d642658a6db0001317ce7730734600cf42b74b12a3e4f9d282144bfab102da` |
| `backend/tests/test_api.py` | `6b5975d33c90046dd6e63f0e630db9727ca2f29a855763c7c9b499bf3288fbe8` |
| `backend/tests/test_calibration.py` | `700495bd0feba586d7bd618774508d66a92dcbaad9ad6bc51805fbb950beaa4c` |
| `backend/tests/test_calibration_boundaries.py` | `3de3ca1a63afcbedf873dfec456bdc23a11907d25264691bb862d3cac9862357` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `f9426f157062bbb859a8a3db049da9c3b2d1ea102dfb831a4b59ef9de884ec7a` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `a00e3968864ec0e95b7336e339344d52abba10abf5c55fd7a1961262badb45ac` |
| `backend/tests/test_forecast_validation.py` | `bf3e3e5a2535cd8f310098471fc72094f7e4bb55af982c28d4f47ab3b6cd38ae` |
| `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |
| `docs/development/API-CONTRACT.md` | `df644844aa9f995338dab67122b7ad8f641ae954a94ebb55d3338590ea489d8b` |
| `DEVELOPMENT.md` | `0a14998a32851be994097dbe9df640e4ea8e931719aa14c41656268c7850a79a` |
| Prior review `review-01.md` | `ee53a1b7e7e2729133412706570dc85ad0b416f806d2e24b2af6044a595dacd` |
| U1 functional design | `119f60ea2f24c5ed4853cde9b5fa5f38222ed4b8481836f644d60fbc7852a987` |

## Findings

1. **P1 — Valid finite calibration parameters can still escape as HTTP 500 at the Decimal exponent boundary.** `backend/ensemblelp/calibration.py:87-90` multiplies the accepted `eta` and `loss` in a Decimal context configured with `MAX_EMAX`, but does not handle Decimal overflow. The API validates `eta` only as a finite decimal string and positive (`calibration.py:62-68`); there is no upper bound in the frozen contract. Public reproduction (`POST /api/v1/calibration/preview`, JSON):

   ```json
   {
     "schema_version": 1,
     "predictions": [
       {"curator_id":"less_loss","q":["0.1","0.225","0.225","0.225","0.225"]},
       {"curator_id":"more_loss","q":["0.05","0.2375","0.2375","0.2375","0.2375"]}
     ],
     "observed":["1","0","0","0","0"],
     "reference":["0.2","0.2","0.2","0.2","0.2"],
     "prior_weights":["0.5","0.5"],
     "eta":"9.9e999999999999999999","tau":"0","loss_cap":"2"
   }
   ```

   Both forecast vectors are valid and sum to one; computed losses are finite and unequal (`ln(2)` and `ln(4)`). The request returns `500 Internal Server Error` with `TestClient(..., raise_server_exceptions=False)`, not the allowed validation error. The nearby `product == Infinity` handling does not protect this case because the Decimal multiplication may raise before assigning a value. Handle extreme products in a stable/log-domain way or explicitly bound `eta` in the contract and return the specified validation envelope for out-of-domain values; add this public regression.

2. **P2 — Root-level calibration schema errors emit an empty string as a field path.** `backend/ensemblelp/api.py:120-122` joins the Pydantic error location. For a valid JSON top-level array (e.g. `POST /api/v1/calibration/preview` with body `[]`), the actual response is HTTP 400:

   ```json
   {"error":{"code":"INVALID_SCHEMA","message":"Request validation failed.","fields":[""]}}
   ```

   `fields` is an array now, but `""` is not a usable field path as required by contract §4, which says the client displays the path. Map an empty Pydantic location to a stable root path such as `request`; assert this for non-object JSON bodies. Ordinary duplicate, malformed JSON, wrong-bin, bad-weight, and invalid-observation envelopes were independently exercised and correctly return their allowed codes and nonempty paths.

3. **P2 — The install is pinned at the direct-requirement layer, but not reproducible as the README claims at the resolved dependency layer.** `backend/requirements.txt:1-7` pins the listed direct packages, including the correctly identified `httpx2==2.16.2` and `pytest==8.4.2`. However, FastAPI `0.133.1` declares `starlette>=0.40.0` with no upper bound, and Starlette is not pinned or constrained. The current tested environment resolves Starlette `1.10.0`; its `TestClient` implementation is material to the stated `httpx2` dependency. A fresh `pip install -r backend/requirements.txt` can resolve a different Starlette version, so these requirements alone do not freeze the dependency graph, despite `backend/README.md:23` describing the exact local dependency versions as listed. Pin/constrain the relevant transitive dependency or add a lock/constraints file and use it in the documented install. This is reproducibility debt, not a failure of the current environment.

## Original review disposition

- **WAD/decimal aggregate mismatch:** fixed. Public repeating-decimal reproduction now returns `aggregate_q=["0.166666666666666667","0.233333333333333333","0.2","0.2","0.2"]`; independently rendered WAD entries match exactly and sum to `10^18`.
- **Error codes / fields array:** fixed on ordinary public validation paths. Duplicate, malformed JSON, wrong q cardinality, bad weight, and bad observation probes returned `DUPLICATE_CURATOR`, `INVALID_JSON`, `INVALID_FORECAST`, `INVALID_WEIGHT`, and `INVALID_OBSERVATION`, respectively. Finding 2 above is the uncovered root-schema corner case.
- **Demo calibration overwrites:** fixed. With only `observed_outcome_for_math_example` patched to `["0.10","0.10","0.40","0.25","0.15"]`, the public demo reflected the new observation and recomputed scores, losses, and weights all changed.
- **Original exact `tau=0`, `eta=1e100` crash:** fixed for its equal-loss case. The public exact request returns 200 and equal WAD weights; `tau=0` and `tau=1` boundary probes also return 200. An unequal-loss probe at `eta=1e100` returns the expected lower-loss-dominant result (`["999999999999999999","1"]` WAD), not an equal-prior fallback. Finding 1 is a distinct, higher finite-exponent case not covered by the regression suite.
- **Observation/capability metadata:** fixed. Demo includes a synthetic-only explanation, five observed outcome values, named local capabilities, and closed integration gates.
- **Dependency finding:** direct dependency pins and `httpx2` import rationale are now present; `pip check` passes. Full transitive graph is still not locked (Finding 3).

## Adversarial probes and disposition

- **Repeating aggregation:** public API returned the expected canonical WAD rendering, exact string equality after Decimal rendering, WAD sum `1000000000000000000`.
- **Tiny positive lane:** valid public vector with its smallest allowed q lane `0.000001` was accepted and returned `1000000000000` WAD for that lane. A below-minimum vector is rejected by public validation before aggregation. The guard in `make_preview` for an unrepresentable positive lane is fail-closed and appropriate as defense in depth; it is not reachable through currently valid q input because every accepted curator lane is at least `10^-6`.
- **Calibration extremes:** equal-loss exact original case, unequal losses at `eta=1e100`, and tau endpoints worked. The finite exponent-boundary case in Finding 1 fails closed neither as a result nor as a 4xx—it returns 500. No evidence that the unchanged-prior fallback branch is reached by the tested valid cases; it was not counted as a defect without a reachable reproduction.
- **Scope:** source search found no chain client, wallet, transaction submission, or external API call in `backend/ensemblelp`. Responses remain explicitly synthetic/unavailable; no chain, execution, or economic claim regression found.

## Commands and actual results

From `/Users/aaryanguglani/Projects/ensemble-lp`:

- `backend/.venv/bin/python -m pytest backend/tests -q` — **29 passed**.
- `backend/.venv/bin/python -m unittest discover -s tools/tests -v` — **54 passed**.
- `backend/.venv/bin/python -m pip check` — **No broken requirements found**.
- `backend/.venv/bin/python -m pip install -r backend/requirements.txt` — all listed exact direct requirements already satisfied; current resolution reports FastAPI `0.133.1`, Starlette `1.10.0`, Python `3.12.6`, and `httpx2` `2.16.2`.
- Independent `TestClient` probes: repeating WAD equality, minimum public q lane, error taxonomy, fixture mutation, demo metadata, tau endpoints, equal/unequal extreme calibration, root-array calibration validation, and exponent-boundary calibration. The latter returned HTTP 500 as in Finding 1; root-array fields were `[""]` as in Finding 2.
- Hash command: `shasum -a 256` over all backend source modules, backend tests, fixture, API contract, and development plan; results are tabulated above.

## Disposition

Do not approve U1 yet. Fix Finding 1 and add its exact public regression; repair root-level validation paths and test them; and lock/constrain the transitive dependency layer if the README continues to claim a reproducible exact local install. Existing source/test suites pass, but they do not cover these findings and do not override the public repros.
