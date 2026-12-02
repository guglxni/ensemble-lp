# U1 code-generation plan

Implement `backend/ensemblelp/domain.py`, `fixtures.py`, `api.py`, package initialization, `backend/tests/`, `backend/requirements.txt` and `backend/README.md` against `docs/development/API-CONTRACT.md`.

Use strict vertical TDD: canonical aggregate RED→GREEN; exact WAD and validation RED→GREEN; calibration RED→GREEN; API health/demo/preview/error RED→GREEN; full backend and existing helper suites. Do not edit the canonical fixture, existing tools, frontend or AIDLC records.

The coordinator will write `source-manifest.json`, `code-summary.md`, review records and final traceability from actual files after the builder returns. No native AIDLC plan-approval receipt is claimed; the user's explicit local-development request is the scope authorization.
