VERDICT: REQUEST_CHANGES

# Kimi K3.1 Pro independent specification review 02

## Decision and scope

The repaired snapshot closes the named K01/K03/K05–K11 behavior and the original malformed-response, module-graph, vector-focus, and Bob-weight cases. It is not yet a complete U1/U2/helper specification acceptance: I reproduced **one IMPORTANT symmetric roster-validation defect** and **two MINOR contract/documentation gaps**.

No CRITICAL finding was found. The backend, helper, frontend, lint, typecheck, build, dependency, documentation, and real-loopback browser gates otherwise passed on the exact measured snapshot. U3/U4 absence is not treated as a defect. This is a local synthetic-only review, not production, protocol, economic, security-certification, deployment, wallet, transaction, or public-network approval.

Only this report was written in the project. Reviewer probes and build/test outputs were confined to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-spec-review-02-snapshot`; no source, test, documentation, configuration, manifest, lockfile, Git state, credential, wallet, chain, deployment, or publication action was changed. There is no Git repository.

## Remaining findings

### S01 — IMPORTANT — An Alice-caused roster-sum error is assigned to unchanged Bob

**Locations:** `frontend/src/components/ForecastEditor.tsx:58-60`, with focus selection at `frontend/src/components/ForecastEditor.tsx:69-77`; requirement `UI-UX.md:135-140`.

The aggregate-weight failure is always assigned to `forecasts.${values.length - 1}.weight`, regardless of which weight caused the mismatch. Consequently the deterministic focus logic focuses that last roster row rather than the responsible curator.

Independent public-UI reproduction:

1. Load the valid demo.
2. Change **Alice's** weight from `0.50` to `0.49`; leave Bob at `0.50`.
3. Submit `Compute synthetic target`.
4. Current result: one `Curator weights must sum exactly to 1.` alert is attached to **Bob**, Bob has `aria-invalid="true"`, and Bob receives focus. Alice has no invalid association. No preview request is made.

The final scratch probe asserting this current behavior passed. The existing Bob-only regression passes too, so it does not cover the symmetric case. This violates the requirement to identify the exact curator/weight and focus the first responsible field; it is not a request-integrity or false-success failure.

**Smallest fix:** when the weights are individually valid but their total differs, select the first weight dirty relative to the last successful `current.forecasts` roster, with a deterministic fallback when no prior roster exists. Keep one associated alert and zero preview calls, and add both Alice-caused and Bob-caused public regressions.

### S02 — MINOR — Runtime response validation rejects backend-valid curator IDs longer than 128 characters

**Locations:** `frontend/src/api/parsers.ts:133` and `frontend/src/api/parsers.ts:268`; contract `docs/development/API-CONTRACT.md:35`.

Both forecast and calibration roster parsers call `boundedString(..., 128)` for `curator_id`. The frozen backend contract requires a nonempty, case-sensitive unique string and declares no 128-character maximum. U1's accepted local-only boundary explicitly retained the lack of an application-level ID length cap.

Independent reproduction used an actual backend response, not a hand-built success fixture:

- `POST /api/v1/forecast/preview` with curator ID `'a' * 129` returned HTTP 200 and centre `0.35`.
- Passing that exact parsed response to `parseForecastPreviewResponse` threw `Invalid server response at forecasts.0.curator_id: expected a nonempty string of at most 128 characters.`

The scratch probe confirming this mismatch passed. Failure is closed and visible rather than a zero/success fallback, and the canonical Alice/Bob UI is unaffected, so this is MINOR; it is nevertheless an undocumented frontend narrowing of the valid U1 response domain.

**Smallest fix:** use a nonempty-string curator-ID validator without the 128-character ceiling at both roster sites, while retaining bounds on untrusted diagnostic/metadata fields. Add a parser test using an actual backend-valid 129-character ID and a longer control. Alternatively, a new ID cap would be a shared contract change requiring fresh U1 review, not a frontend-only documentation edit.

### S03 — MINOR — Nonuniform calibration-reference support remains undocumented as an intentional generalization

**Locations:** `MATH.md:70-75`, `docs/development/API-CONTRACT.md:151-171`, implementation `backend/ensemblelp/calibration.py:63-65`.

MATH defines `q0,k = 1/K` and describes a uniform reference. The local calibration request accepts a `reference` vector, and the implementation validates any positive five-bin probability vector, but neither contract explicitly resolves the earlier nonuniform-reference question.

Independent public probe with reference `["0.1", "0.2", "0.3", "0.2", "0.2"]` returned HTTP 200, preserved that reference in the response, and conserved exactly `1000000000000000000` updated WAD weight. Thus nonuniform support is real and intentional-looking, but not explicitly documented as required by this review checklist.

**Smallest fix:** state in MATH/API documentation that the local endpoint intentionally generalizes the score to the supplied positive five-bin `q0`, while the canonical fixture and its normative example remain uniform. Add a focused public nonuniform-score regression. Enforcing uniformity instead would be a larger contract change and is not required by this gate.

## K01–K12 disposition

| Finding | Disposition | Independent evidence on this snapshot |
|---|---|---|
| K01 | **PASS** | Exact payload returned HTTP 400 with `CALIBRATION_ROUNDING_FAILURE`, exact message, and `fields:["request"]`; reference raised the same message. Equal-score one-WAD control returned `["1","999999999999999999"]`; ordinary calibration conserved WAD. No donor repair remains at `calibration.py:127-144`. API docs and error-code allowlist agree. |
| K02 | **REQUEST_CHANGES (S02 only)** | Unknown/malformed 2xx is parsed before assignment and becomes visible `INVALID_RESPONSE`; bins, decimals, WAD, status, execution, evidence, demo, calibration, and error codes are checked. Valid-demo-then-malformed-preview retained 30%. Documented rounding error accepted; unknown code rejected. The remaining issue is the backend-valid long-ID rejection described above. |
| K03 | **PASS** | Actual scripts pin `vite.config.ts`; typecheck is non-emitting. Five intended TS/TSX files / 28 tests collected, no JS tests. Thirteen real Vite first-party modules had zero generated JS edges. All 18 retained generated artifacts were unchanged after typecheck/build. |
| K04 / K12 | **REQUEST_CHANGES (S01)** | Original bin-specific, Alice `0.41` vector, and Bob-weight cases pass: one alert, correct ARIA/focus, no preview request. The symmetric Alice-weight case still selects unchanged Bob. |
| K05 | **PASS** | `ExecutionPanel.tsx:15-16` has distinct actual-position and actual-liquidity empty reasons; allocation, transaction, observation, and economics remain truthful. |
| K06 | **PASS** | Outside-root Markdown symlinks with and without origin metadata produced structured `symlinked_document` findings, no traceback/read leakage, and ordinary-document auditing continued. Benign ordinary control exited 0. |
| K07 | **PASS** | Actual CLI at ambient Decimal precisions 6/28/50 emitted 1,347 canonical bytes each time, all with SHA-256 `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`. |
| K08 | **PASS** | Real browser: 320px had one 232px column and ten 232×44px bin inputs with `scrollWidth=320`; 640px had one 537px column and no page overflow. |
| K09 | **PASS** | `.demo.json` remains hash-identical, explicitly stale/non-evidence, unreferenced by application/tests/build, and absent from dist references. |
| K10 | **PASS** | Full `ruff check --no-cache backend/ensemblelp backend/tests tools` exited 0; no unused import. |
| K11 | **PASS** | Editor help and README explicitly document canonical plain decimals/no exponents; response parsers preserve valid exponent-form wire strings and render them correctly. |

S03 is the separate nonuniform-reference documentation disposition from the original review's open question; it does not change K01's verified fail-closed rounding result.

## Snapshot and integrity verification

Authoritative manifest: `verification/KIMI-REPAIRED-MANIFEST.json`.

- Independently measured manifest SHA-256: **`1f6ca16a300d1c3cefb18ae2d2639dad1257c892509b2897d5a785ef9cce2bc1`**.
- Initial and pre-report checks each measured **70 file entries + 9 evidence entries = 79/79**, totaling **599,937 bytes**, with **0 missing, symlink, byte-count, or hash mismatches**.
- Classification count matched: **52 first-party source/config + 18 generated/non-authoritative** files.
- A disposable copy of all 70 file entries also matched every declared byte count/hash before frontend execution.
- Canonical fixture SHA-256 remained **`3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`**.
- All 18 generated/non-authoritative artifacts still matched after scratch typecheck/build. Generated retention is acceptable here because runtime, build, test collection, and non-emission exclusion were exercised rather than inferred.
- No manifest entry changed during review.

## Executed gates and actual results

Commands ran from the project root except frontend commands, which ran against the hash-matched disposable snapshot. No packages were installed or updated.

| Command / check | Exit | Actual result |
|---|---:|---|
| `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider` | 0 | **66 passed** in 0.21s |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` | 0 | **59 passed**: 41 audit + 18 math |
| `npm --prefix frontend run test -- --run` | 0 | **5 files, 28 passed**, 0 failed/skipped |
| Vitest JSON collection audit | 0 | ApiValidation 7, App 13, modulePolicy 2, parsers 5, styles 1; **no non-TS/TSX test file** |
| `npm --prefix frontend run typecheck` | 0 | `tsc --noEmit --pretty false`; no diagnostics |
| `npm --prefix frontend run build` | 0 | Vite 8.4.0; **26 modules**; three dist outputs |
| `ruff check --no-cache backend/ensemblelp backend/tests tools` | 0 | All checks passed |
| `backend/.venv/bin/python -m pip check` | 0 | No broken requirements |
| `pip-audit -r backend/requirements.lock.txt` | 0 | No known vulnerabilities found |
| `python3 tools/audit_docs.py --workspace` | 0 | **193 declared and 193 enumerated**, zero fixture/document findings |
| Generated-artifact post-build comparison | 0 | **18/18 unchanged** |
| Final `lsof` checks for TCP 5173/8000 | 0 | No listeners; both reviewer servers stopped |

