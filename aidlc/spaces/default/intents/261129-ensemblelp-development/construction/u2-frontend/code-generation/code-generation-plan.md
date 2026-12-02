# U2 code-generation plan

After U1 spec and quality approval, implement the frontend shell and forecast studio against the frozen API. Own only the assigned frontend files. Use strict TDD for load, edit/submit/result, validation, stale and error paths. Do not add diagnostic lenses before the studio path passes review.

Canonical checks: `npm --prefix frontend run test -- --run`, `npm --prefix frontend run typecheck`, `npm --prefix frontend run build`. The coordinator will create the source manifest and review records after actual implementation.
