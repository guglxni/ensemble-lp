# User stories and personas

## Curator

**Given** the canonical fixture is loaded, **when** Alice changes her centre forecast from 40% to 50% and pays for the mass from adjacent bins, **then** she can submit the exact vector and see centre aggregate target mass move from 30% to 35%. She also sees that this is not a commitment or a capital movement.

## Evaluator

**Given** a computed target, **when** inspecting the execution panel, **then** the evaluator sees actual positions/liquidity are empty and allocation is not attempted. **When** inspecting economics, **then** unavailable values remain unavailable with reasons.

## Reviewer

**Given** a server response, **when** opening Evidence, **then** the reviewer can copy its exact SHA-256 preview digest and download the exact synthetic JSON, while reading the algorithm and non-chain-commitment labels.

## Failure reader

**Given** malformed input or an unavailable backend, **when** a request cannot succeed, **then** the interface names the failure and retains honest prior state rather than fabricating a successful chart.

## Personas

- **Curator**: numerate, wants control and provenance, not a trading-game interface.
- **Evaluator**: wants capital/evidence separation and quick answers to “did it actually happen?”
- **Reviewer**: wants reproducible artifacts, exact values, source boundaries and test evidence.
