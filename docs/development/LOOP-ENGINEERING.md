---
document: ensemble-lp-loop-engineering
version: 1.0.0
state: active manual development loop; no unattended authority
---

# Loop engineering for EnsembleLP

## 1. Why a loop, and why bounded

The project has a large specification and several high-consequence unknowns. A single long code-generation pass would hide interface drift and make a green-looking UI more persuasive than the underlying evidence. The development loop therefore makes one small, checkable transition at a time and writes the result outside conversational memory.

This adapts the practitioner pattern described in [O'Reilly's Loop Engineering](https://www.oreilly.com/radar/loop-engineering/) and [Practical Loop Engineering](https://www.oreilly.com/radar/practical-loop-engineering/), and the [HumanLayer/Dex Horthy discussion](https://newsletter.pragmaticengineer.com/p/context-engineering-with-dex-horthy): durable state, small changes, deterministic back pressure, and a maker/checker split. It also follows the version-bound evidence concerns described in [Loop Engineering: Version-Bound, Evidence-Gated Coordination](https://arxiv.org/html/2611.18571). Those sources inform the process; they do not establish EnsembleLP product quality.

**Source distinction:** a goal loop repeats until a declared condition holds; a scheduled loop is appropriate for recurring discovery or read-only triage. Neither pattern proves that the declared condition is a good product judgment. This build uses the first pattern for local Construction Units only. A future scheduled loop must be separately approved and read-only by default. HumanLayer's context-utilization ranges are practitioner heuristics, not correctness thresholds; this record uses compact unit contexts and fresh reviewers instead of treating a percentage as a guarantee.

## 2. Six-part loop contract

| Part | EnsembleLP implementation |
|---|---|
| **Trigger** | A coordinator explicitly starts one unit or one verification pass. No schedule, webhook, autonomous commit or production trigger is enabled. |
| **Context projection** | Reload `DEVELOPMENT.md`, the frozen API contract, the named unit's source and tests, and the current file hashes. Never rely on a worker's summary as the state of the tree. |
| **Authority boundary** | A worker may edit only its assigned files. It may run local tests and installs required by the plan. It may not access secrets, create commits, push, deploy, sign, broadcast, submit forms or widen scope. |
| **Verifier** | First a fresh spec-compliance reviewer, then a fresh quality/security reviewer. Deterministic tests, typecheck, build and documentation audit are coordinator-rerun after integration. |
| **Stop condition** | Stop on accepted named behavior and clean gates, or stop earlier on ambiguity, missing source, failed verification, changed shared contract, budget exhaustion or any request for a consequential external effect. |
| **Write-back** | Record unit, exact file hashes, commands, exit codes, test counts, review verdicts, unresolved gates and next action in the AIDLC record. Evidence is keyed to the current bytes. |

## 3. State machine

```text
QUEUED
  → CONTEXT_LOADED
  → IMPLEMENTING
  → LOCAL_VERIFICATION
  → SPEC_REVIEW
  → QUALITY_REVIEW
  → COORDINATOR_VERIFICATION
  → ACCEPTED_LOCAL

Any state → BLOCKED
Any state → REVISING (a reviewer requests changes)
REVISING → LOCAL_VERIFICATION
BLOCKED → QUEUED only after a new explicit decision
```

`ACCEPTED_LOCAL` means only that the named local behavior passed on the recorded source hashes. It is not a production, security, economic, deployment or event-acceptance state.

## 4. Iteration and cost budget

- One walking skeleton first; no horizontal “all backend, then all frontend” build.
- Maximum **three** implementation/fix iterations per unit. Each iteration must have a new failing behavior or a concrete reviewer finding.
- Stop after **two successive attempts with no measurable progress**, or when the same verifier failure repeats without a new hypothesis. Escalate instead of generating another unchanged patch.
- The verification command is the exact command recorded in the unit plan; a worker may not substitute a new command at verification time to manufacture a pass.
- A failed test is not fixed by deleting or weakening its assertion. Investigate the root cause and add a regression case.
- A changed shared schema invalidates downstream review and requires a new contract review before consumers continue.
- A worker's claimed test count is not evidence until the coordinator independently parses or reruns it.
- No unattended loop can grant itself more time, files, network access, credentials or authority.

## 5. Evidence record shape

Each accepted or blocked unit writes a record containing at least:

```json
{
  "unit": "U1",
  "status": "ACCEPTED_LOCAL | BLOCKED",
  "source_hashes": {"path": "sha256"},
  "test_hashes": {"path": "sha256"},
  "commands": [{"command": "...", "exit_code": 0}],
  "named_tests": {"passed": 0, "failed": 0, "skipped": 0},
  "spec_review": {"verdict": "PASS | REQUEST_CHANGES", "review": "path"},
  "quality_review": {"verdict": "APPROVED | REQUEST_CHANGES", "review": "path"},
  "unresolved_gates": ["..."],
  "next_action": "..."
}
```

The real record must contain actual counts and hashes, not this illustrative zero-valued shape. Failed commands retain their nonzero exit codes even if a later logging command succeeds.

## 6. Human escalation rules

Stop and ask for a new decision before:

- selecting or adopting a dependency with unresolved license/compiler compatibility;
- implementing real token movement, share redemption, fee accounting or oracle-dependent policy;
- using a private key, API key, wallet, signature or external credential;
- deploying to a public network or exposing the local API beyond loopback;
- publishing a repository, submitting a hackathon form or representing a prize/track eligibility;
- expanding the synthetic UI into a claim of live liquidity, profit, security or verified execution.

A reviewer cannot approve away these gates. A green local test cannot authorize them either.

## 7. Recovery after interruption

On resume, reconstruct the current state from the workspace and the AIDLC record. Re-hash every owned source and test file. If bytes differ from the last receipt, mark the prior evidence stale and rerun the affected verification. Do not “continue from the summary” without checking the actual files. If two writers touched a shared file, stop and reconcile the contract before another implementation pass.

## 8. Relationship to AIDLC v2

AIDLC supplies the phase/stage sequence, artifact ownership and human-gate concepts. Loop engineering supplies the repeatable control cycle inside each Construction unit and the durable stop/write-back discipline. In this Hermes adaptation those gates are coordinator-maintained checklists and independent reviews, not engine-enforced transitions. Operation remains skipped for this local slice; a future scheduled maintenance loop would be a new AIDLC intent with its own authority and approval, not an automatic extension of this one.
