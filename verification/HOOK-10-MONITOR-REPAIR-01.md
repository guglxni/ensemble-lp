---
document: hook-10-reactive-monitor-repair-01
status: IMPLEMENTED_PENDING_INDEPENDENT_REVIEW
prior_review: verification/HOOK-10-MONITOR-SPEC-REVIEW.md
manifest: verification/HOOK-10-MONITOR-MANIFEST-02.json
live_inputs_used: false
---

# HOOK-10 Reactive monitor repair 01

The repair worker was interrupted by a temporary model rate limit after writing the implementation and regression tests. The coordinator inspected the actual files, found one stale synthetic subscription fixture missing the newly required `OK_SUBSCRIPTIONS` diagnostic verdict, updated that fixture to the new schema, and reran the complete gates. No implementation requirement was weakened.

## Repaired findings

- Empty evidence arrays cannot produce live `OK`; component evidence, adjacent manifests, raw response content, and hashes are authenticated.
- Component verdicts must equal the worst nested finding; unavailable partial traces aggregate canonically with exit 3.
- MCP-backed commands enforce top-level diagnostic verdicts.
- Failed, pending, and unknown origin callbacks are not `OK`.
- RC identity is bound across subscription, health, origin, Reactive callback, and decode evidence.
- Callback recipient and request-key expectations are required and cross-checked.
- Added the read-only `decode-callback` command with transaction or raw-payload input, destination/recipient/gas/RC/function-signature validation, debt and code checks.
- Cross-chain block numbers are never subtracted; incomparable timing remains unknown/unavailable.
- Zero `topic0` is treated as a wildcard failure consistently with other zero topics.

## Executed verification

```text
/usr/local/bin/python3 -m compileall -q tools/reactive
PASS

/usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
Ran 79 tests
OK
0 skipped

/usr/local/bin/python3 -m unittest tools.reactive.tests.test_cli_report.CliTests.test_cli_synthetic_end_to_end_report_is_deterministic_twice -v
Ran 1 test
OK
```

The deterministic CLI test executes seven component commands — network, subscriptions, health, trace-origin, trace-reactive, decode-callback, and destination — followed by aggregate report generation twice. Canonical report bytes, summaries, and SHA-256 values match.

## Boundary

Fifteen source/test files are frozen in `verification/HOOK-10-MONITOR-MANIFEST-02.json`. No live MCP/RPC call, deployment, transaction, wallet, signing, or Git operation was performed. Fresh independent specification review and then quality/security review are mandatory before live monitor acceptance.
