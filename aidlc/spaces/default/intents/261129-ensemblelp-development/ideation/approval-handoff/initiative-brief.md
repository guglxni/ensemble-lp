# Initiative brief and decision log

## Decision

Proceed with a local, synthetic-only walking skeleton and a curated evidence console. Use the existing reviewed documents as product authority, AIDLC v2.11.5 as lifecycle structure, and loop engineering as the bounded implementation/review/write-back cycle.

## Alternatives considered

1. **Start with Solidity and real v4 integration** — rejected for this pass because exact adapter, fee/principal, allocation-fit and gas gates are unresolved.
2. **Build a static visual mockup only** — rejected because it would not prove the backend-to-frontend causal path.
3. **Add every researched sponsor/API integration** — rejected; no demonstrated utility and it would blur trust boundaries.
4. **Local deterministic vertical slice** — selected because it produces real executable evidence while keeping high-consequence claims closed.

## User authorization boundary

The user requested thorough development and frontend/UI/UX work. That authorizes local source files, dependencies and verification needed for this slice. It does not authorize credentials, wallet signatures, chain transactions, deployment, repository publication or event submission.
