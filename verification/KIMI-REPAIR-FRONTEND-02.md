# Kimi frontend repair receipt 02

## Result and scope

Closed the real Vite config-shadowing path and the duplicate vector-error accessibility path in `frontend/**`. Added public regressions for script/config entrypoint selection, the Alice `0.41` vector-sum path, and malformed HTTP 200 preview JSON after a valid demo. Updated the frontend README with the real-runtime config policy.

Only `frontend/**` and this receipt were written. No Git, package install/upgrade, credential, external API, wallet, chain, deployment, publication, backend, or tools change was performed. No generated in-source artifact was edited or deleted. This is implementation evidence, not self-approval; fresh Kimi review remains required.

## Unmodified reproduction and RED evidence

### Real browser/config reproduction

Command:

```sh
npm --prefix frontend run dev -- --strictPort
```

Before the fix, the script expanded to `vite --host 127.0.0.1 --strictPort`; Vite 8.4.0 started on `127.0.0.1:5173`. A real browser loaded a valid synthetic demo through a local fetch stub, then received HTTP 200 `{"status":"UNEXPECTED_LIVE_STATUS"}` after the deliberate Alice edit/submit.

Actual results:

- Browser module resources included `/src/main.tsx`, **`/src/App.js`**, and **`/src/components/ForecastEditor.js`**.
- The transformed `/src/App.js` contained `const changedCenter = current.aggregate_q[2] ?? "0";` and imported `/src/api/client.js` plus generated component JS.
- After malformed preview JSON, the body was empty, `INVALID_RESPONSE` was absent, and the prior 30% target was no longer rendered.
- Captured browser exception: `TypeError: Cannot read properties of undefined (reading '2')` at transformed `src/App.js:130:43`.
- Vite mapped the same exception to generated **`src/App.js:108:46`**, at `current.aggregate_q[2] ?? '0'`.
- The server was stopped and `lsof -nP -iTCP:5173 -sTCP:LISTEN` returned no listener.

This is the historical real-runtime RED for the config fix. No production parser was weakened or broken to manufacture a unit failure.

### Focused test RED

| Focused command on unmodified production behavior | Actual result |
|---|---|
| `npm --prefix frontend run test -- --run src/test/modulePolicy.test.ts` | Exit 1: 1 failed / 1 passed. Expected `dev` to be `vite --config vite.config.ts --host 127.0.0.1`; received `vite --host 127.0.0.1`. |
| `npm --prefix frontend run test -- --run src/test/App.test.tsx -t "associates a vector-sum error only with the first Alice bin and focuses it"` | Exit 1: 1 failed / 12 skipped. Changing Alice center to `0.41` produced **5** identical vector-sum alerts; expected 1. |

### First-run-pass test strengthening

Command:

```sh
npm --prefix frontend run test -- --run src/test/ApiValidation.test.tsx -t "rejects a malformed preview after a valid demo without replacing the last valid target"
```

Actual result on the existing authoritative TS parser: exit 0, **1 passed / 6 skipped**. This is honestly classified as test-strengthening, not historical RED. The test loads valid DEMO, applies the deliberate Alice example, submits, receives HTTP 200 `{"status":"UNEXPECTED_LIVE_STATUS"}`, and asserts a bounded `INVALID_RESPONSE` notice, retained 30% target, no unexpected status or exact `0%` fallback, one preview call, and normal test completion without an uncaught render exception.

## Minimal repairs

- `frontend/package.json`: pinned `dev`, `build`, and `test` explicitly to `vite.config.ts`:
  - `vite --config vite.config.ts --host 127.0.0.1`
  - `tsc --noEmit --pretty false && vite build --config vite.config.ts`
  - `vitest --config vite.config.ts`
  - `typecheck` remains non-emitting: `tsc --noEmit --pretty false`.
- `frontend/src/components/ForecastEditor.tsx`: the aggregate `forecasts.i.q` error fallback is now rendered only for bin index 0. Bin-specific errors still take precedence, and roster-weight handling was not changed.
- `frontend/src/test/modulePolicy.test.ts`: asserts the actual `dev`/`build`/`test` script entrypoints and retained non-emitting typecheck policy.
- `frontend/src/test/App.test.tsx`: adds the exact Alice-center `0.41` regression: one associated vector alert, deterministic `q-alice-far-below` focus, correct `aria-invalid`/`aria-describedby`, no association on the other four bins, and zero preview calls.
- `frontend/src/test/ApiValidation.test.tsx`: adds the valid-demo-then-malformed-preview public regression.
- `frontend/README.md`: documents that explicit `--config vite.config.ts` flags make retained generated JS config irrelevant to dev, build, and test module selection.

