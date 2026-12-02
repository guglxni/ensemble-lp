# Kimi repair receipt: calibration rounding error code

## Scope and contract

- Repository root: `/Users/aaryanguglani/Projects/ensemble-lp`
- Contract: `docs/development/API-CONTRACT.md` lines 173-185 and 201 document HTTP 400 `CALIBRATION_ROUNDING_FAILURE` with the exact message and `fields: ["request"]` used by the regression test.
- Production change: added only `CALIBRATION_ROUNDING_FAILURE` to `ERROR_CODES` in `frontend/src/api/parsers.ts`.
- Regression change: added a focused parser test that rejects `CALIBRATION_ROUNDING_FAILURE_UNKNOWN`, then requires the exact documented envelope to be accepted and returned by identity (`toBe`), preserving the original object.
- Success parsers were not changed. Arbitrary or prefix-matching error codes remain rejected.

## Runtime identity

- Resolved npm launcher: `/opt/homebrew/bin/npm`
- Resolved Node runtime: `/opt/homebrew/bin/node`
- npm version: `11.19.0`
- Node version: `v26.7.0`
- Vitest reported by the test runs: `v5.1.2`
- Vite reported by the build: `v8.4.0`

## TDD and verification evidence

All commands below were run from the repository root.

| Stage | Exact command | Exit | Observed result |
|---|---|---:|---|
| RED, before production edit | `npm --prefix frontend run test -- --run src/test/parsers.test.ts` | 1 | 1 test file failed; 5 tests total: 1 failed, 4 passed. The new test failed at `parseApiErrorEnvelope` with `ResponseValidationError: Invalid server response at error.code: expected a documented API error code.` The unknown-code negative control executed before this intended failure. |
| Focused GREEN, after one-code allowlist edit | `npm --prefix frontend run test -- --run src/test/parsers.test.ts` | 0 | 1 test file passed; 5 tests passed. |
| Full frontend suite | `npm --prefix frontend run test -- --run` | 0 | 5 test files passed; 28 tests passed. |
| Typecheck | `npm --prefix frontend run typecheck` | 0 | `tsc --noEmit --pretty false` completed with no diagnostics. |
| Production build | `npm --prefix frontend run build` | 0 | Typecheck and Vite build passed; 26 modules transformed. |

## SHA-256 evidence

Hash command before edits:

```sh
shasum -a 256 frontend/src/api/parsers.ts frontend/src/test/parsers.test.ts docs/development/API-CONTRACT.md frontend/package.json
```

| File | Before edits | Final |
|---|---|---|
| `frontend/src/api/parsers.ts` | `81722b410bc38713f038d9d920f82a4451e4a46013008eade7654b458b2c24a2` | `e8864e17132879de74d6e2256f4b5cf6eafac31f096b050f96ca551e3b6ec278` |
| `frontend/src/test/parsers.test.ts` | `541ce484d65ead6a890b9e0e9ca30ce01170e3db55019280eb45b09faa9f13b2` | `090d9eba2da9177b2a33f0a3fb78f2040c91c81b2348623f4d03f925a3c73538` |
| `docs/development/API-CONTRACT.md` | `dd5f01aa4607e146540e57ead42c73735c8d5ba7dc470201b53053120963d668` | `dd5f01aa4607e146540e57ead42c73735c8d5ba7dc470201b53053120963d668` (unchanged) |
| `frontend/package.json` | `f69638e1d801c3f1f171bc4723f36bd531cc4898155cc68ed57642d160fa28b0` | `f69638e1d801c3f1f171bc4723f36bd531cc4898155cc68ed57642d160fa28b0` (unchanged) |

The final test hash is also the RED test hash: the test file was not changed after the observed RED run. The final hash command was the same `shasum` command shown above.

## Review status

Implementation and local verification are complete. This receipt is not self-approval; fresh Kimi review is still required.
