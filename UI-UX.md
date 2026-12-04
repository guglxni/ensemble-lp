---
document: ensemble-lp-ui-ux
version: 1.0.0
state: earlier interface contract; the hosted forecast studio reads the live epoch
---

# UI/UX design — a calm instrument for uncertain forecasts

The hosted forecast studio reads the live epoch on the chain you select. It does not show a sample roster. The sections below are the earlier interface contract.

## 1. Design thesis

**Make uncertainty useful without making it look like yield.** EnsembleLP is an evidence instrument for a shared liquidity experiment. The interface should feel closer to a well-designed observability console than a trading casino: precise, quiet, inspectable and comfortable with blank states.

The primary user question is not “how much did I make?” It is:

> “What did the curators say, what changed mathematically, what actually happened, and which questions remain unanswered?”

Every visual decision reinforces the separation between **forecast skill**, **execution**, **observation** and **economics**.

## 2. Audience and jobs

| Audience | First job | Design response |
|---|---|---|
| Curator | Express a distribution and understand its influence | Exact editable vectors, visible weights, before/after comparison |
| LP/evaluator | See whether an allocation really happened | Target/actual split, explicit transaction and position absence |
| Reviewer | Replay the evidence and find limitations | Source labels, digest, raw JSON, capability gates, links to specs |
| Operator | Understand pending or failed states | Textual state, reason, next safe action; no false green |

Do not optimize the first screen for a speculative depositor conversion funnel. There is no live deposit product in this slice.

## 3. Information architecture

The default Studio is one continuous vertical story, not a collection of unrelated dashboard cards:

```text
Context / synthetic boundary
        ↓
Forecast inputs (what people believe)
        ↓
Aggregate target (what arithmetic follows)
        ↓
Execution status (what did not happen on-chain)
        ↓
Observation + calibration (what the example measures)
        ↓
Economics + evidence (what is unknown and how to inspect it)
```

Secondary views are diagnostic lenses on the same response, not separate products:

- **Studio** — edit and compute the target.
- **Observation** — distinguish protocol time evidence from the synthetic math example.
- **Calibration** — inspect score and influence provenance.
- **Economics** — inspect unavailable accounting and policy boundaries.
- **Evidence** — copy/export the exact local record and review capabilities.

## 4. Visual language: “signal on slate”

### Tokens

| Token | Value | Use |
|---|---|---|
| `--ink-0` | `#0d1110` | Page background |
| `--ink-1` | `#131917` | Primary surface |
| `--ink-2` | `#1a221f` | Raised/editor surface |
| `--line` | `#2c3934` | Borders and dividers |
| `--text` | `#edf3eb` | Primary text |
| `--muted` | `#a0aea5` | Secondary text; never tiny low-contrast body copy |
| `--faint` | `#718078` | Nonessential metadata only |
| `--signal` | `#c8f36a` | Computed target and primary action; not profit |
| `--alice` | `#c2b2ff` | Alice series + text label |
| `--bob` | `#79d9e7` | Bob series + text label |
| `--observed` | `#f0eee4` | Observed math-example series |
| `--notice` | `#f2bd6b` | Warnings, unavailable and stale states |
| `--danger` | `#ff9c91` | Validation and failure |

Use a subtle grid or hairline background texture only if it does not reduce text contrast. Avoid neon gradients, glowing profit numbers, floating coin illustrations and decorative sponsor logos.

### Typography

- Display/product title: `Space Grotesk`, system sans fallback; weight 600, tight but readable tracking.
- Body: system sans (`Inter`, `-apple-system`, `BlinkMacSystemFont`, `Segoe UI`, sans-serif).
- Numeric vectors, hashes, ticks and timestamps: `IBM Plex Mono`, `SFMono-Regular`, `Consolas`, monospace; tabular numerals.
- Labels are uppercase only for short metadata, never for paragraphs or instructions.
- Minimum body size `14px`; primary data `16–20px`; hero numeric delta may be `48px` but must have a plain-language label.

### Shape and spacing

- Radius `12px` for panels, `8px` for controls, `999px` only for compact status pills.
- Spacing follows a 4/8px rhythm: 8, 12, 16, 24, 32px.
- Borders do more work than shadows. Use one restrained elevated shadow for dialogs only.
- Desktop content max width `1440px`; reading columns never become full-bleed text.

## 5. Signature components

### `SyntheticBoundaryBanner`

Persistent top-level banner with a small square marker, `SYNTHETIC / LOCAL ONLY`, and one sentence: “Arithmetic and interface behavior are real in this local slice; chain execution and economic outcomes are not connected.” It remains visible on every view.

