VERDICT: PASS

# Kimi K3.1 Pro independent specification re-review 03

## Decision and scope

The repaired snapshot meets the requested U1/U2/helper local-synthetic specification gate. S01, S02, and S03 are closed, and regression spot-checks found no important remaining gap in K01–K12. No CRITICAL, IMPORTANT, or MINOR finding remains in this review's scope.

This is specification acceptance only for the exact measured snapshot. It is not production, protocol, economic, security-certification, deployment, wallet, transaction, public-network, screen-reader, contrast-certification, or physical-device approval. U3/U4 absence is expected and is not a defect. A separate fresh Kimi quality/security review can follow this PASS.

Only this report was written in the project. Independent probes, the disposable frontend copy, JSON reports, and build outputs were confined to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-spec-review-03-snapshot`. No source, test, documentation, configuration, manifest, lockfile, Git state, credential, wallet, chain, deployment, publication, package installation, or external state was changed. There is no Git repository.

## S01–S03 disposition

### S01 — PASS — Weight-sum errors follow the first dirty roster weight

**Implementation reviewed:** `frontend/src/components/ForecastEditor.tsx:35-63`, focus/ARIA at `frontend/src/components/ForecastEditor.tsx:70-89` and `:102-119`; submission and callback dependencies at `frontend/src/App.tsx:53-73`.

`validateForecasts(values, current.forecasts)` now compares each current weight with the same-position last-successful roster weight and selects the first differing row. With no baseline or no differing row, it deterministically selects row zero; an empty roster produces no nonexistent field path. `current` is included in the submit callback dependencies and changes only after a successful preview, so a server error does not replace the baseline.

Independent scratch-only public UI probes passed for:

- Alice-only `0.50 → 0.49`: only Alice invalid/described/focused.
- Bob-only `0.50 → 0.49`: only Bob invalid/described/focused.
- Both dirty: first-dirty Alice selected.
- Successful `0.60/0.40` preview followed by `0.50/0.49`: last successful roster, not fixture initials, used.
- Successful preview followed by server error and then the same weight mismatch: last successful roster retained.

Each public local-rejection case had exactly one `Curator weights must sum exactly to 1.` alert, correct `aria-invalid`/`aria-describedby` ownership and focus, no invalid association on the other curator, and zero additional preview calls. Direct validator controls also passed for no-baseline and no-dirty-row deterministic fallback. The retained vector-error and original Bob-weight regressions passed in the full suite. The coordinator's real-browser addendum independently records the same symmetric Alice/Bob behavior with no runtime errors.

### S02 — PASS — Forecast and calibration parsers accept backend-valid long curator IDs

**Implementation reviewed:** nonempty validator at `frontend/src/api/parsers.ts:33-38`; forecast roster at `:131-149`; calibration roster at `:267-281`; retained bounded metadata/diagnostics at `:184`, `:199`, and `:339-360`.

Both roster parsers now require only a nonempty string for `curator_id`, preserve exact case/identity, and reject exact duplicates. Independent 129- and 4,097-character mixed-case controls passed for both response families. Empty IDs and exact duplicates were rejected; forecast IDs `Curator` and `curator` remained distinct. Notice, fixture ID, calibration diagnostic decimal, error message, and error-field bounds still rejected over-limit controls.

An actual in-process FastAPI `POST /api/v1/forecast/preview` with a mixed-case 129-character ID returned HTTP 200, preserved both IDs' case/identity, returned centre `0.35`, and conserved exactly `1000000000000000000` WAD. The exact **1,101-byte** response, SHA-256 **`b4c5d7479ac2352a501b70868074774bf2cc119be338bf67e388f902e788a5f5`**, was then accepted by the real TypeScript `parseForecastPreviewResponse` through Vite SSR module loading. Object identity, the 129-character ID, case, and centre were preserved. No socket server was started.

### S03 — PASS — Generalized nonuniform `q0` is explicit and publicly verified

**Documentation reviewed:** `MATH.md:66-75` and `docs/development/API-CONTRACT.md:151-175`. **Implementation/regression reviewed:** `backend/ensemblelp/calibration.py:63-86` and `backend/tests/test_calibration.py:54-87`.

MATH and the API contract now explicitly distinguish the supplied positive five-bin reference `q0`, including nonuniform vectors, from the canonical fixture/normative uniform `0.2` example. They also state response-reference preservation and the synthetic/non-market-evidence boundary.

An independent public calibration probe using `["0.1","0.2","0.3","0.2","0.2"]` returned HTTP 200, preserved that exact reference, matched independently computed precision-60 Decimal relative-log scores, differed from the uniform canonical scores, and conserved exactly `1000000000000000000` updated WAD weight. Observed scores were:

- `0.011100751896720574563102784178804487390078864205066134484563`
- `-0.126429864308391707321583016747983524973558249022831561713182`

## K01–K12 regression disposition

| Finding | Disposition | Evidence on this snapshot |
|---|---|---|
| K01 | **PASS** | Independent exact rounding payload returned HTTP 400 with `CALIBRATION_ROUNDING_FAILURE`, message `rounded roster weight vanished; epoch requires failure`, and `fields:["request"]`; the reference helper raised the same message. Equal-score one-WAD control returned `["1","999999999999999999"]`. No donor repair remains at `backend/ensemblelp/calibration.py:127-144`. |
| K02 | **PASS** | Full malformed-2xx suite passed: schema/status, bins, decimals, WAD, execution, evidence, demo, calibration, and error envelopes fail closed. Valid-demo-then-malformed-preview retained 30%. Frontend and documentation error-code sets independently matched all eight codes, including `CALIBRATION_ROUNDING_FAILURE`; unknown codes remained rejected. S02 is closed. |
| K03 | **PASS** | Actual Vitest JSON contained five TS/TSX files and 35/35 passing tests, no JS tests. Scripts pin `vite.config.ts`; typecheck is non-emitting; build transformed 26 modules. All 18 retained generated artifacts matched their declared bytes/hash in both live and disposable copies after typecheck/build. |
| K04 / K12 | **PASS** | Original vector-focus and Bob-weight tests plus independent Alice/Bob/both-dirty/baseline probes passed with one associated alert, correct ARIA/focus, and zero local-rejection preview calls. |
| K05 | **PASS** | `ExecutionPanel.tsx:15-16` has distinct actual-position and actual-liquidity empty reasons; the full UI test retains `NOT_ATTEMPTED`, `No transaction`, `NOT_STARTED`, and `UNAVAILABLE`. |
| K06 | **PASS** | Independent actual audit CLI probes with outside-root Markdown symlinks, with and without origin metadata, each exited 1 with only structured `symlinked_document` findings, scanned only the ordinary document, emitted no traceback/outside path/sentinel, and left ordinary auditing active. Benign ordinary-only control exited 0. |
| K07 | **PASS** | Actual fixture CLI at ambient Decimal precisions 6, 28, and 50 each exited 0 with empty stderr and byte-identical 1,347-byte output, SHA-256 `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`. |
| K08 | **PASS** | Phone CSS at `frontend/src/styles/app.css:134-164` stacks `.bin-fields` to one column with 44px inputs; styles regression passed. Final real-browser evidence records 320px `scrollWidth=320`, one 232px column and 232×44px inputs, plus 640px/1440px no-overflow geometry. Browser geometry was not rerun in this review. |
| K09 | **PASS** | `.demo.json` remains hash-identical and explicitly classified stale/non-evidence. First-party runtime/test scan and built dist scan found no stale-demo reference. Its retention is acceptable because actual exclusion was checked. |
| K10 | **PASS** | Full `ruff check --no-cache backend/ensemblelp backend/tests tools` exited 0. |
| K11 | **PASS** | Editor help and frontend README explicitly document canonical plain decimals/no exponents and the wider API grammar. Parser tests preserve valid exponent-form response strings and render them correctly. |

## Executed gates and actual results

Commands ran from the project root except frontend commands, which used the hash-matched disposable snapshot with its `node_modules` linked to the already-installed local dependency tree. No packages were installed or updated.

| Command / check | Exit | Actual result |
|---|---:|---|
| `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider` | 0 | **67 passed** in 0.23s |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` | 0 | **59 passed**, 0 failed/skipped |
| `npm --prefix <scratch>/frontend run test -- --run --reporter=json --outputFile=<scratch>/vitest-report.json` | 0 | **5 files, 35 passed**, 0 failed/pending |
| Vitest JSON collection audit | 0 | ApiValidation **7**, App **18**, modulePolicy **2**, parsers **7**, styles **1**; every collected file TS/TSX |
| `npm --prefix <scratch>/frontend run typecheck` | 0 | `tsc --noEmit --pretty false`; no diagnostics |
| `npm --prefix <scratch>/frontend run build` | 0 | Vite 8.4.0; **26 modules**; three dist outputs |
| `ruff check --no-cache backend/ensemblelp backend/tests tools` | 0 | All checks passed |
| `backend/.venv/bin/python -m pip check` | 0 | No broken requirements |
| `pip-audit -r backend/requirements.lock.txt --progress-spinner off` | 0 | No known vulnerabilities found at review time |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/audit_docs.py --workspace` | 0 | **196 declared and enumerated**, zero fixture/document findings |
| Independent scratch `review03.test.tsx` | 0 | **1 file, 9 passed**: S01 public/baseline/fallback, S02 long-ID/identity/bounds |
| Actual backend response → real TS parser | 0 | Exact 129-ID response accepted; no socket server |
| Independent backend/math/symlink probe | 0 | Long-ID forecast, nonuniform score/WAD, K01, three fixture precisions, and symlink CLI variants all passed |
| Generated-artifact post-build comparison | 0 | **18/18 live and 18/18 scratch artifacts unchanged** |
| Final listener checks | 0 | No TCP listener on 5173 or 8000 |

The 196-document count is consistent with the repair receipt's 195 plus the subsequently added browser QA addendum. The Vitest JSON report SHA-256 is **`0ab7c756aadaacd102e1f8b7f6cee885474f1c32d01a200e50d9fba51611a0cb`**. Build outputs were `dist/index.html`, `dist/assets/index-B49tq4XS.css`, and `dist/assets/index-DY_VxkP6.js`.

Runtime observed: backend and tools Python 3.12.6, Node 26.7.0, npm 11.19.0, Ruff 0.15.0, Vitest 5.1.2, Vite 8.4.0.

## Snapshot and integrity verification

Authoritative manifest: `verification/KIMI-REPAIRED-MANIFEST.json`.

- Independently measured manifest SHA-256: **`fa5cded5cd07b053d34facc27a0fdc3bb8692824baa967330f1264f50026ea17`**.
- Initial and post-review checks each measured **70 file entries + 12 evidence entries = 82/82**, totaling **635,835 bytes**, with **0 missing, symlink, byte-count, or hash mismatches**.
- Classification count matched: **52 first-party source/config + 18 generated/non-authoritative** files.
- Canonical fixture SHA-256 remained **`3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`**.
- Generated artifact retention is acceptable only as actually exercised here: explicit TypeScript Vite config/resolution, TS/TSX-only test collection, non-emitting typecheck, successful 26-module build, unchanged generated files, and no stale-demo runtime/dist reference.
- No manifest entry changed during review.

## Scope limits

All product probes were local and synthetic: FastAPI `TestClient`, jsdom, parser/module loading, CLI fixtures, and disposable filesystem controls. The coordinator's separate loopback browser evidence was reviewed but not rerun. No real protocol, wallet, transaction, deployment, economic, APY/TVL, external-provider, or production behavior was exercised or approved. Dependency/advisory results are point-in-time local evidence, not a production security certification.
