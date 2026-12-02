# U1 backend functional design

## Objective

Implement the frozen local API in `docs/development/API-CONTRACT.md` with deterministic arithmetic and explicit synthetic/execution boundaries.

## Files

- `backend/ensemblelp/__init__.py`
- `backend/ensemblelp/domain.py` — Decimal/Fraction validation, aggregation, WAD conversion, calibration
- `backend/ensemblelp/fixtures.py` — canonical fixture loading and demo construction
- `backend/ensemblelp/api.py` — FastAPI app, typed request/response models and error handling
- `backend/tests/test_domain.py`
- `backend/tests/test_api.py`
- `backend/requirements.txt`
- `backend/README.md`

## Public behavior

- `GET /api/v1/health` returns process liveness and `chain_effects=false`.
- `GET /api/v1/demo` returns the canonical fixture, initial/changed previews, calibration and closed capabilities.
- `POST /api/v1/forecast/preview` returns exact aggregate strings and WAD strings, with `NOT_ATTEMPTED`, `NOT_STARTED`, `UNAVAILABLE` execution fields.
- `POST /api/v1/calibration/preview` returns relative log scores/losses/updated weights using the documented sign.

## TDD sequence

1. Write a focused failing domain test for the canonical aggregate and run it; confirm failure is missing behavior.
2. Implement minimal validation/aggregation and run focused green.
3. Add WAD exact-sum, malformed input, duplicate identity and calibration sign tests one behavior at a time.
4. Write API tests before endpoint implementation; run red, then minimal FastAPI wiring and green.
5. Run the complete backend suite and existing documentation helper suite.
6. Record actual commands, versions, counts and source hashes for coordinator review.

## Non-goals

No chain adapter, database, wallet, signing, external API, live oracle, actual NAV, fee, position or transaction model. No fallback aggregate on invalid input. No modification of approved `tools/` helpers or canonical fixture bytes.
