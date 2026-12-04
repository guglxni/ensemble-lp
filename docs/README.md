# Documentation index

Start with the [root README](../README.md) for the project overview, then use this page to find the right deep dive.

**Hookathon project ID: `HK-UHI11-1317`** · UHI11 · Active Management and Curation

The 2026-12-04 picture for a judge (three-chain wallet epoch, open-roster epoch 2 addresses, finalized v1 hooks, and the paused Reactive keeper) is the [root README status](../README.md#status-on-2026-12-04). Connect, commit, reveal, and swap are in [`JUDGE_GUIDE.md`](JUDGE_GUIDE.md).

## Understand the protocol

| Document | Read it for |
|---|---|
| [`../PRD.md`](../PRD.md) · [`../REQUIREMENTS.md`](../REQUIREMENTS.md) | Product intent and numbered requirements (INP / POL / OBS / ECO / INT / UI / EVD) |
| [`../ARCHITECTURE.md`](../ARCHITECTURE.md) | Components, epoch phases, failure matrix, exit algorithm |
| [`../MATH.md`](../MATH.md) | Aggregation, occupancy, scoring and Hedge update, with the Decimal reference fixture |
| [`CONTRACTS.md`](CONTRACTS.md) | Contract interfaces, events, errors and invariants |
| [`ALLOCATION.md`](ALLOCATION.md) | Deterministic five-range planner and the integer lambda search |
| [`DECISIONS.md`](DECISIONS.md) | Design decisions and what was rejected |
| [`RESEARCH-FOUNDATIONS.md`](RESEARCH-FOUNDATIONS.md) | Papers and sources mapped to formulas, contracts and tests; the [README research section](../README.md#research-foundations-the-papers-behind-ensemblelp) is the readable summary |
| [`RESEARCH-LINK-CHECK.md`](RESEARCH-LINK-CHECK.md) | Generated record: every research URL, HTTP status and title match |
| [`../SECURITY.md`](../SECURITY.md) | Threat model, trust boundaries and non-claims |
| [`LICENSING.md`](LICENSING.md) | MIT repository license, and why `protocol/src` stays `UNLICENSED` |

## Run and verify

| Document | Read it for |
|---|---|
| [`JUDGE_GUIDE.md`](JUDGE_GUIDE.md) | How a judge connects, commits, reveals, and swaps. Swaps count only after activate |
| [`JUDGE-EPOCH.md`](JUDGE-EPOCH.md) | Epoch 2 addresses, deadlines, and the COMMIT phase on the three lanes |
| [`TESTNET.md`](TESTNET.md) | Historical v1 deployments on Ethereum, Base and Unichain Sepolia. Read the [root status](../README.md#status-on-2026-12-04) before treating a lane as an open commit surface |
| [`REPRODUCE.md`](REPRODUCE.md) | Exact commands, toolchain pins and artifact rules for the local evidence |
| [`VAULT-MUTATION-EVIDENCE.md`](VAULT-MUTATION-EVIDENCE.md) | Which mutation-report hash matches the retained file |
| [`DOC-LINK-AUDIT.md`](DOC-LINK-AUDIT.md) | Current documentation-link audit findings |
| [`EVIDENCE.md`](EVIDENCE.md) | Evidence vocabulary: planned, locally executed, fork verified, testnet verified, independently reviewed |
| [`../TESTING.md`](../TESTING.md) | Test strategy, adversarial matrix and mutation controls |
| [`DEMO.md`](DEMO.md) | Demo storyboard and acceptance plan |

## Build and contribute

| Document | Read it for |
|---|---|
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Workflow, invariants, evidence rules, secrets and signing policy |
| [`../DEVELOPMENT.md`](../DEVELOPMENT.md) | Development process and review gates |
| [`development/`](development) | AIDLC adaptation, bounded loop engineering, traceability, API contract |
| [`agents/`](agents) | Multi-agent instruction packs, including the Reactive keeper runbook |
| [`../FRONTEND.md`](../FRONTEND.md) · [`../UI-UX.md`](../UI-UX.md) · [`../DESIGN.md`](../DESIGN.md) | Synthetic forecast studio design and UX contract |

## Integrations and research

| Document | Read it for |
|---|---|
| [`INTEGRATIONS.md`](INTEGRATIONS.md) · [`API-INTEGRATIONS.md`](API-INTEGRATIONS.md) · [`REPO-INTEGRATIONS.md`](REPO-INTEGRATIONS.md) | Uniswap, Reactive and reuse decisions |
| [`../research/README.md`](../research/README.md) | Research index and source provenance |
| [`../verification/`](../verification) | Hash-bound reviews, acceptance records and readiness reports |
| [`SUBMISSION-FORM.md`](SUBMISSION-FORM.md) | Hookathon submission answers (draft) |
