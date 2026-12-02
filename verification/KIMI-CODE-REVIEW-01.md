VERDICT: REQUEST_CHANGES

# Kimi K3.1 Pro independent code review 01

## Decision and scope

The current backend passes its existing tests, but the complete local implementation is not ready to continue. There are **8 IMPORTANT** and **4 MINOR** confirmed findings; no CRITICAL finding was reproduced. The most consequential issues are a backend/reference rounding-policy disagreement, unchecked frontend success responses, generated JavaScript shadowing TypeScript during tests, a red frontend suite, and documentation-audit symlink escape behavior.

This was a fresh read-only review of all **57 baseline files**, not an endorsement of earlier reviews. No source, test, documentation, configuration, manifest, lockfile, Git state, credential, wallet, chain, deployment, or publication action was changed. Temporary executable copies/probes were confined to reviewer scratch space; the only project file written is this report.

**Any approval implied by individual passing checks is limited to the named local synthetic code paths. This report is not production, protocol, economic, security-certification, deployment, wallet, transaction, or public-network approval.**

## Snapshot and file coverage

Authoritative scope: [`verification/KIMI-REVIEW-BASELINE.json`](KIMI-REVIEW-BASELINE.json), SHA-256 `81e2207005b45661969a64062c7235dc421732264b16a624f061519a80f242c1`.

| Area | Files reviewed | Coverage |
|---|---:|---|
| Backend | 16 | All `backend/ensemblelp/*.py`, all eight backend test files, both requirement files, and backend README |
| Tools | 4 | Both helpers and both complete helper test files |
| Frontend | 37 | Every current `frontend/src/**/*` source/generated/test file, `.demo.json`, HTML, package manifest/lock, Vite/TypeScript files |
| **Total** | **57** | **335,601 bytes; every manifest entry read or parsed** |

At both the initial and pre-report integrity checks, all 57 live files and all 57 immutable-copy files matched the manifest's byte counts and SHA-256 values (**114 file checks, 0 changes/missing**). The immutable copy was `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-review-baseline`. There is no Git repository, so no Git diff or revision is claimed.

Canonical fixture SHA-256: `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`. Frontend `.demo.json` SHA-256: `5d49e87b7acd54642801d635363d8c9c73e9fafd29b1324dbee3402cb37f1454`.

## Confirmed findings

### K01 — IMPORTANT — Backend and canonical math helper disagree on sub-WAD roster rounding

**Locations:** `backend/ensemblelp/calibration.py:127-142`; `tools/math_fixture.py:87-105`; `MATH.md:137`, `MATH.md:173-182`.

The backend computes cumulative-WAD weights and then silently repairs every zero entry by subtracting one unit from the largest entry. The reference helper instead raises `ValueError("rounded roster weight vanished; epoch requires failure")`. The mathematics document specifies ordered cumulative boundaries and says to fail if a positive lower bound cannot be preserved; it does not specify the backend's donor-repair pass.

A new public-API probe used two valid predictions, priors `["0.000000000000000001", "0.999999999999999999"]`, `eta="1"`, `tau="0"`, and `loss_cap="2"`:

- Backend: HTTP 200, `updated_weights_wad = ["1", "999999999999999999"]`.
- The reference helper, given the backend's scores and the same parameters: `ValueError: rounded roster weight vanished; epoch requires failure`.

Thus two first-party implementations produce different outcomes for the same bounded update. Existing backend tests that expect a donated unit do not resolve the specification conflict.

**Smallest corrective action:** choose and document one rounding/failure policy, then align backend, reference helper, MATH/API documentation, and public regression tests. If the current reference/MATH policy governs, return a structured calibration error when a positive member rounds to zero instead of applying the donor loop.

### K02 — IMPORTANT — Successful frontend responses are cast without runtime validation and missing data becomes zero

**Locations:** `frontend/src/api/client.ts:24-50`; `frontend/src/App.tsx:81-90`, `frontend/src/App.tsx:109-112`; `frontend/src/components/DistributionChart.tsx:4-13`, `frontend/src/components/DistributionChart.tsx:17-25`, `frontend/src/components/DistributionChart.tsx:29-50`; contract requirements at `docs/FRONTEND-BACKEND-MAPPING.md:29-52`.

