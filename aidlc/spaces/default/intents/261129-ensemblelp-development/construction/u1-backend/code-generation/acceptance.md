# U1 local backend acceptance

**Status:** ACCEPTED for the documented loopback-only synthetic U1 scope.

## Hash-bound reviews

- Specification: `reviews/review-07.md` — **PASS**, SHA-256 `fd55a9a2c706945fbd5c7deecae6c6ce5cbb3cb638501668d6c0abae504d667a`.
- Quality/security: `reviews/quality-review-02.md` — **APPROVED**, local U1 quality/security only.
- Accepted `source-manifest.json` SHA-256: `17d7f6bb83ae3107e53d9c443b5b30b71807e41a7ed13fb7858551c41830c3a3`.
- Both reviews independently matched **18/18** source/test/contract/fixture entries. Coordinator re-measured the same manifest after review completion.

## Executed evidence

- `backend/.venv/bin/python -m pytest backend/tests -q` — **64 passed**.
- `python -m unittest discover -s tools/tests -v` — **55 passed**.
- Ruff and compileall passed.
- Complete 24-package lock installs with exact versions; `pip check` passed.
- `pip-audit` audited the complete resolved lock and reported **No known vulnerabilities found**.
- Public probes cover exact WAD aggregation, calibration/sign/saturation boundaries, extreme weights/vectors/caps, literal Unicode/whitespace IDs, ASCII-safe JSON/digests, structured errors, deterministic demo and fixture recomputation.

## Residual limits

- Missing/corrupt packaged fixture fails closed with generic 500; the shipped fixture is hash-bound. A narrow FIXTURE_NOT_FOUND/404 mapping remains optional.
- No application-level request/ID size cap; accepted only for the unauthenticated loopback-only local slice. Public/shared deployment requires a new ingress/security design.
- Dependency lock pins versions, not artifact hashes.

This acceptance does not cover production deployment, public exposure, Uniswap/v4 integration, wallet/transaction behavior, real observation, LP economics, protocol security or profitability. U2 must preserve these boundaries and obtain its own spec and quality reviews.