Runtime observed: Python 3.12.6, Node 26.7.0, npm 11.19.0, Ruff 0.15.0, Vitest 5.1.2, Vite 8.4.0.

## Independent focused probes

### Backend/reference and fixture

- **Exact K01:** backend HTTP 400/body exactly matched the documented envelope; reference `ValueError` had the exact same message.
- **One-WAD control:** HTTP 200, WAD `["1","999999999999999999"]`, sum exactly `10^18`.
- **Benign forecast:** HTTP 200, aggregate `["0.1","0.125","0.35","0.2","0.225"]`, WAD sum exactly `10^18`, `COMPUTED_SYNTHETIC_TARGET`, and unchanged unavailable execution state.
- **Ordinary calibration:** HTTP 200 with nonzero cumulative weights and exact WAD conservation.
- **Fixture CLI:** each of precisions 6, 28, and 50 exited 0 with empty stderr and byte-identical canonical output/hash.
- **Nonuniform reference:** HTTP 200 as detailed in S03.

### Documentation audit

Synthetic outside-root symlink probes were run both without origin metadata and with valid empty origin metadata. Each produced:

- direct and traversal `symlinked_document` findings;
- CLI exit 1, valid JSON, empty stderr, and no containment traceback;
- only the ordinary document admitted/scanned;
- ordinary missing-link auditing still active;
- outside sentinel and absolute outside path absent from output.

