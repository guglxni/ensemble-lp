# Kimi frontend repair receipt

## Result and scope

Repaired the assigned frontend findings K02, K03, K04, K05, K08, K09, K11, and K12 in `frontend/**`. No backend, tools, mathematics, API documentation, credential, wallet, chain, deployment, publication, Git, package-install, or package-upgrade action was performed. No dev server was started.

This receipt records local synthetic implementation evidence only. It is **not approval** for production, protocol behavior, economics, security, deployment, wallet use, transactions, public networks, visual accessibility, or real-browser responsive behavior. Fresh independent Kimi review is still required.

## Root causes and repairs

- **K02:** `request<T>` cast unknown success JSON directly, while the UI/chart substituted zero for absent or invalid values. Added bounded parsers for forecast, demo, calibration, and error payloads. They validate ordered bins, exact decimal arithmetic (including bounded backend-compatible exponents), roster/vector cardinality, exact decimal and WAD conservation, decimal/WAD agreement, status/schema/discriminators, execution invariants, evidence, required demo fields, and bounded error envelopes. Malformed 2xx responses become bounded `ApiError(code=INVALID_RESPONSE)` notices before state assignment. Exact valid strings are preserved. Removed zero fallbacks and added exact exponent-aware percent/bar formatting.
- **K03:** in-source generated JS shadowed TS and was collected as duplicate tests. Typechecking is now explicitly non-emitting, includes `vite.config.ts`, and has no project-reference emit path. Vite resolves only `.ts`, `.tsx`, and `.json` for extensionless imports; Vitest includes only TS/TSX tests and excludes JS/JSX tests. Corrected the legacy async heading/sum assertions, exact `1.000000000000000000 · exact` vector assertions, accessible heading matcher, and roster-error query without removing any of the 12 original scenarios.
- **K04/K12:** the input ref depended on its previous committed contents, and roster mismatch was copied to both weights plus a global alert. The first error path is now derived deterministically in roster/bin order, with a stable ref focused after validation. Only the responsible weight renders one associated `role=alert` error; `aria-invalid`/`aria-describedby` and no-preview-call assertions remain.
- **K05:** restored distinct actual-position and actual-liquidity empty reasons in the authoritative TS panel.
- **K08:** at `max-width: 640px`, `.bin-fields` is now `grid-template-columns: 1fr`; inputs retain 44px heights and existing width/min-width rules. A source-contract test and README note were added.
- **K09:** `.demo.json` was not edited or referenced. README explicitly classifies it as stale, invalid, non-evidence, and forbidden as fallback. Its SHA-256 remains `5d49e87b7acd54642801d635363d8c9c73e9fafd29b1324dbee3402cb37f1454`; scoped source/build searches found no reference, and dist contains no `.demo.json` reference.
- **K11:** editor help and README now explicitly document canonical plain decimals only, no exponent notation, and at most 18 fractional digits. Client editor validation was not widened; response parsers retain the bounded backend-compatible grammar.

Generated `.js`, `.d.ts`, and `.tsbuildinfo` artifacts were retained, not deleted or treated as source. README classifies them as non-authoritative runtime/test/build/delivery inputs; destructive cleanup remains a coordinator decision.

## RED evidence before the relevant fixes

| Probe | Actual unfixed result |
|---|---|
| `npm --prefix frontend run test -- --run` | Exit 1: 2 files (TS + generated JS), 24 tests, **8 failed / 16 passed**. |
| TS-only `src/test/App.test.tsx` after module-policy correction and before UI repairs | Exit 1: **4 failed / 8 passed**; async test defects, focus, actual-position copy, and duplicate roster errors. |
| Malformed-2xx UI probes: unexpected status, missing bin, wrong WAD, wrong source, wrong execution | Each focused test failed because no alert was produced and the malformed success rendered. |
| Parser probes for forecast roster, calibration fields, complete demo envelope, and error envelope | Failed because validation was absent (`toThrow` received no error; error parser was missing). |
| Module-policy tests | **2 failed**: emitting `tsc -b` scripts and no TS-first/test-collection policy. |
| Valid exponent rendering control | Failed with `SyntaxError: Cannot convert 3e-1 to a BigInt` in the chart. |
| Bin/roster focus and single associated roster alert | Focus remained on `<body>`; roster query found 3 matching errors. After the focus/ref repair, the 3 focused bin/roster tests passed. |
| Phone CSS contract | Failed: phone `.bin-fields` contained only `gap: 7px`, no single-column template. |
| Editor decimal-restriction help | Failed: explicit narrower-grammar help was absent. |

## GREEN and final gates

