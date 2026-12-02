# U1 escalation — Unicode/JSON boundary

**Status:** ESCALATION_REQUIRED; U1 is not accepted and U2 is blocked.

## Current verified snapshot

- Backend: **42 tests passed** with `backend/.venv/bin/python -m pytest backend/tests -q`.
- Documentation helpers: **55 tests passed** with `python -m unittest discover -s tools/tests -v`.
- Dependency lock installation and `pip check` passed; the canonical fixture SHA-256 remains `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.
- Source/test hashes are in `aidlc/spaces/default/intents/261129-ensemblelp-development/construction/u1-backend/code-generation/source-manifest.json`.
- Independent reviews 01–04 are preserved under `aidlc/spaces/default/intents/261129-ensemblelp-development/construction/u1-backend/code-generation/reviews/`.

## Remaining blocker

Review 04 (`review-04.md`) reproduced an escaped lone-surrogate `curator_id` (`"\\ud800"` in an ASCII JSON request):

- Forecast preview can misclassify the syntactically valid JSON input as `INVALID_JSON` while creating its canonical digest with non-ASCII encoding.
- Calibration preview can return an unhandled **HTTP 500** while serializing the response containing that ID.
- The frozen contract currently requires only a nonempty string ID; it does not declare a Unicode-scalar-only restriction.

This is a public-input validation/serialization boundary, not a chain or economic issue. All specifically requested extreme-weight, exponent, WAD, demo, metadata and lock checks otherwise passed in review 04.

## Bounded-loop decision

Three implementation/fix iterations have been used. The clarification prompt offered:

1. Authorize one focused JSON-safe serialization repair preserving the existing nonempty-string contract, with public surrogate regressions and a fresh spec review (recommended).
2. Stop with the tested-but-unaccepted backend and do not start U2.
3. Narrow the contract to Unicode scalar-valued IDs, reject lone surrogates with structured 400 responses, then authorize one focused repair/review.

The prompt timed out without a response. No fourth repair, contract change, quality approval, frontend implementation, external effect or deployment has been authorized or performed. A fresh explicit user decision is required before changing this state.

## Continuation authorization

The user subsequently said **“continue with building and coding this - be comprehensive”**. This authorizes the recommended focused JSON-safe serialization repair and continued gated development. The coordinator clarified the digest/response ASCII-escaping rule in the API contract and mapping without narrowing curator IDs. U1 must still pass fresh spec and quality reviews before U2 starts; the historical timeout and unaccepted review remain preserved above.
