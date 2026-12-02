# Local requirements analysis

## Functional

- FR-01 Load the canonical Alice/Bob fixture without altering its values.
- FR-02 Validate five-bin forecasts and positive weights with exact decimal semantics.
- FR-03 Aggregate valid forecasts deterministically and return decimal plus WAD representations.
- FR-04 Compute the documented relative log score and bounded weight update for a synthetic observation.
- FR-05 Expose health, demo, forecast preview and calibration preview endpoints.
- FR-06 Display editing, aggregation, execution absence, observation/calibration, economics unavailability and evidence export in a responsive frontend.
- FR-07 Preserve server errors and stale states rather than replacing them with plausible data.

## Non-functional

- NFR-01 No chain effects, credentials or external writes.
- NFR-02 Exact decimal strings on the wire; no JavaScript numeric conversion of WAD values.
- NFR-03 Accessible labels, keyboard operation, textual status and chart alternatives.
- NFR-04 Deterministic tests, pinned dependencies, typecheck and production build.
- NFR-05 Hash-bound independent spec and quality reviews.
- NFR-06 Documentation and UI copy distinguish synthetic arithmetic from protocol/economic evidence.

## Acceptance trace

FR-02/03 map to MVP-01 arithmetic only. FR-06 maps to the presentation portion of MVP-09. No local criterion closes MVP-02 through MVP-08 or the real protocol portion of MVP-10.
