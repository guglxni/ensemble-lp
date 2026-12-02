# Kimi specification repair receipt 03

## Result and scope

Repaired the three findings in `verification/KIMI-SPEC-REVIEW-02.md`:

- S01: roster-sum errors now belong to the first weight dirty against the last successful `current.forecasts` roster, in deterministic roster order.
- S02: forecast and calibration response parsers accept nonempty curator IDs of any length while retaining case-sensitive identity, duplicate rejection, and bounded diagnostic/metadata fields.
- S03: MATH and the local API contract now explicitly permit a supplied nonuniform positive five-bin `q0`; a public backend regression checks its score and exact WAD conservation.

Direct edits were confined to the eight authorized source/test/documentation files and this receipt. The required build regenerated its normal `dist` outputs; no generated in-source artifact was edited. No Git, install/upgrade, credential, external API, wallet, chain, deployment, publication, production backend arithmetic, package, canonical fixture, AGENTS.md, or CLAUDE.md change was performed. This is implementation evidence, not self-approval; a fresh Kimi specification re-review is required.

## Unmodified-code RED evidence

### S01 — symmetric roster-weight ownership

The public Alice regression was added before either production frontend file was changed. It loads the valid demo, changes only Alice's weight from `0.50` to `0.49`, leaves Bob at `0.50`, and submits.

```sh
npm --prefix frontend run test -- --run src/test/App.test.tsx -t "assigns an Alice-caused roster-sum error to Alice and focuses her weight"
```

Actual unmodified-code result: exit 1, **1 failed / 13 skipped**. The one aggregate alert was associated with Bob: Bob's `aria-invalid="true"` was received where the test required no invalid marker. The preceding run also recorded Alice's missing `aria-invalid` (`null`). The final assertion order exposes the wrong-Bob result directly.

The expanded S01 suite was also run before production edits:

```sh
npm --prefix frontend run test -- --run src/test/App.test.tsx
```

Actual result: exit 1, **5 failed / 13 passed**. In addition to Alice and first-dirty-when-both failures, the direct no-baseline validator control expected `forecasts.0.weight` but received `forecasts.1.weight`; the successful-preview and server-error baseline controls also assigned the error to Bob instead of Alice.

### S02 — unrestricted curator IDs

```sh
npm --prefix frontend run test -- --run src/test/parsers.test.ts -t "accepts unrestricted"
```

Actual unmodified-parser result: exit 1, **2 failed / 5 skipped**. Both forecast and calibration controls threw:

```text
Invalid server response at response.forecasts.0.curator_id: expected a nonempty string of at most 128 characters.
```

The positive controls use IDs of 129 and 4,097 characters in each response family. The same tests retain empty-ID and exact-duplicate rejection.

### S03 — honest first-run classification

```sh
PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests/test_calibration.py::test_calibration_scores_against_supplied_nonuniform_reference_and_conserves_wad -q -p no:cacheprovider
```

Actual result: exit 0, **1 passed in 0.10s**. Existing production arithmetic already supported the contract, so this is test-strengthening, not manufactured RED.

## Minimal repairs

- `frontend/src/components/ForecastEditor.tsx`: `validateForecasts` accepts an optional baseline roster. For an individually valid but non-unit weight sum, it selects the first current-roster weight differing from the same-position baseline weight. With no baseline or no dirty row, the deterministic fallback is row zero; an empty roster emits no nonexistent field path.
- `frontend/src/App.tsx`: submit passes `current.forecasts` as that baseline and includes `current` in the callback dependencies. `current` changes only after a successful preview, so server errors retain the last successful baseline.
- `frontend/src/test/App.test.tsx`: adds public Alice-only, both-dirty, last-successful-after-success, and last-successful-after-server-error regressions, plus the direct deterministic fallback control. The existing Bob-only regression remains unchanged and passing. The UI controls assert one alert, exact `aria-invalid`/`aria-describedby` ownership, focus, and zero additional preview calls on local rejection.
- `frontend/src/api/parsers.ts`: adds a nonempty-string validator and uses it only at the two curator-ID roster sites. Existing `boundedString` limits remain on fixture IDs, notices, explanations, error fields, and other diagnostic/metadata fields.
- `frontend/src/test/parsers.test.ts`: adds forecast and calibration 129/4,097-character identity-preservation controls and empty/duplicate negative controls.
- `backend/tests/test_calibration.py`: posts reference `["0.1","0.2","0.3","0.2","0.2"]`, independently computes expected relative-log scores with the documented Decimal reference at precision 60, checks exact score equality and response reference preservation, confirms the scores differ from the uniform canonical values, and requires updated WAD sum exactly `10**18`.
- `MATH.md` and `docs/development/API-CONTRACT.md`: distinguish generalized supplied `q0` from the canonical/normative uniform `0.2` example and expressly disclaim market evidence.

## Actual backend-response to frontend-parser probe

