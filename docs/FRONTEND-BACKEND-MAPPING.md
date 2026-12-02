---
document: ensemble-lp-frontend-backend-mapping
version: 1.0.0
state: curated producer/consumer mapping for the local walking skeleton
---

# Backend ↔ frontend ↔ UI/UX mapping

This is the integration ledger for the local slice. It prevents a visually convenient field from acquiring a meaning the backend never supplied. The canonical wire details are in [development/API-CONTRACT.md](development/API-CONTRACT.md); the product semantics remain in [../PRD.md](../PRD.md), [../ARCHITECTURE.md](../ARCHITECTURE.md) and [../DESIGN.md](../DESIGN.md).

## 1. End-to-end request sequence

```text
ForecastEditor controlled values
  → client-side shape/sum check (convenience only)
  → POST /api/v1/forecast/preview
  → backend Decimal/Fraction validation and aggregation
  → ForecastPreviewResponse
  → typed client parse
  → aggregate chart + exact table + execution boundary + evidence digest
```

The server is authoritative for arithmetic. The browser is authoritative only for local edit/dirty state and presentation. A chart is never an input to the backend.

## 2. Field-level mapping

| Backend producer | Frontend consumer | UI/UX meaning | Missing/error behavior |
|---|---|---|---|
| `fixture.bins` | `ForecastEditor`, `DistributionChart` | Ordered bin labels | Reject an unexpected length; never silently reorder |
| `fixture.q_A_initial` | Initial editor values | Alice's starting forecast | Show load error; no invented defaults presented as server data |
| `fixture.q_A_deliberate_change` | Deliberate-change action | Reproducible user-visible example | Action unavailable until fixture loads |
| `fixture.q_B` | Bob editor values | Unchanged comparison forecast | Keep visible beside Alice |
| `fixture.prior_weights` | Weight fields and provenance | Demonstrator influence, not capital share | Validate exact total; no hidden normalization |
| `forecasts[].curator_id` | Card title and accessible labels | Identity of the input | Duplicate ID is an error |
| `forecasts[].q[]` | Five numeric inputs and table | Occupancy probability per bin | Field-level validation; no zero-filled vector |
| `aggregate_q[]` | Bars, centre delta, exact table | **Target occupancy probability mass** | Never label as tokens, liquidity, TVL, fees or APY |
| `aggregate_q_wad[]` | Expert/raw JSON view | Exact integer WAD target | Display as strings; no JS `Number` conversion |
| `status` | Result badge | `COMPUTED_SYNTHETIC_TARGET` only | Any other status is not rendered as success |
| `execution.allocation_status` | Target/actual split | `NOT_ATTEMPTED` | Do not infer from HTTP 200 |
| `execution.transaction_hash` | Evidence/execution row | `null`: no transaction | Display “No transaction,” never a fabricated hash/link |
| `execution.observation_status` | Observation view | `NOT_STARTED` | Do not draw protocol intervals |
| `execution.economics_status` | Economics view | `UNAVAILABLE` | No zero NAV or zero fee substitution |
| `execution.actual_positions` | Actual allocation table | Empty because no adapter ran | Empty state with reason |
| `execution.actual_liquidity` | Actual liquidity table | Empty because no adapter ran | Empty state with reason |
| `evidence.source` | Every derived panel | `SYNTHETIC` evidence class | Unknown source requires caution, not live styling |
| `evidence.preview_digest` | Digest bar/download | Local SHA-256 preview identity over the contract's ASCII-safe canonical request JSON | Copy exact server string; never call it a chain commitment or recompute with a different encoding |
| `evidence.not_chain_commitment` | Evidence explainer | Explicit trust boundary | Must remain visible in raw/exported receipt |
| `calibration.scores_relative_nats` | Score table/bars | Relative log score in nats | No currency/yield unit or “outperformance” headline |
| `calibration.updated_weights` | Influence table | Bounded next-round demonstrator weights | Preserve exact decimal strings and sum |
| `calibration.observed` | Synthetic observation example | Declared math-example outcome | Label not a tick-time receipt |
| `capabilities` | Evidence/gate list | What is local vs closed | Do not convert a documented capability into an executed one |
| `error.code/message/fields` | Inline form/server notice | Actionable validation/failure reason | Preserve last good data; offer retry where appropriate |

## 3. Component ownership matrix

| Component | Reads | Writes/calls | Must never do |
|---|---|---|---|
| `App` | Demo/load state, active view | Initial demo fetch, preview request dispatch | Fetch inside every child or duplicate derived state |
| `ForecastEditor` | Fixture + local editor state | `onSubmit(request)`, reset/edit actions | Commit, sign, silently normalize or call wallet |
| `DistributionChart` | Initial/current aggregate + labels | None | Treat q as asset allocation or hide tails |
| `ExecutionPanel` | `execution` object | None | Show a successful position from target q |
| `ObservationPanel` | Observation example + execution state | None | Fill missing protocol intervals with synthetic y |
| `CalibrationPanel` | Calibration response | Optional explicit calibration request | Call score “return,” “alpha” or “profit” |
| `EconomicsPanel` | Execution/economics status + policy metadata | None | Invent NAV, APY, HWM, fee or exit availability |
| `EvidencePanel` | Exact last response + evidence metadata | Clipboard/download local response | Recompute/relabel server digest or include secrets |
| `api/client` | Typed request/response | Fetch and parse errors | Fallback to fake data on network failure |

## 4. State and status mapping

| Situation | Visual treatment | Screen-reader/text requirement |
|---|---|---|
| Initial request loading | Skeleton or progress label | “Loading synthetic fixture” |
| Request success | Signal accent + status badge | “Synthetic target updated” |
| Dirty editor | Notice accent + stale badge | “Inputs changed; preview not rerun” |
| Local invalid input | Danger outline + field message | Curator/bin/weight and correction |
| Server 4xx | Inline error panel | Server code/message; last good result retained |
| Network failure | Notice panel + retry | “Backend unavailable”; no fake data |
| No execution | Neutral empty state | “No allocation attempted” |
| No observation | Gap/empty timeline | “No protocol observation started” |
| No economics | Unavailable rows | Reason and missing source, not zero |
| Synthetic example | Distinct source tag | “Synthetic mathematical example” |

## 5. Contract-change procedure

A producer/consumer change is a shared-contract change, not an independent frontend tweak:

1. Update `docs/development/API-CONTRACT.md` and this ledger.
2. Add a backend compatibility test and a frontend consumer test that fails on the old behavior.
3. Re-review the changed schema before downstream implementation resumes.
4. Re-read all consumers, including raw JSON export and error handling.
5. Re-run backend, frontend, typecheck, build, documentation and independent review gates.
6. Record new source/test hashes; old approvals do not transfer.

## 6. Explicit non-mappings

- `q` does **not** map to token amounts, active liquidity, fee share, NAV or APY.
- A preview digest does **not** map to a commitment, transaction hash, PoolId or receipt ID on-chain.
- A synthetic observed outcome does **not** map to `afterSwap` intervals or a valid `y` for an applied epoch.
- A relative log score does **not** map to LP alpha, fee eligibility or benchmark outperformance.
- `rho=0` does **not** map to a completed fee policy implementation.
- A future Uniswap LP API response does **not** map to EnsembleLP router-owned positions without a separately reviewed ownership adapter.
- A successful frontend build does **not** map to visual accessibility, protocol safety or deployment readiness.

These non-mappings are acceptance requirements, not disclaimers to hide below a success-looking dashboard.
