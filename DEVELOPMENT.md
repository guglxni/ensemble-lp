---
document: ensemble-lp-development
version: 0.1.0
date: 2026-11-29
state: local construction started; synthetic product slice only
---

# EnsembleLP development plan — AIDLC v2 + loop engineering

> **Execution status:** this is an active local implementation plan, not a claim that the EnsembleLP protocol is built. The first delivery is a runnable, synthetic-only backend and frontend. No chain transaction, wallet signature, deployment, prize submission, or external write is authorized by this document.

## 1. Product outcome and the first observable example

A curator should be able to change a five-bin occupancy forecast and see the exact aggregate target change, while simultaneously seeing that no capital moved and no economic result is known.

The canonical example is deliberately small:

1. Alice begins at `[0.10, 0.20, 0.40, 0.20, 0.10]`; Bob is `[0.10, 0.10, 0.20, 0.25, 0.35]`.
2. Both have demonstrator weight `0.50`.
3. Alice changes to `[0.10, 0.15, 0.50, 0.15, 0.10]`.
4. The backend returns aggregate centre mass `0.35`, up from `0.30`.
5. The browser labels this **COMPUTED SYNTHETIC TARGET**. Allocation is `NOT_ATTEMPTED`, transaction hash is `null`, protocol observation is `NOT_STARTED`, and economics are `UNAVAILABLE`.

This is the walking skeleton. It proves a real UI → HTTP → deterministic domain → HTTP → UI path without pretending to prove Uniswap execution or LP returns.

## 2. Authoritative inputs and boundaries

Read these as one contract, in this order:

| Input | What this implementation takes from it |
|---|---|
| [PRD.md](PRD.md) | User jobs, canonical example, acceptance scenarios, non-goals |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Trust boundaries, phase timing, direct-core future topology |
| [MATH.md](MATH.md) | Five-bin occupancy semantics, relative log score, bounded weight update |
| [docs/CONTRACTS.md](docs/CONTRACTS.md) | Shared field names, null semantics, exact lifecycle and future adapter gates |
| [docs/ALLOCATION.md](docs/ALLOCATION.md) | Future five-range geometry and fail-closed allocation requirements |
| [SECURITY.md](SECURITY.md) | Input validation, domain binding, failure and secret handling |
| [TESTING.md](TESTING.md) | Evidence layers and named negative controls |
| [DESIGN.md](DESIGN.md) | Existing presentation requirements and prohibited copy |
| [FRONTEND.md](FRONTEND.md) | Frontend program design and component ownership |
| [UI-UX.md](UI-UX.md) | Visual, interaction, accessibility and responsive design contract |
| [docs/FRONTEND-BACKEND-MAPPING.md](docs/FRONTEND-BACKEND-MAPPING.md) | Field-level producer/consumer mapping |
| [docs/development/API-CONTRACT.md](docs/development/API-CONTRACT.md) | Frozen local HTTP contract for the walking skeleton |

The following remain **closed gates**, not tasks to silently fill with mocks:

- Exact pinned Uniswap v4 adapter behavior, position ownership, fee/principal decomposition and settlement.
- Allocation-fit monotonicity, token decimal conversion, residuals and worst-case `K<=5` gas/stack profile.
- Real hook permission mining, `afterSwap` integration, oracle/Chainlink and Reactive callback execution.
- Two-token share/exit accounting and last-holder residual settlement.
- Mainnet/testnet deployment, wallet signing, API credentials, security audit and event submission.

A synthetic implementation may prove its own arithmetic and presentation. It must not upgrade those results into protocol, financial, security or novelty claims.

## 3. AIDLC v2 adaptation

