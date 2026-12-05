---
document: ensemble-lp-ui-ux
version: 1.0.0
state: earlier interface contract; the hosted forecast studio reads the live epoch
---

# UI/UX design — a calm instrument for uncertain forecasts

The public root opens the landing page. The forecast studio reads the live epoch for the selected testnet. The sections below describe the earlier interface contract.

## Public landing and motion

The first screen pairs a one-sentence product explanation and a direct studio action with a forecast surface. The surface uses the two retained reveals from the selected finalized epoch. The slider changes their display weights locally. A table gives the five forecast shares and the observed tick-time distribution. The shape between bins is an illustration of those shares. The receipt link follows the selected epoch.

The landing page leads from the recorded epoch through the protocol steps, deployments and research. Architecture, operating constraints and service status are available under Technical reference. Existing deep links open the corresponding section. The wallet code loads when the visitor enters the studio.

The graphic uses Canvas 2D with a short, interruptible interpolation. It renders on mount, input changes and resize, and stops scheduling frames once it reaches the target. Reduced motion skips interpolation. CSS entrance effects use opacity and translation. Lucide supplies interface icons and DM Sans is self-hosted through Fontsource. This approach was selected over a persistent WebGL scene or a pre-rendered video because the graphic needs to respond to real data and work with ordinary controls. [High-performance animation guide](https://web.dev/articles/animations-guide), [reduced motion guidance](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html), [Motion accessibility documentation](https://motion.dev/docs/react-accessibility).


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

## Technology marks

The landing page identifies the chain, protocol or provider relevant to each action. Its groups describe EnsembleLP's usage and deployment status. Brand assets are served from the application origin, retain their aspect ratios and sit beside text labels. The brand owners retain their marks.

| Technology | Artwork and provenance |
| --- | --- |
| Across | Across primary lockup in aqua. [Source artwork](https://github.com/across-protocol/user-docs/blob/f7a8e7ab5a68916703ad1cfcb5708f83bd48054f/.gitbook/assets/Across%20Primary%20Logo%20Aqua.svg) |
| Arbitrum | Official docs hex mark. [Source artwork](https://github.com/OffchainLabs/arbitrum-docs/blob/c72e23c9310b275011647122832ab0b88db6fa68/public/img/logo.svg) |
| Base | Blue Base Square. [Source artwork](https://github.com/base/brand-kit/blob/eba9e730be34f8c9ae7f9a21f32cc6aafebe2ad1/logo/TheSquare/Digital/Base_square_blue.svg) |
| Brevis | White Brevis wordmark from the AaveAPY integration, checked against provider and ecosystem branding. [Source artwork](https://github.com/0xPabloLI/aaveapy/blob/d93f07a5649772fce262cc2afd7329c2b95c16f3/public/icons/partners/brevis-white.svg) |
| Chainlink | Blue hexagonal symbol from the official examples. [Source artwork](https://github.com/smartcontractkit/chainlink-functions-demo-app/blob/91af26b24c9dee0a879660b5b178c5cb9d44a42c/public/assets/ChainlinkSymbolBlue.svg) |
| Circle | Circle square mark. [Source artwork](https://github.com/circlefin/skills/blob/a0457677ce1ba6e1e20ca06cee1c21a39b77aaa8/plugins/circle/assets/logo-square.svg) |
| EigenLayer | White EigenLayer symbol from its docs. [Source artwork](https://github.com/Layr-Labs/eigenlayer-docs/blob/b265bd95169a06c4b61cefe452717a335a50a21b/static/img/eigenlayer-logo-dark.png) |
| Ethereum | Purple diamond from Ethereum.org. [Source artwork](https://github.com/ethereum/ethereum-org-website/blob/dec7910713eef210b55fcb86128606027c1dccbb/public/images/assets/svgs/eth-diamond-purple.svg) |
| Fhenix | Fhenix docs mark. [Source artwork](https://github.com/FhenixProtocol/fhenix-docs/blob/3ebe92f29e4ca59e63b7f4110672bb4550d5c09e/favicon.svg) |
| Flaunch | Magenta icon from the official kit, resized to 160 pixels. [Source artwork](https://github.com/flayerlabs/flaunch-gitbook/blob/bc9f1e39800d55a30d08cc9fb7e2b2bebf269c4e/.gitbook/assets/Flaunch-Logos.zip) |
| Ink | Ink docs symbol. [Source artwork](https://github.com/inkonchain/docs/blob/43c4b28f16323c8bbadc04556298f36021bbdc1c/public/logo/icon.svg) |
| Reactive Network | Network symbol and white Reactive wordmark, cropped to the primary brand artwork. [Source artwork](https://github.com/Reactive-Network/documentation/blob/0ac3064f8a56760e67aec75abf67f485f7859698/static/img/rn-docs-logo-white.svg) |
| Unichain | Pink icon from Uniswap’s interface. [Source artwork](https://github.com/Uniswap/interface/blob/675b2c959406a7b92ba025888fe19bd09c9b7dfe/packages/mycelium/src/assets/icons/unichain.svg) |
| Uniswap | Pink unicorn from Uniswap’s brand kit. [Source artwork](https://github.com/Uniswap/brand-assets/blob/1d829912a8b1c154b700984f88baa83142ee1a1b/Uniswap%20Brand%20Assets/Uniswap_icon_pink.svg) |
| USDC | USDC mark from Circle’s Arc Commerce example. [Source artwork](https://github.com/circlefin/arc-commerce/blob/1a4f09d79883c15cb2fa8527a3ad210b3e01a552/public/usdc-logo.svg) |