A benign ordinary-only CLI control exited 0 with one document and zero findings.

### Frontend focused tests and real loopback browser

- Malformed preview after valid demo: **1 passed / 6 skipped**.
- Rounding-error parser and unknown-code control: **1 passed / 4 skipped**.
- Original vector and Bob-weight focus controls: **2 passed / 11 skipped**.
- Reviewer-only S01/S02 confirmation probe: **2 passed**, confirming the two current mismatches described above.

Real Uvicorn/Vite loopback execution independently verified:

- Initial 30% became 35% through the real API; exact table row was `Center 0.3 0.35`, with `NOT_ATTEMPTED`, `No transaction`, `NOT_STARTED`, and `UNAVAILABLE` retained.
- Browser resources and a separate transformed-module crawl contained 13 first-party TS/TSX/CSS modules and **zero generated JS modules/edges**.
- Alice `0.41` produced exactly one vector alert, focused `q-alice-far-below`, correct ARIA, no aggregate association on the other four bins, and zero preview calls.
- Malformed HTTP 200 after a valid demo produced `INVALID_RESPONSE`, retained the 30% target, hid the unexpected status, made one preview call, and captured no runtime error/unhandled rejection.
- Geometry: 320px `scrollWidth=320`, one 232px column, 44px inputs; 640px `scrollWidth=625` within 640, one 537px column; 1440px two-column workspace with no page overflow.

## Scope and non-blocking limits

- Acceptance requested here covers only the documented U1/U2/helper local synthetic behavior. U3 diagnostic views and U4 loop tooling remain future units and are not defects at this gate.
- Browser checks used loopback Uvicorn/Vite and synthetic responses only. No real protocol, wallet, transaction, deployment, economic, APY/TVL, external-provider, or production behavior was exercised or approved.
- Real-browser geometry and interaction are not screen-reader, contrast-certification, or physical-device certification. Dependency/advisory results are point-in-time local evidence, not a production security review.
- A separate Kimi quality/security review should follow only after these specification gaps are repaired and the exact new snapshot passes fresh specification acceptance.
