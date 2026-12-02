# U2 frontend functional design

## Objective

Build the accessible React/TypeScript shell and forecast studio against the reviewed U1 API. The first vertical UI path must load the demo, edit Alice, submit a real preview request and render the server-returned aggregate.

## Owned files

`frontend/package.json`, lockfile, Vite/TypeScript configuration, `index.html`, `src/main.tsx`, `src/App.tsx`, `src/types/api.ts`, `src/api/client.ts`, `src/components/{AppShell,StatusBadge,ForecastEditor,DistributionChart,ExecutionPanel,Notice}.tsx`, `src/styles/*`, and focused frontend tests/fixtures.

## Behavior contract

- Initial load calls `GET /api/v1/demo` with abort handling.
- Editor preserves exact strings and bin order; no silent normalization.
- Submit calls `POST /api/v1/forecast/preview`; the canonical edited response displays centre `35%`.
- Initial response displays centre `30%`; dirty edits mark the old response stale.
- Execution panel always renders the response's `NOT_ATTEMPTED`/`NOT_STARTED`/`UNAVAILABLE` values independently.
- Network/server errors are visible and do not fabricate fallback data.
- All controls have accessible names, visible focus and keyboard behavior.

## TDD sequence

1. Write a failing render/load test with a typed mock fetch; run red.
2. Implement the smallest shell/client path; run green.
3. Add edit/submit/35% behavior red-green.
4. Add invalid, stale and server/network error behavior red-green.
5. Run frontend tests, typecheck and build; coordinator then integrates U3.

## Non-goals

No wallet, chain transaction, live data fallback, fake APY, fake position, hidden fixture substitution or unreviewed API fields. U3 diagnostic views are added only after this shell path is verified.