## Focused GREEN and regression checks

| Command | Exit and actual result |
|---|---|
| `npm --prefix frontend run test -- --run src/test/modulePolicy.test.ts` | 0 — 1 file, **2/2 passed**. |
| `npm --prefix frontend run test -- --run src/test/App.test.tsx -t "associates a vector-sum error only with the first Alice bin and focuses it"` | 0 — **1 passed / 12 skipped**. |
| `npm --prefix frontend run test -- --run src/test/App.test.tsx` | 0 — **13/13 passed**, including existing bin-specific and roster-weight cases. |

## Final gates

| Command/check | Exit and actual result |
|---|---|
| `npm --prefix frontend run test -- --run` | **0 — 5 test files passed; 27 tests passed; 0 failed/skipped.** |
| `npm --prefix frontend run typecheck` | **0** — `tsc --noEmit --pretty false`. |
| `npm --prefix frontend run build` | **0** — Vite 8.4.0, 26 modules transformed, built in 75ms. |
| JSON collection audit | **0** — 5 files / 27 cases; all collected names end in `.test.ts` or `.test.tsx`; no JS/JSX test collected. |
| Generated-artifact before/after-typecheck `diff -u` | **0, no diff** across all 17 retained in-source JS/d.ts/tsbuildinfo files. A final post-build comparison also remained identical. |
| Server cleanup | `lsof -nP -iTCP:5173 -sTCP:LISTEN` returned no listener after each server was stopped. |

Test cases by collected file:

- `src/test/ApiValidation.test.tsx`: 7
- `src/test/App.test.tsx`: 13
- `src/test/modulePolicy.test.ts`: 2
- `src/test/parsers.test.ts`: 4
- `src/test/styles.test.ts`: 1

Build outputs: `dist/index.html`, `dist/assets/index-B49tq4XS.css`, and `dist/assets/index--PDnWmh7.js`.

## Real pinned Vite module graph and browser smoke

The final command was again:

```sh
npm --prefix frontend run dev -- --strictPort
```

It expanded to `vite --config vite.config.ts --host 127.0.0.1 --strictPort`. A loopback HTTP crawl began at the actual index entry `/src/main.tsx` and inspected 12 transformed first-party TS/TSX modules. Key edges were:

```text
/src/main.tsx -> /src/App.tsx
/src/App.tsx -> /src/api/client.ts, /src/components/ForecastEditor.tsx, other TSX/TS modules
/src/components/ForecastEditor.tsx -> /src/types/api.ts
```

The crawl found **0 generated JS/JSX module edges**. The real browser resource list likewise contained `/src/main.tsx`, `/src/App.tsx`, and `/src/components/ForecastEditor.tsx`, not their generated JS shadows.

Using synthetic loopback fetch responses in that real browser:

- Alice center `0.41` produced exactly one `The five values must sum exactly to 1.` alert.
- Focus was `q-alice-far-below`; it had `aria-invalid="true"` and `aria-describedby="q-alice-far-below-error"`.
- Alice below/center/above/far-above had neither `aria-invalid` nor `aria-describedby` for the aggregate error.
- Preview call count after invalid submit was 0.
- After the deliberate valid edit and malformed HTTP 200 preview, `INVALID_RESPONSE` and `Invalid server response` were visible, the last valid 30% target remained, the unexpected status was absent, standalone zero-percent fallback was absent, preview call count was 1, and captured window error/unhandled-rejection arrays were empty.

The Vite server was then killed and port 5173 was verified closed.

## Exact SHA-256 evidence

### Changed files

