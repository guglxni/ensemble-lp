# Coordinator browser QA — repaired frontend before cycle 2

## Scope and lifecycle

- Real loopback servers: Uvicorn `127.0.0.1:8000` and Vite `127.0.0.1:5173`; both were stopped after the probe. No external network, wallet, chain, deployment or credential action.
- Browser session: `ensemblelp-kimi-qa`; local page only. Screenshots were captured in the browser harness at `/Volumes/MacExt/Backups/dotfiles/config/browser-harness/tmp/shot.png` (the same path is overwritten per capture, so these are observations, not a durable screenshot set).

## Passing observations

- Real GET demo and deliberate Alice → POST forecast path rendered `centre 35%`, `Synthetic target updated`, exact current table row `Center 0.3 → 0.35`, and retained `NOT_ATTEMPTED`/`No transaction`.
- At 320px: `scrollWidth=320`, `.bin-fields` computed as one `232px` column, five inputs each 232×44px, editor buttons 260×48px. Invalid `1e0` focused `q-alice-far-below`, exposed its error, and made zero preview calls.
- At 640px: one-column bin fields; at 1440px: two-column workspace; no horizontal overflow. Runtime error capture was empty during ordinary initial renders.
- Screenshot review found readable synthetic/local labeling and no misleading execution/economic claim in the visible layout.

## New blockers reproduced

1. **Real module graph shadowing:** the Vite server loaded generated `vite.config.js` and browser resources `/src/App.js`, `/src/components/ForecastEditor.js`, etc., rather than the repaired TS graph. The package test command's TS-only result therefore did not cover the real dev graph.
2. **Malformed preview crash:** after a valid demo, an intercepted HTTP 200 `{status:"UNEXPECTED_LIVE_STATUS"}` preview caused `TypeError: Cannot read properties of undefined (reading '2')`; Vite pointed to generated `src/App.js:108`. `INVALID_RESPONSE` did not appear.
3. **Vector-level error duplication:** changing Alice center to `0.41` and submitting produced five identical vector-sum errors. This needs a single associated error and deterministic first-bin focus in the authoritative TS graph.

These findings invalidate the earlier repaired manifest for acceptance. A second Kimi-only frontend repair is assigned for explicit `--config vite.config.ts` entrypoints, malformed-preview coverage and vector-error association. No fresh acceptance review has been requested.
