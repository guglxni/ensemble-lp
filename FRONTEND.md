---
document: ensemble-lp-frontend-architecture
version: 1.0.0
state: implementation guidance for local synthetic console
---

# Frontend architecture — EnsembleLP evidence console

## 1. Frontend responsibility

The frontend is a **review and input surface**, not an oracle, signer, portfolio accountant or proof of execution. Its job is to make the causal sequence legible:

```text
curator input → server-validated aggregate → target visualization
             → explicit execution absence → observation/calibration evidence
             → separate economics availability → exportable local receipt
```

The browser never invents a missing value to keep a chart complete. A successful HTTP response means the local computation ran; it does not mean a pool changed.

## 2. Stack and rationale

- **React + TypeScript + Vite** for a small, inspectable client with a real production build.
- **Native semantic HTML and CSS tokens** for the first slice. No component framework is forced where a labelled native control is sufficient.
- **Vitest + Testing Library** for behavior tests at the public UI boundary.
- **SVG and HTML tables** for distributions: SVG gives a compact visual comparison; the table preserves exact values and provides an accessible alternative.
- **Fetch** through one typed API client. No global query cache is needed for two deterministic endpoints; server response and local edit state remain distinct.

Dependencies must be pinned in `frontend/package.json` and the lockfile. Do not add a wallet, chart, animation or state library without a demonstrated need.

## 3. Directory and ownership design

```text
frontend/
  index.html
  package.json
  tsconfig.json
  vite.config.ts
  src/
    main.tsx                 # bootstrap only
    App.tsx                  # shell, view selection, demo loading
    types/api.ts             # mirrors docs/development/API-CONTRACT.md
    api/client.ts            # fetch, abort, error envelope parsing
    components/
      AppShell.tsx           # navigation and synthetic/local banner
      StatusBadge.tsx        # text + icon + semantic variant
      ForecastEditor.tsx     # controlled curator/vector/weight inputs
      DistributionChart.tsx  # accessible SVG + exact table
      ExecutionPanel.tsx     # actual-vs-target boundary
      ObservationPanel.tsx   # synthetic example vs unavailable protocol receipt
      CalibrationPanel.tsx   # nats, reference and weight provenance
      EconomicsPanel.tsx     # unavailable fields and rho=0 policy
      EvidencePanel.tsx      # digest, copy, download, source metadata
      Notice.tsx             # inline and live-region messages
    styles/tokens.css        # primitive and semantic tokens
    styles/app.css           # layout, states, responsive rules
    test/fixtures.ts         # typed server responses, not production fallback data
    test/App.test.tsx        # user-visible behavior and error paths
```

A component receives typed data and callbacks; it does not fetch independently or reconstruct another component's server state. Keep the API contract in one type module and one client module.

## 4. State model

```ts
type LoadState =
  | { kind: "loading" }
  | { kind: "ready"; demo: DemoResponse }
  | { kind: "error"; message: string };

type PreviewState =
  | { kind: "idle" }
  | { kind: "submitting" }
  | { kind: "success"; response: ForecastPreviewResponse }
  | { kind: "error"; message: string; fields: string[] };
```

Local editor state is dirty whenever an input differs from the last submitted request. The last successful response may remain visible for comparison, but it must display **STALE — preview not rerun** until the new request succeeds. Do not use an effect to copy derived response values into duplicate local state.

Initial demo loading uses an `AbortController` and ignores late responses after unmount. Preview submission disables only the submit control, not the entire reading surface. Errors preserve the last good data and explain the failed action.

## 5. View composition

### Studio (default)

1. Header: product name, short mechanism statement, `SYNTHETIC / LOCAL ONLY` badge.
2. Step rail: `01 Forecast`, `02 Aggregate`, `03 Apply`, `04 Observe`, `05 Account`; steps 3–5 show their actual unavailable state rather than checkmarks.
3. Forecast editor: Alice/Bob cards, five labelled decimal fields each, weight fields, exact sum indicators, reset and deliberate-change actions.
4. Aggregate panel: current server response, centre delta, distribution chart and exact table.
5. Execution panel: target versus actual columns; actual position/transaction values are empty with reasons.
6. Evidence teaser: source, digest and link to the full evidence view.

