---
document: ensemble-lp-aidlc-adaptation
version: 1.0.0
state: pinned methodology adaptation; not native AIDLC execution
---

# AIDLC v2.11.5 adaptation record

## 1. Source baseline and version discipline

The methodology source is [`awslabs/aidlc-workflows`](https://github.com/awslabs/aidlc-workflows), stable release [`v2.11.5`](https://github.com/awslabs/aidlc-workflows/releases/tag/v2.11.5), commit `30d674ed196c7051222130ce344bf513c82eff2b`, published 2026-11-25.

The inspected `main` commit `229c9e5872dfdf56e9a52d7d7d1bb1116bc63c73` and preview `v2.11.6-preview.20261128.1` are **not** the stable baseline. Runtime, hook, adapter and documentation changes on those refs are not used as evidence for this record. The stable source documents used are:

- [Phases and stages](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/guide/04-phases-and-stages.md)
- [Artifacts reference](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/guide/14-artifacts-reference.md)
- [State and audit](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/guide/10-state-and-audit.md)
- [Construction reference](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/reference/04-stages/construction.md)
- [Rules and learning loop](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/guide/09-rules-and-the-learning-loop.md)
- [Porting to a new harness](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/harness-engineering/09-porting-to-a-new-harness.md)

## 2. What is reused

- Five phases and 33 stage names, with conditional scope membership rather than an assumption that every stage always runs.
- The intent-record layout under `aidlc/spaces/default/intents/261129-ensemblelp-development/`.
- Requirements → user stories → domain design → Unit DAG → contract design → delivery planning.
- Unit-major, serial Construction with a walking skeleton and per-Unit verification.
- Plan approval, independent review, build/test evidence, source manifests and traceability concepts.
- Durable state/audit separation and a learning/feedback loop.

Application code is outside `aidlc/`; the record contains method, state, audit and design evidence only.

## 3. What is deliberately not claimed

The stable repository has no `harness/hermes/` implementation. Its engine owns scope composition, state transitions, artifact-path resolution, audit emission, sensor execution, plan-approval guards, reviewer freshness and phase verification. Hermes prompts and manually written Markdown cannot provide those deterministic enforcement guarantees.

Therefore this project is **AIDLC-informed manual adaptation**, not “running AIDLC” and not native engine parity. In particular:

- `aidlc-state.md` is a coordinator-maintained cursor, not an engine-written state machine.
- `audit/local.md` is a coordinator-maintained history, not a complete upstream 134-event audit trail.
- Approval checklists are explicit local review decisions, not cryptographic/native human-presence receipts.
- The documented verification commands are run by Hermes tools and independently rerun; they are not engine-authorized command receipts.
- The root Git repository is initialised with a private GitHub remote (`guglxni/ensemble-lp`); commits use the existing SSH signing configuration and no publication or submission is implied by pushing.

A native Hermes harness would require a separate porting implementation, adapter/event contract, registration, packaging and deterministic tests. That is outside this product unit.

## 4. Lifecycle mapping

| Stable AIDLC phase | Local record and deviation |
|---|---|
| Initialization `0.1–0.3` | `aidlc-state.md`, `project-description.json`, `audit/local.md`; workspace was inspected manually rather than by the upstream scanner |
| Ideation `1.1–1.7` | Existing PRD/research plus `ideation/` artifacts; market research/team formation are marked skipped where not needed |
| Inception `2.1–2.9` | Existing architecture/contracts plus requirements, stories, refined mockups, domain design, Unit DAG, contract summary and delivery plan; no product-source reverse engineering was available at start |
| Construction `3.1–3.7` | Per-Unit functional design, code-generation plan, unit-test instructions, source manifest, code summary, traceability and reviews; Build and Test runs after Units; CI is skipped because no repository/CI was requested |
| Operation `4.1–4.7` | Skipped for the local synthetic slice; no deployment or production operations claim |

## 5. Canonical Construction artifact mapping

For each implemented Unit, the record must contain the applicable stable names:

```text
construction/<unit>/
  functional-design/functional-design.md       # local concise equivalent of functional spec/rules/entities
  code-generation/code-generation-plan.md
  code-generation/unit-test-instructions.md
  code-generation/source-manifest.json
  code-generation/code-summary.md
  code-generation/traceability.json
  code-generation/reviews/review-01.md          # spec compliance
  code-generation/reviews/review-02.md          # quality/security
construction/build-and-test/
  build-instructions.md
  build-and-test-summary.md
  test-results.md
  cross-unit-traceability.md
verification/phase-check-construction.md
```

The local `functional-design.md` is an explicit deviation/convenience consolidation, not a claim that every optional upstream design artifact was produced. `source-manifest.json` is written by the coordinator from actual files and hashes after implementation; it is never a worker's unverified self-description.

## 6. Review and gate semantics

The local sequence is:

1. Coordinator freezes the Unit contract and exact verification command.
2. Builder writes a focused failing test, observes RED, implements minimally, observes GREEN, and repeats per behavior.
3. Fresh reviewer checks specification compliance first.
4. A separate fresh reviewer checks quality/security second.
5. Coordinator re-reads all changed files, verifies the manifest and reruns the integrated gates.
6. Only then is the Unit marked `ACCEPTED_LOCAL`.

A review or test pass binds only the named current bytes. Any later edit invalidates the corresponding acceptance. A local pass never authorizes chain effects, credentials, deployment, publication or event submission.

## 7. Loop-engineering coupling

AIDLC supplies lifecycle decision points and artifact ownership. Loop engineering supplies the bounded cycle inside a Construction Unit: explicit trigger, reconstructed context, narrow authority, independent verifier, stop/escalation conditions and durable write-back. The local loop is manually triggered; scheduled read-only triage would be a separate future intent.

This coupling is a process adaptation, not evidence that EnsembleLP's real v4 positions, accounting, oracle/callback behavior or economic outcomes work. Those remain U5/U6 gates.