The authoritative source is [`awslabs/aidlc-workflows`](https://github.com/awslabs/aidlc-workflows), stable tag **`v2.11.5`**, commit **`30d674ed196c7051222130ce344bf513c82eff2b`**. The repository describes five phases and 33 stages, human approval gates, source-bound artifacts, persistent state and audit records. Its native harness list does not include Hermes; no native AIDLC execution is claimed here.

This project uses an **AIDLC-informed manual adaptation** of the harness-neutral methodology with a local record at:

```text
aidlc/spaces/default/intents/261129-ensemblelp-development/
```

The record uses the stable artifact vocabulary and phase order, with deviations and enforcement gaps recorded in [docs/development/AIDLC-ADAPTATION.md](docs/development/AIDLC-ADAPTATION.md). Application code stays outside `aidlc/`; the record contains method, state, audit and design evidence only. There is no root Git repository, so AIDLC's commit/publish steps are intentionally not performed or claimed.

| AIDLC phase | Local disposition | Evidence |
|---|---|---|
| Initialization `0.1–0.3` | Completed as a manually inspected scaffold | `aidlc-state.md`, `project-description.json`, workspace inventory |
| Ideation `1.1–1.7` | Existing PRD/research reused; new UI brief and scope recorded | `ideation/`, `PRD.md`, `UI-UX.md` |
| Inception `2.1–2.9` | Existing architecture/contracts reused; API, units, DAG and delivery plan added | `inception/`, `docs/development/API-CONTRACT.md` |
| Construction `3.1–3.7` | Active; unit-major, serial, walking skeleton first | `construction/`, source trees, test receipts |
| Operation `4.1–4.7` | Skipped for this local slice; deployment and production operations remain closed | `verification/phase-check-construction.md` when ready |

Every construction unit follows: **functional design → failing behavior test → minimal implementation → focused green → full relevant gates → independent specification review → independent quality review → coordinator integration**. A later unit cannot consume an unreviewed changed contract.

## 4. Loop-engineering contract

Loop engineering is implemented as a bounded development-control loop, not an unattended permission to change the product. The durable policy is [docs/development/LOOP-ENGINEERING.md](docs/development/LOOP-ENGINEERING.md).

| Element | Local rule |
|---|---|
| Trigger | Explicit coordinator invocation only; no cron, webhook or background mutation in this slice |
| Context projection | Re-read the current plan, API contract, source files and test manifests on every run |
| Authority | Write only the named unit's files; no credentials, commits, pushes, deployments or external submissions |
| Verifier | Deterministic tests/builds plus a fresh independent spec and quality review; self-report is insufficient |
| Stop condition | All named acceptance checks pass, or a failure/ambiguity/scope expansion stops the unit |
| Budget | Maximum three implementation/fix iterations per unit; a third failure escalates instead of thrashing |
| Write-back | Append a hash-bound result to the AIDLC audit and update the durable loop state; stale evidence cannot close a new hash |
| Escalation | Human decision required for chain effects, credentials, dependency/license uncertainty, scope changes or unresolved failures |

The loop is deliberately **report-and-verify first**. A future scheduled loop would require a separate approval and a narrower authority boundary.

## 5. Units and dependency graph

| Unit | Deliverable | Depends on | Ownership |
|---|---|---|---|
| U0 | Frozen local API schema, fixture semantics, design and traceability docs | Existing reviewed specifications | Coordinator |
| U1 | Python domain package and FastAPI forecast/calibration/demo endpoints | U0 | Backend implementer |
| U2 | React/TypeScript shell and forecast studio wired to U1 | U0 + U1 reviewed API | Frontend implementer |
| U3 | Observation, calibration, economics-unavailable and evidence views | U1 + U2 shell | Frontend vertical-slice implementer |
| U4 | Manual loop runner, evidence manifests and integrated verification | U1–U3 | Tooling implementer |
| U5 | Real pinned v4 adapter and local protocol integration | New source/license/compiler gate | Accepted through HOOK-5B; core demo approved; integrated Vault demo in final review |
| U6 | Wallet/testnet/deployment path | U5 + explicit user authorization | Ethereum Sepolia core lifecycle executed on chain (see [docs/TESTNET.md](docs/TESTNET.md)); other lanes via the same runner |

U1–U4 are the only units authorized for the current local build. U5/U6 are recorded to prevent the UI from implying that a future adapter already exists.

## 6. Acceptance criteria for the local slice

### Backend

- `GET /api/v1/health` returns a truthful service/version/mode payload.
- `GET /api/v1/demo` returns the canonical Alice/Bob fixture, initial and changed arithmetic, calibration example, and explicit unavailable execution/economics fields.
- `POST /api/v1/forecast/preview` validates exact five-bin vectors, positive weights, cardinality, finite decimal strings and unique curator IDs.
- The canonical changed request returns centre `0.35`; the initial request returns centre `0.30`.
- Invalid vectors, duplicate identities, wrong bin counts, nonfinite values and weight mismatches return structured `4xx` errors and never a fallback aggregate.
- Calibration returns relative log scores in nats and bounded weights with the documented sign and exact sum.
- No endpoint signs, broadcasts, invokes a provider API, reads a wallet, or claims a chain receipt.

### Frontend

- The default screen shows the complete forecast → target → execution/evidence path with a prominent synthetic/local badge.
- A user can edit Alice, submit the real HTTP preview, and see the returned `35%` centre target; Bob and weights remain visible.
- Target probability mass is never labelled token percentage, liquidity, TVL, fees, APY or profit.
- Actual allocation, transaction, observation and economics panels have explicit empty/unavailable states.
- Observation and calibration examples are labelled synthetic and visually distinct from protocol evidence.
- Evidence digest copy and JSON download operate on the actual last server response.
- Loading, error, invalid, stale, empty and unavailable states are accessible and understandable without color alone.
- Keyboard navigation, labelled inputs, focus visibility, responsive layout and reduced-motion behavior are implemented and tested where practical.

### Integration and documentation

- Backend tests, frontend tests, TypeScript typecheck and production build run successfully from the documented commands.
- The existing documentation helper suite remains green.
- The documentation audit has no new broken local links or malformed fixture references.
- Independent spec and quality reviews cover the exact current source hashes; coordinator reruns the integrated gates after the last edit.
- The final report distinguishes local synthetic verification from real protocol verification.

## 7. Commands and evidence policy

Once the corresponding files exist, the canonical local checks are:

```bash
python -m unittest discover -s tools/tests -v
backend/.venv/bin/python -m pytest backend/tests -q
npm --prefix frontend run test -- --run
npm --prefix frontend run typecheck
npm --prefix frontend run build
python tools/audit_docs.py --workspace
```

Each run must record the actual command, exit code, runtime, source/test hashes and named test count. A zero-test discovery, an unexecuted check, a copied historical pass or a successful final logging command is not acceptance evidence. Raw secret-scan output and credentials are never written into the development record.

## 8. Delivery sequence

1. Freeze U0 documents and the API schema.
2. Implement U1 with TDD and review it before frontend integration.
3. Implement U2/U3 against the reviewed API, with real HTTP client tests and production build verification.
4. Add U4 loop/evidence tooling and run all gates from the integrated workspace.
5. Obtain fresh independent reviews and publish only a local handoff; do not initialize Git, push, deploy or submit without a new explicit request.

The next architectural decision after this slice is not “add more UI.” It is whether the exact pinned v4 source and accounting gates can be satisfied. Until then, the product remains a synthetic evidence console, not an LP execution system.