`request<T>` ends with `(await response.json()) as T`; it validates neither success schema nor status, bin order/count, decimal grammar, WAD conservation, execution state, or evidence markers. The UI then uses `?? '0'`, and chart `ratio()` maps an invalid decimal to `0n`. This violates the mapping's requirements to reject unexpected bins/status and never substitute zero for unavailable data.

A new scratch-only Vitest probe returned HTTP 200 with an unexpected status and a one-element `initial_preview.aggregate_q`. The rendered app displayed `UNEXPECTED_LIVE_STATUS` in success styling, displayed `0%` for the absent centre, and emitted no alert. Final probe result: **1 passed**, confirming the defective behavior. An initial probe harness attempt used a singular query for two matching status nodes; changing only that scratch query to `findAllByText` corrected the harness and preserved the behavioral result.

**Smallest corrective action:** add bounded runtime parsers for demo, forecast, calibration, and error responses before state assignment. Validate exact bin/status/source/execution/discriminator fields, five decimal strings, and WAD sums; reject malformed 2xx responses into a visible error state. Remove zero defaults for absent server values and add malformed-2xx public UI tests.

### K03 — IMPORTANT — Generated JavaScript shadows TypeScript and the canonical frontend test gate is red

**Locations:** `frontend/tsconfig.json:2-17`; `frontend/package.json:6-10`; `frontend/vite.config.ts:10-15`; extensionless imports at `frontend/src/main.tsx:3`, `frontend/src/App.tsx:2-7`, and `frontend/src/test/App.test.tsx:3-4`; generated duplicates including `frontend/src/App.js:1-9`, `frontend/src/components/ExecutionPanel.js:1-5`, and `frontend/src/test/App.test.js:1-16`.

The TypeScript build emits `.js` beside `.ts/.tsx` because no `noEmit`/separate emit policy exists. Vite/Vitest extensionless resolution selects those JavaScript files ahead of TypeScript. Both `App.test.js` and `App.test.tsx` are collected, and both import the generated `App.js`, not independent JS and TS implementations.

Evidence:

- Canonical test command on an exact scratch copy: **2 files failed; 24 tests collected; 8 failed, 16 passed**.
- A controlled scratch-only TS-only probe (generated JS removed only from the disposable copy): **1 file; 12 tests collected; 4 failed, 8 passed**.
- Comparing the baseline JS with JS regenerated by `tsc -b` in the build copy: 11 of 14 JS files were byte-identical after compilation; `ExecutionPanel.js`, `ForecastEditor.js`, and `App.test.js` differed. This classifies them as generated/stale artifacts, not independent first-party source.

The eight current failures comprise four scenarios duplicated across JS/TS:

1. `App.test.tsx:22-31` queries the loaded heading before awaiting demo completion; both test variants also expect `0.500000000000000000 · exact` where `vectorSumLabel()` correctly displays a vector total of `1.000000000000000000 · exact` (`App.test.js:21-29`, `App.test.tsx:29`, `App.test.tsx:106`).
2. Invalid-input focus fails in the actual component (K04).
3. The execution test is masked by generated JS in the normal run and exposes K05 in the TS-only run; it also contains the incorrect vector-total expectation.
4. `App.test.tsx:135-145` uses a singular text query even though the component renders three matching weight-error nodes, so the test times out before its focus assertion.

**Smallest corrective action:** make typechecking non-emitting, establish one authoritative TS/TSX module graph, and configure Vitest to collect only the intended TSX tests. After coordinator confirmation of the generated classification, remove/exclude in-source JS/d.ts/tsbuildinfo duplicates rather than editing them as independent source. Correct the async, expected-sum, and ambiguous-query test defects, then rerun the complete gate.

### K04 — IMPORTANT — Invalid-input focus management is broken

**Locations:** `frontend/src/components/ForecastEditor.tsx:74-75`, `frontend/src/components/ForecastEditor.tsx:89-105`; generated equivalent at `frontend/src/components/ForecastEditor.js:74-107`.

The conditional ref `ref={error && !firstError.current ? firstError : undefined}` depends on the ref's previous committed value. After editing an invalid value and submitting, the ref can be detached before the effect runs, leaving focus on the document body rather than the first invalid input.

This was reproduced in both the normal suite and TS-only suite: the Alice far-below input had `aria-invalid="true"` and the correct error description, but `toHaveFocus()` failed with focus on `<body>`. This violates the U2 requirement to focus the first invalid field.

