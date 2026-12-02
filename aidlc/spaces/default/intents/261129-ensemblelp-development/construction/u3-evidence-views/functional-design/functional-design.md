# U3 evidence-view functional design

## Objective

Complete the local console with observation, calibration, economics and evidence lenses while preserving the U2 studio path and the canonical evidence boundaries.

## Owned files

`src/components/ObservationPanel.tsx`, `CalibrationPanel.tsx`, `EconomicsPanel.tsx`, `EvidencePanel.tsx`, associated styles and tests; coordinated App wiring only after U2 review.

## Required behavior

- Observation distinguishes `NOT_STARTED` protocol observation from the declared synthetic math-example outcome.
- Calibration shows relative nats, observed/reference vectors and updated weights, with no return/alpha wording.
- Economics shows actual NAV/benchmark/fees/costs/exit as unavailable or not attempted, with `rho=0` policy context.
- Evidence copies and downloads the exact last server response, including source and `not_chain_commitment`.
- Every view retains the synthetic/local banner and has loading/error/empty semantics.
- Exact tables accompany charts; no tail hiding or color-only status.

## Verification

Add public UI tests for each lens, clipboard failure, download payload and prohibited-copy checks. Re-run U2 tests, typecheck and production build after integration. Browser-visual QA is separately recorded if available; build success alone is not visual acceptance.
