# Bolt plan and risk sequencing

## Bolt 1 — walking skeleton (U1)

Write failing backend behavior tests, implement the smallest deterministic domain/API path, and prove the canonical 30% → 35% response plus structured rejection paths. Independent spec review precedes quality review.

## Bolt 2 — frontend studio (U2)

Consume the reviewed API contract. Build the accessible shell and forecast editor, wire the real HTTP client, and test the user-visible edit/submit/result path. No static-only success mock is accepted as integration evidence.

## Bolt 3 — evidence lenses (U3)

Add observation, calibration, economics-unavailable and evidence export views. Test empty/error/stale semantics and prohibited copy.

## Bolt 4 — loop closure (U4)

Run the manual bounded loop, regenerate source/test manifests, rerun all gates, and obtain fresh integrated reviews. Stop with remaining protocol gates explicitly listed.

## Risk order

1. Shared numeric/schema drift — freeze contract and test exact strings.
2. False evidence implication — review every status/copy path and actual-vs-target panel.
3. UI/API mismatch — real HTTP client tests and coordinator integration.
4. Accessibility/responsive defects — semantic controls, exact tables and viewport checks where available.
5. Protocol unknowns — keep U5/U6 closed rather than filling them with mocks.
