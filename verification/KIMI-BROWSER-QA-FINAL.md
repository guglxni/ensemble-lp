# Final coordinator browser QA — Kimi repair cycle 2

## Lifecycle and scope

Real loopback Uvicorn `127.0.0.1:8000` and Vite `127.0.0.1:5173` were started with the pinned package scripts, exercised, and stopped. Final `lsof` checks found no listener on either port. Browser session `ensemblelp-kimi-qa-final` used only the local page and local API; no external network, wallet, chain, deployment or credential action occurred.

## Real TypeScript module graph

At 1440px the initial resource list contained `/src/main.tsx`, `/src/App.tsx`, `/src/api/client.ts`, `/src/api/parsers.ts`, `/src/lib/decimal.ts`, and TSX component/module paths. It contained no generated `/src/*.js` edges. Ordinary runtime error/unhandled-rejection capture was empty.

## Real API vertical path

- Initial demo rendered `centre 30%`.
- Deliberate Alice example plus `Compute synthetic target` rendered `centre 35%` and `Synthetic target updated`.
- Exact table row was `Center 0.3 0.35`; execution retained `NOT_ATTEMPTED` and `No transaction`.
- No runtime errors were captured.

## Validation and malformed-response probes

- Alice center `0.41` → one alert `The five values must sum exactly to 1.`, focus `q-alice-far-below`, `aria-invalid=true`, `aria-describedby=q-alice-far-below-error`; the other four Alice bins had no aggregate invalid association; preview call count was zero.
- After restoring initial values, a valid-demo-then-malformed HTTP 200 preview `{status:"UNEXPECTED_LIVE_STATUS"}` produced `INVALID_RESPONSE · Preview not updated` and `Invalid server response at response.schema_version: expected 1.` The result remained `COMPUTED_SYNTHETIC_TARGET`, summary remained `30%`, unexpected status was absent, and runtime error capture was empty. The SVG `0`/`100%` axis labels are not a missing-data fallback; the target summary was explicitly checked as `30%`.

## Responsive and visual checks

- 320px: `scrollWidth=320`, one `232px` bin-field column, all five inputs 232×44px.
- 640px: `scrollWidth=625` within a 640px viewport, one `537px` bin-field column.
- 1440px: two-column workspace, `scrollWidth=1425` within a 1440px viewport.
- Screenshot vision review found readable stacked layout, clear synthetic/local labeling, no visible clipping or misleading execution/economic success claim. This is local browser evidence, not screen-reader, contrast-certification, physical-device or production approval.

The earlier failed browser observations remain preserved in `KIMI-BROWSER-QA.md`; this final pass supersedes them only for the final repaired snapshot.