### `ForecastCard`

- Curator name and colored series key, plus explicit `curator_id`.
- Five inputs in bin order, each labelled with the bin name and percentage meaning.
- Weight field and exact sum indicator.
- A small “unchanged”/“edited” text state, not only a color change.
- Actions: restore initial, apply deliberate example, clear local edits. No commit/sign button in the synthetic slice.

### `AggregateHero`

Large centre value with a delta (`30% → 35%`), a caption “target occupancy probability mass,” and the server status. The chart below compares initial and current target with distinct line/fill treatments. Always include exact values in a table.

### `TargetActualSplit`

Two columns with different visual weight:

- Left: mathematical target, q values and preview digest.
- Right: actual positions, actual liquidity, transaction hash and observation origin; each has a clear `NOT_ATTEMPTED`/`NOT_STARTED` state.

The right column must not look like a disabled version of a successful allocation. It is an evidence boundary.

### `EvidenceState`

A consistent row pattern: status icon + text status + plain reason + optional next action. Examples:

- `NOT_ATTEMPTED` — “No v4 adapter is connected in this local slice.”
- `UNAVAILABLE` — “No actual inventory or common-quote mark was supplied.”
- `STALE` — “Inputs changed; rerun the synthetic preview.”
- `SYNTHETIC` — “This is a declared mathematical example, not a chain receipt.”

### `DigestBar`

Monospace truncated digest with full value available to screen readers/copy, algorithm label, copy button and download button. Never call it a commitment or transaction ID.

## 6. Interaction rules

1. Editing does not silently submit or normalize. The user explicitly chooses **Compute synthetic target**.
2. While a request is pending, show a small progress label and keep prior results readable.
3. On success, announce “Synthetic target updated” and show the server response timestamp only if the server supplies one; do not invent a chain time.
4. On local validation failure, identify the exact curator/bin/weight and focus the first invalid field.
5. On server failure, preserve the last good response and show the server message plus retry.
6. Reset actions are reversible within the session and never represented as deleting on-chain data.
7. Copy and download provide success/failure feedback; clipboard denial is not shown as success.
8. No fake wallet connect, disabled “coming soon” transaction buttons or clickable rows that lead nowhere.

## 7. Motion and sensory design

Motion is restrained and explanatory: a 160–220ms opacity/translate transition for panel updates and a short focus/active state. Do not animate probability bars in a way that implies capital movement. No confetti, countdown pressure, pulsing live dots or animated profit counters.

Honor `prefers-reduced-motion: reduce` by removing nonessential transitions. All status changes remain understandable in a static screenshot and to a screen reader.

## 8. Responsive and accessibility acceptance

- **Wide (`≥1200px`)**: navigation rail + two-column Studio; chart and exact table can sit side by side.
- **Medium (`900–1199px`)**: compact rail + one main column with target/actual split retained if readable.
- **Small (`<900px`)**: single column; secondary views remain reachable; no horizontal page overflow.
- **Phone (`<640px`)**: horizontal scroll only inside labelled data tables; inputs stack; actions remain full-width and keyboard reachable.

Target WCAG 2.2 AA contrast: normal text at least 4.5:1, large text and UI boundaries at least 3:1. Verify actual computed colors rather than assuming a token is readable. Every chart has a textual equivalent; every status has words and an icon/shape in addition to color.

## 9. Copy deck

| Context | Approved copy |
|---|---|
| Product descriptor | “Forecast the time. Inspect the liquidity.” |
| Primary action | “Compute synthetic target” |
| Target result | “Target centre occupancy mass” |
| Execution empty | “No allocation attempted” |
| Observation empty | “No protocol observation started” |
| Economics empty | “Actual economics unavailable” |
| Calibration caveat | “Relative log score measures forecast calibration, not LP return.” |
| Dirty result | “Inputs changed — preview not rerun” |
| Export | “Download synthetic receipt” |

Avoid: “AI alpha,” “guaranteed yield,” “live profit,” “verified on-chain” (without a receipt), “passive fallback” for an infeasible forecast, and “ERC-4626 vault” for the proposed dual-token model.

## 10. Design QA checklist

Before calling the UI complete, inspect the actual rendered behavior at wide and phone widths where a browser check is available. Confirm: no clipped vector fields, no unreadable mono text, no chart without a table, no missing focus ring, no status conveyed only by color, no misleading successful transaction affordance, and no console/runtime errors. If browser-visual verification is not available, report that limitation explicitly; a successful Vite build is not a visual QA claim.