| Command/check | Exit and actual result |
|---|---|
| `npm --prefix frontend run test -- --run` | **0 — 5 test files passed; 25 tests passed; 0 failed/skipped.** Only TS/TSX tests collected; no generated JS test duplicates. |
| `npm --prefix frontend run typecheck` | **0** — `tsc --noEmit --pretty false`. |
| `npm --prefix frontend run build` | **0** — Vite 8.4.0, 24 modules; built in 353ms. |
| Repeated non-emitting typecheck with before/after SHA-256 manifests | **0** — `diff -u` produced no differences across 17 retained generated JS/config/build-info files. |
| `npm ls --depth=0` in `frontend` | **0** — all 13 direct pins present at manifest versions; no installs/upgrades. |
| Focused response/parser suite | **10/10 passed** before the final full run. |
| Legacy `src/test/App.test.tsx` | **12/12 passed** before the final full run. |
| Phone CSS contract | **1/1 passed**. |

Build outputs were `dist/index.html`, `dist/assets/index-B49tq4XS.css`, and `dist/assets/index-Cxp0Z1ba.js`. Build success is not visual or accessibility acceptance.

## Changed source/test files and SHA-256

| File | SHA-256 |
|---|---|
| `frontend/package.json` | `7c0d55260f5fe83ad7d4f7fe6ee4c30693d56a9141b8c00d7eb518912346b02b` |
| `frontend/tsconfig.json` | `0ca881b10281b96efa1ca9f692e2ac7595d343100f0e9db36de8dc92b60ab329` |
| `frontend/vite.config.ts` | `78cdb61a83bab35eb6d72dbb65e56027827ab0c06d3beb4b1de2ceac0e38cd25` |
| `frontend/README.md` | `585761420706183a1b7383cceb35e6e6b638004b4d2364c251ce5c3a7baaf52d` |
| `frontend/src/App.tsx` | `dd42ca01a83751e8b9d3241d397d65804ac516f3a5c595810edae5c05abd769f` |
| `frontend/src/api/client.ts` | `e010a2123b1b143635b9a88b05cfbc6ce09f9c05a22b3d33b63a6ddde704a9f8` |
| `frontend/src/api/parsers.ts` | `81722b410bc38713f038d9d920f82a4451e4a46013008eade7654b458b2c24a2` |
| `frontend/src/lib/decimal.ts` | `a551ab87a6e95fc6f0519649be26bc5859d1d1b12795f4bf4d1f74dd3e16593f` |
| `frontend/src/types/api.ts` | `c99a5138bca0983509b4018f6fb6ac7859cbc4df0c19d59a2868bce771586533` |
| `frontend/src/components/DistributionChart.tsx` | `90d24f6c646bba890989421a5dc2c1c6113512a22c0223dcfbf09f028b350036` |
| `frontend/src/components/ExecutionPanel.tsx` | `40923692cbd70b276eef6676a8fc98773c6841f83bb75ae89b6039b22cbd079f` |
| `frontend/src/components/ForecastEditor.tsx` | `73bc4216641273842b5aed947d5d23a3581c8b9cf9c4eac113d14216d01ec96e` |
| `frontend/src/styles/app.css` | `612a3ced578b30267cfaa3a7641592bad71db1804e82c17bb4a36f24f13b8c34` |
| `frontend/src/test/App.test.tsx` | `e26a412f4a067494f4077dfd73f00c0b28fa300740bff0bb653b656c2183b9f4` |
| `frontend/src/test/ApiValidation.test.tsx` | `490b3e1f9568ed4d0cafd52feda94594f315d02bddd481d49025a6d2fd813267` |
| `frontend/src/test/fixtures.ts` | `a9e824a913db77a8d1fe5093b9229be2887fca22745b34e7a887357d9010f120` |
| `frontend/src/test/modulePolicy.test.ts` | `d0b5c5ecde6a96bdc3c8c3f3223696f2ca96388a3410aed9a1eb2c5075dcc40a` |
| `frontend/src/test/parsers.test.ts` | `541ce484d65ead6a890b9e0e9ca30ce01170e3db55019280eb45b09faa9f13b2` |
| `frontend/src/test/styles.test.ts` | `d3673f4aba1e15035f018e023f6cedb2fd03d1e9e623ae014b34880d9b6fb15d` |

## Remaining limits / coordinator actions

- No real-browser 320px/640px computed-geometry, clipping, keyboard-reachability, screen-reader, contrast, or physical-device check was performed. The coordinator must perform those checks against the CSS contract.
- Tests used Vitest/jsdom and synthetic valid/malformed responses; no live Uvicorn socket or external API was contacted.
- Retained generated artifacts and `.demo.json` still require a separate coordinator cleanup/disposition decision. They are excluded by policy rather than deleted.
- Backend/tools findings outside this assignment were not changed or retested.