### Observation

- Protocol observation card: `NOT_STARTED`, because no `ALLOCATION_APPLIED` exists.
- Synthetic math example: five outcome bars, total mass, source label and an explanation that this is not a tick-time receipt.
- Timeline placeholder with a real gap, not a fabricated continuous line.
- Link to the canonical timing specification.

### Calibration

- Relative log score chart/table in nats, with reference distribution and observed math-example outcome.
- Updated influence weights and the `eta`, `tau`, `loss_cap` parameters.
- Explicit copy: “Higher relative log score is not LP outperformance.”

### Economics

- Actual NAV/share, benchmark NAV/share, fees, gas, slippage and exit availability each have an unavailable/not-attempted row.
- `rho = 0` is a policy input, not a fee receipt.
- No combined “health,” “profit,” or “APY” gauge.

### Evidence

- Pretty-printed last response with digest and source metadata.
- Copy digest and download JSON actions using the actual response object.
- Capability list distinguishing local arithmetic from closed v4/oracle/Reactive gates.
- Link to the development plan and canonical specifications.

## 6. API client contract

`api/client.ts` exposes only typed functions:

```ts
getDemo(signal?: AbortSignal): Promise<DemoResponse>
previewForecast(input: ForecastPreviewRequest, signal?: AbortSignal): Promise<ForecastPreviewResponse>
previewCalibration(input: CalibrationPreviewRequest, signal?: AbortSignal): Promise<CalibrationPreviewResponse>
```

The client checks `response.ok`, parses the structured error envelope, and throws a bounded `ApiError` containing code/message/fields. It does not silently substitute fixture data on network failure. Vite proxies `/api` to `http://127.0.0.1:8000` in development; production deployment is out of scope.

## 7. Accessibility and responsive behavior

- Use `main`, `nav`, `section`, `header`, `form`, `fieldset`, `legend`, `label` and `button` semantically.
- Every numeric input has a visible label including bin name and curator; invalid fields use `aria-invalid` and an associated error description.
- Tabs/views use buttons with `aria-current` or a correctly implemented tab pattern; do not make a div clickable.
- Charts have a text summary and an exact table; color is never the only distinction between Alice, Bob, target and observed values.
- Focus rings remain visible. Live regions announce preview completion/errors without stealing focus.
- Desktop uses a two-column workspace; below `900px` it becomes one column; below `640px` navigation scrolls horizontally and tables become horizontally scrollable with a visible label.
- Respect `prefers-reduced-motion`; no essential information depends on animation.

## 8. Security and privacy

- Render all server/user strings as React text; no `dangerouslySetInnerHTML`.
- Do not put salts, private keys, API keys or wallet data in the client, URL, local storage or downloaded preview.
- Clipboard writes require a user action and report failure honestly.
- Downloaded JSON contains only the synthetic response and a visible `not_chain_commitment` marker.
- External links are limited to explicit documentation URLs and use safe `rel="noreferrer"` behavior where applicable.

## 9. Frontend verification

Tests must exercise the public UI, not only component snapshots:

1. Loading then ready renders the canonical initial centre target `30%` and synthetic badge.
2. Editing Alice and submitting sends the exact five-bin request and renders the server-returned `35%`.
3. A malformed local vector shows a field error and does not call the API.
4. A server validation error is visible and does not replace the last good aggregate.
5. Network failure shows a retry path and never a fabricated success.
6. Dirty edits mark the prior response stale.
7. Observation/economics panels show unavailable/not-attempted semantics and no APY/profit claim.
8. Copy/download actions use the last response and handle clipboard failure.
9. Keyboard focus and accessible names exist for all controls.

Run `npm --prefix frontend run test -- --run`, `typecheck` and `build` after the final edit. Compilation alone is not evidence of a usable screen; any unavailable browser-visual check must be named in the handoff rather than implied.