| File | SHA-256 |
|---|---|
| `frontend/package.json` | `f69638e1d801c3f1f171bc4723f36bd531cc4898155cc68ed57642d160fa28b0` |
| `frontend/README.md` | `70e0ba6eb73d102a2e55a242d576728f901acebe6270967d73df6ac99fa73e1c` |
| `frontend/src/components/ForecastEditor.tsx` | `833bf1b2bae1600282bf192dc0d7ad3f534692376d1ed52a5d015229110bd59a` |
| `frontend/src/test/App.test.tsx` | `5ee31b40f007b1e352d680140bb389e65c3e47b7369f43fa37f04a9ade5cdff3` |
| `frontend/src/test/ApiValidation.test.tsx` | `ab54305337999f891fd7225b271dc0da25e237e119906c710475c3ba30181d23` |
| `frontend/src/test/modulePolicy.test.ts` | `3d2a0ae57541da84ddd4def76582492766d1433a6c5fddf3eaaadff09c226794` |

### Retained generated artifacts

The before, after-typecheck, and after-final manifests are byte-identical. Each manifest has SHA-256 `0af74d872fdfe4cf96fe8592fb97b047722a48f1057b3c143137a70c9a985f0c` and contains these 17 entries:

| Generated file | SHA-256 before and after |
|---|---|
| `src/App.js` | `4a1d0021e40d6ece273100df25b4581e797b221ac0ec03b2d3e2f58eca276c46` |
| `src/api/client.js` | `c47e26b36c65ccd868d7e36e9e3eaf2bc2819f8004073e17087ec0fcd019a261` |
| `src/components/AppShell.js` | `21cf2904f759fc7ae2b023b11264c7a13e1e0d4a600d01e4db930733ae764530` |
| `src/components/DistributionChart.js` | `e46e7859475dc278bac5efec0f6e4fd1cf31cc5c0c6ca0f803d7e555f3d41418` |
| `src/components/ExecutionPanel.js` | `00856d095bab5f967840101f9cf249772af48bd8b3585eda74348d280f072818` |
| `src/components/ForecastEditor.js` | `3111a745629aba1faa433be3d1a842d3cfc975dd5e6e0dcc48febf094db72c16` |
| `src/components/Notice.js` | `ed550c80ff140f7a940070a86ffdcb6bc0c5154467d50c854d99fbc9953e6c52` |
| `src/components/StatusBadge.js` | `8e3f2544e48dc7762b4cdfc91bff659e774cc72dc9e9bd4e0d20eb396c01d56a` |
| `src/main.js` | `1c670f723eef524965713d19d404391a5e41a9b7ef0e3bfe0e8fc17acf6674f8` |
| `src/test/App.test.js` | `2d650e5205a18e042f9b8d9666264d4f39cd090dc22c9b6ecfbbf3f4c9595c41` |
| `src/test/fixtures.js` | `cb03022d7876ef0bec46b808b8e67bca3862e7d2a6a95586076a94f81b83190d` |
| `src/test/setup.js` | `91a3c8962a0edcb956206a501d943fe99e1c78c6d4d8b5c9a948a3362c75978c` |
| `src/types/api.js` | `35aad4a62a4a65c7171ff3e0839e191be9d925593aafe2cf8496659e285595bf` |
| `tsconfig.node.tsbuildinfo` | `4de7d0cbd98f0cbf6b872d42cdd96ef724e496e0fa4f1bc1e13c9f6f22172a21` |
| `tsconfig.tsbuildinfo` | `ee52863aac527099016b555536d22c598882265c15d33ab32a30dcb2ca621cda` |
| `vite.config.d.ts` | `4b96dd19fd2949d28ce80e913412b0026dc421e5bf6c31d87c7b5eb11b5753b4` |
| `vite.config.js` | `6ba10b06a972b3b3e1002ff88f734a88acad90236e55ca8e31281aec4cee080e` |

The Vitest JSON report SHA-256 is `a9fbe0802407b395ffdd61c327d63f27eaad52282234e94479475a2219161d9b`.

## Remaining coordinator checks and limits

- Fresh Kimi review and independent coordinator reproduction are still required; this receipt is not approval.
- Browser API responses were synthetic fetch stubs. No live backend, Uvicorn socket, external API, wallet, chain, deployment, or publication path was used.
- Real-browser 320px/640px computed geometry, clipping, full keyboard navigation, screen-reader output, contrast, and physical-device behavior remain separate coordinator acceptance checks.
- Retained generated artifacts remain disposition/cleanup decisions for the coordinator. They are now irrelevant to the pinned runtime/test/build graph rather than deleted.