**Smallest corrective action:** derive the first error path deterministically and attach a stable ref independent of prior ref contents; focus that node after validation. Retain public tests for bin and roster-weight errors.

### K05 — IMPORTANT — TypeScript execution panel omits the actual-position empty state

**Location:** `frontend/src/components/ExecutionPanel.tsx:15-16`.

Both paragraphs say “No actual liquidity records were supplied.” There is no actual-position message. The generated `ExecutionPanel.js` currently contains a corrected position/liquidity pair, which masks this TS defect in the normal test run. The TS-only probe failed at `App.test.tsx:104` because no position text existed. A fresh `tsc -b` regenerates the JS from the defective TS, so the passing production build does not eliminate the problem.

**Smallest corrective action:** change the first TS paragraph to the actual-position empty reason and regenerate/remove generated artifacts under the corrected module policy. Keep the public assertion for both position and liquidity absence.

### K06 — IMPORTANT — Documentation traversal follows file symlinks outside the workspace

**Locations:** `tools/audit_docs.py:24-34`, `tools/audit_docs.py:62-74`, `tools/audit_docs.py:136-143`, `tools/audit_docs.py:205-208`, `tools/audit_docs.py:511-520`.

`os.walk(..., followlinks=False)` prevents directory descent but `path.is_file()` follows file symlinks. `workspace_documents()` therefore admits an outside-root Markdown symlink. With no origin metadata, `audit_links()` reads it and returns no containment finding. With a valid empty `artifact-origins.json`, `artifact_origin()` resolves the outside target and raises an uncaught `ValueError` at `path.relative_to(root)` instead of returning structured audit JSON.

A benign ordinary-document control returned no issues. The synthetic outside-root symlink was included in `workspace_documents()` in both probe variants; the metadata variant reproduced `ValueError: ... outside.md is not in the subpath of .../root`.

**Smallest corrective action:** reject or explicitly classify file symlinks before `is_file()`/reads, resolve and contain every document before auditing, and emit a structured finding for outside-root targets. Add direct and CLI negative controls with and without origin metadata, plus a benign in-root control.

### K07 — IMPORTANT — Fixture regeneration depends on ambient Decimal precision

**Locations:** `tools/math_fixture.py:16-25`, `tools/math_fixture.py:43-105`, `tools/math_fixture.py:134-160`; test setup at `tools/tests/test_math_fixture.py:14-16`.

The fixture builder and serializer never establish a local Decimal context. Repeated calls at one precision are byte-stable, but the emitted fixture changes with caller/global precision:

- Default precision 28 exactly matched canonical bytes and hash.
- Precision 50 changed `scores_relative_nats` and `losses`.
- Precision 6 changed scores, losses, and `weights_after_round` to `["0.506809", "0.493191"]`.

The test suite forces precision 50 but never compares emitted bytes with the canonical fixture, so it does not detect this regeneration mismatch. Low precision also weakens the intended WAD rounding semantics even when the final `sum(result) == 1` assertion passes under that same context.

**Smallest corrective action:** run fixture construction/serialization in an explicit fixed `localcontext` (precision 28 if preserving current canonical bytes), and add byte-for-byte regeneration tests under several ambient precisions.

### K08 — IMPORTANT — Phone CSS does not implement the required stacked inputs

**Locations:** `frontend/src/styles/app.css:49`, `frontend/src/styles/app.css:134-164`; requirement at `UI-UX.md:150-157`.

`.bin-fields` is always `repeat(5, minmax(0, 1fr))`. The phone media query changes only gap/input sizing and never changes that five-column template, despite the explicit requirement that phone inputs stack and that vector fields not be clipped. At the 320px minimum body width, five inputs remain compressed into one narrow row.

**Smallest corrective action:** switch bin fields to a single column at the phone breakpoint (or another explicitly approved readable stacking rule) and verify 320px/640px computed layout and keyboard reachability in a real browser.

### K09 — MINOR — `.demo.json` is an unreferenced, invalid stale demo artifact

**Location:** `frontend/.demo.json:1`.

Both preview objects contain `aggregate_q_wad = ["1", "1", "1", "1", "1"]`, whose sum is **5**, not `10^18`. Both use the placeholder digest consisting only of `a` characters, and the fixture is only a subset of the canonical fixture. A scoped content search found no source import/reference; the only reference is the baseline manifest. It is not evidence of a working fallback and is not currently consumed by the reviewed app.

