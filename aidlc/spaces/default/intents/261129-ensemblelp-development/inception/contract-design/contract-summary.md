# Contract summary

The local frontend and backend share `docs/development/API-CONTRACT.md` version 1.0.0.

- `GET /api/v1/health`: process liveness only.
- `GET /api/v1/demo`: canonical fixture and deterministic derived examples.
- `POST /api/v1/forecast/preview`: exact five-bin weighted aggregate and explicit execution absence.
- `POST /api/v1/calibration/preview`: synthetic relative log scores and bounded weights.

All decimal values are strings. All preview evidence is `SYNTHETIC`; `preview_digest` is SHA-256 and not a chain commitment. `null` is unavailable, not zero. Errors are structured and do not trigger fallback data.

The future Solidity ABI and direct-core adapter are separate contracts and are not implemented by this local HTTP API.
