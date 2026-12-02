---
document: hook-10-reactive-slither-execution
status: ANALYSIS_COMPLETE_PENDING_INDEPENDENT_MANUAL_TRIAGE
tool: Slither 0.11.3
analysis_success: true
analysis_error: null
process_exit: 255
---

# HOOK-10 Reactive Slither execution

Command from `protocol/` after an offline `forge build --build-info --offline`:

```bash
slither . --foundry-ignore-compile --exclude-dependencies \
  --filter-paths 'test/|lib/|script/' --disable-color \
  --json ../verification/HOOK-10-REACTIVE-SLITHER.json
```

The first foreground invocation exceeded the tool time limit. A tracked background rerun completed and wrote valid JSON. Process exit `255` corresponds to reported detector findings; the JSON itself records:

```text
success: true
error: null
detector findings: 170
impact: 1 High, 80 Medium, 53 Low, 34 Informational, 2 Optimization
Reactive-path findings: 29
JSON SHA-256: 9717e8a1a50d580af2a62e6e1de3483e333dd7d3a6ec1fcd03aa2dfbcadafe9d
```

The high-impact candidate is `arbitrary-send-eth` on `EnsembleReactiveAdapter._pay`; the destination is the immutable callback service provider, but this requires independent manual triage rather than dismissal. Slither also reports reentrancy candidates around callback requests, Hook transitions, debt cover, pause/resume, and existing production paths. These are inputs to the pending independent quality/security review, not accepted vulnerabilities or a clean security verdict.

Raw report: `verification/HOOK-10-REACTIVE-SLITHER.json`. No source was changed to suppress findings. No external RPC, wallet, signing, deployment, or broadcast occurred.