An in-process FastAPI `TestClient` executed the real `POST /api/v1/forecast/preview` request with curator ID `"a" * 129`. Its exact response bytes were saved outside the repository and parsed through the real TypeScript `parseForecastPreviewResponse` using Vite SSR module loading.

- Backend: HTTP **200**, curator ID length **129**, identity preserved, centre **`0.35`**.
- Exact response: **1,101 bytes**, SHA-256 **`789303dcb1172ff32a11a1a9b8efaba9dde84f9de259c27a95e1eb332d4c8613`**.
- Frontend parser: accepted the exact parsed response, returned the identical object, preserved the 129-character ID, and exposed centre **`0.35`**.
- No network or socket server was started for this probe.

## Focused GREEN

| Command | Exit and actual result |
|---|---|
| Alice-only S01 regression | 0 — **1 passed / 17 skipped** |
| `npm --prefix frontend run test -- --run src/test/App.test.tsx` | 0 — **18/18 passed** |
| Long-ID parser regressions | 0 — **2 passed / 5 skipped** |
| `npm --prefix frontend run test -- --run src/test/parsers.test.ts` | 0 — **7/7 passed** |
| Nonuniform-reference backend regression | 0 — **1 passed** |

## Full final gates

| Command/check | Exit and actual result |
|---|---|
| `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider` | 0 — **67 passed** in 0.20s |
| `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tools/tests -v` | 0 — **59 passed**, 0 failed/skipped |
| `npm --prefix frontend run test -- --run` | 0 — **5 files, 35 passed**, 0 failed/skipped |
| `npm --prefix frontend run typecheck` | 0 — `tsc --noEmit --pretty false`, no diagnostics |
| `npm --prefix frontend run build` | 0 — Vite 8.4.0, **26 modules**, built successfully |
| `ruff check --no-cache backend/ensemblelp backend/tests tools` | 0 — all checks passed |
| `PYTHONDONTWRITEBYTECODE=1 python tools/audit_docs.py --workspace` | 0 — **195 documents** including this receipt; zero fixture/document findings |
| Rejected-manifest comparison | **79/79 entries** present and non-symlinked; exactly the 8 authorized existing files differ, with **0 unexpected changes** |
| Loopback listener check | TCP 5173 and 8000 both have **no listener** |

Build outputs: `dist/index.html`, `dist/assets/index-B49tq4XS.css`, and `dist/assets/index-DY_VxkP6.js`.

The Vitest JSON audit independently required all eight new/retained S01/S02 test identities and found 0 failed and 0 pending cases. Per-file counts:

- `src/test/ApiValidation.test.tsx`: 7
- `src/test/App.test.tsx`: 18
- `src/test/modulePolicy.test.ts`: 2
- `src/test/parsers.test.ts`: 7
- `src/test/styles.test.ts`: 1

Vitest JSON report SHA-256: **`6ab5567e2cc69c3a6e684abbc5a6f637c4387e8f5775d10d8502f0fc32e07dd0`**.

## Exact SHA-256 evidence

| File | SHA-256 |
|---|---|
| `frontend/src/components/ForecastEditor.tsx` | `7d86b05200223e17d5bfd3ab42688cbdc2ee10c7741e5a9acc398b93ef986a7a` |
| `frontend/src/App.tsx` | `5948fb74f754e847b6d40d35f673e1cf1a17c632380a17244faf6d8593c4097f` |
| `frontend/src/api/parsers.ts` | `1995ace3e2c2f19ed86de439b7b26ac29e34f57a6327ace8a147cad50b22f29c` |
| `frontend/src/test/App.test.tsx` | `88192c3752bb88312712d164af5ce86e265a1cd4258b56e73ae765e282fe3601` |
| `frontend/src/test/parsers.test.ts` | `aaf9ebbb34671cdee0402b19d9ed3a290349d05c070f2506c2129904fc6e8beb` |
| `backend/tests/test_calibration.py` | `0a6d60876101b5d69e5f04bf363c5ddc655174d43e386455ccad06dba915c8b7` |
| `MATH.md` | `ffae9af6e111847f5f3e0ed257260b55ff4bc340edeb27bac31540970666aa10` |
| `docs/development/API-CONTRACT.md` | `f9f931c2a5cd5089249575d976bf8727155d55b0db03b77e0c9183b9a980627c` |

Canonical `research/integrator/math-fixture.json` remains unchanged at SHA-256 **`3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`**, exactly matching the rejected snapshot's recorded fixture hash.

Runtime: backend Python 3.12.6 at `/Users/aaryanguglani/Projects/ensemble-lp/backend/.venv/bin/python`; tools Python 3.14.9; Node 26.7.0; npm 11.19.0; Ruff 0.15.0; Vitest 5.1.2; Vite 8.4.0.

## Remaining acceptance

A fresh Kimi specification re-review must independently accept the exact repaired snapshot. This receipt does not claim production, protocol, economic, security-certification, deployment, wallet, transaction, or public-network approval.