**Smallest corrective action:** keep it out of runtime/delivery and confirm whether any external consumer exists. If retained as a fixture, regenerate it from the real local endpoint, label its test provenance, and validate WAD/digest invariants; otherwise remove it through the coordinator's fix assignment.

### K10 — MINOR — Full first-party Ruff scope has one unused import

**Location:** `tools/tests/test_audit_docs.py:11`.

`ruff check --no-cache backend/ensemblelp backend/tests tools` exited 1 with F401 for `from tools import audit_docs`. Backend-only Ruff passed.

**Smallest corrective action:** remove the unused import and rerun both backend and tools lint scopes.

### K11 — MINOR — Frontend and backend accept different decimal grammars

**Locations:** `backend/ensemblelp/domain.py:12`, `backend/ensemblelp/domain.py:65-77`; `frontend/src/components/ForecastEditor.tsx:23-33`.

The backend regex accepts exponent notation, while the frontend accepts only non-exponent plain decimals. For example, backend exponent syntax is deliberately exercised by extreme-value tests, but the editor rejects `1e0` before HTTP. This can be an intentional UI restriction, but neither the API contract nor UI copy states that the UI accepts a narrower subset.

**Smallest corrective action:** either document the intentional canonical-plain-decimal editor restriction or align the two grammars without weakening the 18-fractional-digit check.

### K12 — MINOR — Roster-weight mismatch is redundantly attached to every weight

**Locations:** `frontend/src/components/ForecastEditor.tsx:76-88`, `frontend/src/components/ForecastEditor.tsx:132-133`.

When only Bob's weight makes the total wrong, `weightMismatch` causes both Alice and Bob inputs to display the same aggregate error, and a third `role="alert"` paragraph repeats it. The public test reproduced three matching nodes. This obscures the responsible field and contributes to the focus/test failure.

**Smallest corrective action:** render one associated aggregate error at the intended field/group and avoid repeating it on unaffected curator inputs; assert the accessible association and focus explicitly.

## Questions requiring coordinator/specification disposition

1. `MATH.md:70-75` defines a uniform reference, while `POST /api/v1/calibration/preview` accepts any positive five-bin reference. Is nonuniform reference support intentional for the local API? If not, enforce uniformity; if yes, state the generalized contract explicitly.
2. Does any external/static consumer rely on `frontend/.demo.json`? No in-repository consumer was found, so its removal/regeneration should follow that answer rather than an assumption.
3. Should K01's donor repair become the canonical policy, or should the existing reference helper's fail-closed behavior govern? This must be resolved before changing tests to merely ratify current backend behavior.

## Executed checks and actual results

All commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a disposable scratch root is shown. No packages were installed or updated.

