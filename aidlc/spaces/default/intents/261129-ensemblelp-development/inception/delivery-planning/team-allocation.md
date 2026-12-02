# Team allocation

- **Coordinator**: owns shared contracts, AIDLC record, integration, final commands and external-effect boundaries.
- **U1 builder**: owns only backend source/tests/dependency documentation; strict TDD.
- **U2 builder**: owns only frontend shell/studio files after U1 review; strict TDD.
- **U3 builder**: owns diagnostic view files and coordinated wiring after U2 review.
- **U4 builder**: owns loop/evidence tooling after integrated source exists.
- **Fresh spec reviewer**: read-only comparison against the named Unit contract.
- **Fresh quality reviewer**: read-only correctness/security/maintainability review after spec pass.

No writer may approve its own work. No reviewer may authorize an external effect or expand the Unit scope.
