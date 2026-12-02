# Kimi repair record: Q03 and Q04

Status: **REPAIRED; AWAITING FRESH REVIEW**. This is an implementation and verification record, not self-approval.

## Q03 — strict request JSON constants

`backend/ensemblelp/api.py` now routes both POST endpoints through one `_request_json()` helper. It reads the same raw request body and calls `json.loads(..., parse_constant=_reject_json_constant)`. The callback raises `ValueError` for `NaN`, `Infinity`, and `-Infinity`, so the existing handlers return the bounded response:

```json
{"error":{"code":"INVALID_JSON","message":"Malformed JSON request.","fields":["request"]}}
```

Existing `RequestError` and `ValidationError` handling remains in place and is not remapped by the helper. Existing malformed-JSON and invalid-UTF-8 tests remain in the full suite.

`backend/tests/test_api.py` adds six public raw-body regressions: each constant on each of forecast and calibration. Two valid raw-body controls, one per endpoint, assert HTTP 200 and a successful result field.

### RED against unmodified implementation

```sh
PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests/test_api.py -q -p no:cacheprovider -k 'nonstandard_json_constants or valid_raw_json_controls'
```

Exit **1**: **6 failed, 2 passed, 6 deselected**. Every constant case failed because the old decoder produced `INVALID_SCHEMA`; both benign controls passed.

### GREEN after minimal implementation

The same focused command exited **0**: **8 passed, 6 deselected**.

```sh
PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider
```

Exit **0**: **75 passed** in 0.24s.

```sh
PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests --collect-only -q -p no:cacheprovider
```

Exit **0**: **75 tests collected**, including all six named constant cases and both valid controls.

```sh
ruff check --no-cache backend/ensemblelp/api.py backend/tests/test_api.py
```

Exit **0**: all checks passed.

## Q04 — remove unused frontend test dependency

The authoritative TS/TSX test tree had no `@testing-library/user-event` or `userEvent` usage. The direct pin was removed offline without scripts:

```sh
npm --prefix frontend uninstall --save-dev @testing-library/user-event --offline --ignore-scripts
```

Exit **0**: npm reported **1 package removed**, 99 packages audited, and 0 vulnerabilities.

Package diff, checked programmatically against pre-change copies:

- `frontend/package.json`: removed only `@testing-library/user-event` **14.6.13** from `devDependencies`.
- `frontend/package-lock.json`: removed the same root devDependency and only the `node_modules/@testing-library/user-event` package entry.
- Lock package entries changed from **145 to 144**. No entries were added; apart from the root dependency list, no retained entry changed.
- Scripts, production dependencies, all other direct pins, and all other versions are unchanged.

### Frontend verification

```sh
npm --prefix frontend ls --depth=0
```

Exit **0**: **12 direct pins** listed and consistent; `@testing-library/user-event` is absent.

```sh
npm --prefix frontend run test -- --run --reporter=json --outputFile=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-quality-minor/vitest-report.json
```

Exit **0**. The JSON report was reopened and checked: **5 TS/TSX files, 35 passed, 0 failed, 0 pending**. Files: `ApiValidation.test.tsx`, `App.test.tsx`, `modulePolicy.test.ts`, `parsers.test.ts`, and `styles.test.ts`. Report SHA-256: `72d98194c52190f6b18ec71166499e42d0d4c3dd0dc64c1a1e0932c73360a42d`.

```sh
npm --prefix frontend run typecheck
```

Exit **0**: `tsc --noEmit --pretty false`; no diagnostics.

```sh
npm --prefix frontend run build
```

Exit **0**: Vite 8.4.0, **26 modules transformed**, with `dist/index.html`, `dist/assets/index-B49tq4XS.css`, and `dist/assets/index-DY_VxkP6.js` emitted.

Runtime observed: Python 3.12.6 through `backend/.venv/bin/python`, Node 26.7.0, npm 11.19.0, and Ruff 0.15.0.

## Final changed-file hashes

| File | SHA-256 |
|---|---|
| `backend/ensemblelp/api.py` | `531ad146e7052e5c0fb69da162142f98439344c9ffff9df03bc14653b55a5ea4` |
| `backend/tests/test_api.py` | `0506265146d64bf0defd67402d1847dd6f0c983265d26e048bf35fc8887bd02e` |
| `frontend/package.json` | `b4df6d372dd2488e290a317aecc40791dd4e24f9557d51421d5d5d800a554cdf` |
| `frontend/package-lock.json` | `aa7bd7f5dd1e7ab1cc861ddfd3e862d5d5fc4b13252ab196c751b81b6c2c9885` |

## Audit and review status

Only Q03/Q04 backend/frontend checks were run. The disjoint documentation-audit repairs and their audit status are owned by another worker; this record neither assesses nor approves them. No tools/audit files, other frontend source, Git state, credentials, wallet/chain/deployment/publication state, `AGENTS.md`, or `CLAUDE.md` were changed. Fresh specification and quality/security reviews are still required.