| Command / probe | Exit | Actual result |
|---|---:|---|
| `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider` | 0 | **64 passed** in 0.22s; nonzero collection confirmed |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` | 0 | **55 passed** in 0.641s; 40 audit + 15 math tests |
| `ruff check --no-cache backend/ensemblelp backend/tests` | 0 | All backend checks passed |
| `ruff check --no-cache backend/ensemblelp backend/tests tools` | 1 | One F401 at `tools/tests/test_audit_docs.py:11` |
| `backend/.venv/bin/python -m compileall -q <scratch>/backend <scratch>/tools` after copying the exact files | 0 | All backend/tools Python compiled; project tree not emitted into |
| `npm --prefix frontend run test -- --run` in an exact scratch frontend copy | 1 | **2 files failed; 8 failed / 16 passed of 24** |
| Same test command in scratch TS-only control | 1 | **1 file failed; 4 failed / 8 passed of 12** |
| `npm --prefix frontend run typecheck` in an exact scratch copy (`tsc -b --pretty false`) | 0 | Typecheck passed; this does not clear runtime/module-graph defects |
| `npm --prefix frontend run build` in an exact scratch copy (`tsc -b && vite build`) | 0 | Vite 8.4.0, 24 modules; build passed |
| Focused malformed-2xx Vitest probe in scratch | 0 | **1 passed**, confirming unexpected success status and zero-filled missing centre; initial ambiguous-query harness attempt was corrected as described in K02 |
| `python3 tools/audit_docs.py --workspace` | 0 | **183 documents scanned; 0 fixture problems; 0 document problems** for the current non-symlink workspace |
| `backend/.venv/bin/python -m pip check` | 0 | No broken requirements |
| Importlib metadata comparison against all `backend/requirements.lock.txt` pins | 0 | **24 locked distributions checked; 0 mismatches** |
| `pip-audit -r backend/requirements.lock.txt` | 0 | No known vulnerabilities reported at review time |
| `npm --prefix frontend ls --depth=0` | 0 | All 13 direct pins matched manifest, lock, and installed top-level versions |
| Programmatic full lock inspection | 0 | 145 package entries; 144 versioned entries; all 13 direct pins matched; 0 entries missing integrity |
| `npm --prefix frontend audit --omit=dev --json` | 0 | 0 vulnerabilities; metadata: 4 prod / 144 total dependencies |
| `npm --prefix frontend audit --json` | 0 | 0 vulnerabilities across the reported full dependency scope |
| `gitleaks detect --no-git --source <immutable-57-file-baseline> --redact=100 --report-path <scratch> --report-format json` | 0 | **0 candidates** in the 57-file review scope; no candidate values printed or inspected |
| Initial and pre-report manifest verification script | 0 | 57 entries; 114 live/copy checks; 0 hash/byte changes |

Runtime versions observed: backend Python 3.12.6; FastAPI 0.133.1, Pydantic 2.14.1, HTTPX 0.28.1, pytest 9.0.3; Node 26.7.0 and npm 11.19.0 for the primary checks. The scratch probe's Node syntax checker reported Node 26.12.1; no version-dependent product claim is based on that auxiliary check.

## New bounded backend public-API probes

The probes used `fastapi.testclient.TestClient` against `backend.ensemblelp.api:app`, with no socket or external effect.

| Case | Result |
|---|---|
| Benign canonical changed forecast control | HTTP 200; aggregate `['0.1', '0.125', '0.35', '0.2', '0.225']`; no error |
| Overprecision exponent weight `1e-19` | HTTP 400; `INVALID_WEIGHT`; field `forecasts.0.weight` |
| New eight-member roster, seven minimum positive priors, extreme finite eta, `tau=0` | HTTP 200; WAD sum exactly `1000000000000000000`; every entry positive |
| New two-member sub-WAD rounding case | Backend HTTP 200/donor repair versus reference-helper failure; see K01 |

These are additional probes, not a replacement for the 64 backend tests.

## Verified strengths and non-findings

- Backend forecast aggregation uses exact `Fraction`/`Decimal` arithmetic and deterministic largest-remainder WAD apportionment; the canonical initial/changed targets and digest behavior passed.
- Calibration's comparison-based loss-cap clamp, extreme finite eta handling, Unicode/ASCII-safe JSON, malformed JSON/UTF-8 envelopes, strict schemas, duplicate IDs, and exact WAD conservation passed existing tests and new bounded probes.
- The demo loader reads the canonical fixture afresh without mutating it; documentation audit recomputation found no fixture inconsistency.
- No frontend fallback is used on initial network failure in the existing public test; last good results remain visible on server/network preview errors, and stale labeling is present.
- No wallet, transaction, deployment, APY, TVL, profit, external provider, or chain execution path was found in the reviewed implementation. React text rendering is used; no `dangerouslySetInnerHTML` was found.
- Dependency locks were internally consistent with installed packages, and the scoped advisory/secret checks reported no findings.

## Non-blocking residual limits and incomplete units

- U2 is **partial and not accepted**: the real load/edit/submit path exists, but the red suite and K02–K05/K08 prevent continuation. U3 diagnostic views and U4 loop tooling have not started; their absence is expected, not a new defect.
- Tests used FastAPI TestClient and jsdom. No real Uvicorn socket smoke, browser-visual layout, screen-reader, contrast, or physical responsive-device verification was performed. Build success is not visual or accessibility acceptance.
- The documentation audit's zero finding result applies to the current tree's ordinary files; K06 proves that a symlinked document can escape that scope.
- Advisory and secret scans are bounded point-in-time checks, not proof of production security. Historical broader research-scan candidates were not reproduced or treated as in-scope product secrets.
- No real protocol, wallet, transaction, deployment, economic, APY/TVL, or production readiness claim is made or authorized.
