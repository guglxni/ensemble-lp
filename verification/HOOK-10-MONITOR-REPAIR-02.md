---
document: hook-10-reactive-monitor-repair-02
status: IMPLEMENTED_PENDING_INDEPENDENT_REVIEW
prior_review: verification/HOOK-10-MONITOR-SPEC-REVIEW-02.md
manifest: verification/HOOK-10-MONITOR-MANIFEST-03.json
live_inputs_used: false
---

# HOOK-10 Reactive monitor repair 02

## Closed findings

- `destinationDebt` and `destinationDebtClear` are independent required observations. Missing numeric debt returns `DESTINATION_DEBT_UNKNOWN`; missing debt-clear returns `DESTINATION_DEBT_CLEAR_UNKNOWN`. Neither value is derived from the other, and authenticated aggregates remain `UNAVAILABLE`.
- `--function-signature` is mandatory and must exactly equal `keepEpoch(address,address,uint64,bytes32,bytes32)`. Component schema validation and aggregate policy enforce the same signature.
- README now documents the seventh decode command, mandatory recipient/request-key aggregate inputs, payload-only limitations, independent debt fields, and seven-component deterministic test.

## Executed verification

```text
/usr/local/bin/python3 -m compileall -q tools/reactive
PASS

/usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
Ran 82 tests
OK
0 skipped

/usr/local/bin/python3 -m unittest tools.reactive.tests.test_cli_report.CliTests.test_cli_synthetic_end_to_end_report_is_deterministic_twice -v
Ran 1 test
OK
```

New regressions cover both Reactive-transaction and payload decode modes for each missing debt field, missing/wrong signatures, and authenticated seven-component aggregates with either debt field absent.

The independent review02 synthetic probe harness was replayed without modification. Both debt omissions now return component and aggregate `UNAVAILABLE`; missing/wrong signatures are rejected. Seven components plus aggregate ran twice with identical report SHA-256 `920bd50d8b4cbaa553fe5e2aaee7491a761a6301333c544d3efdaac50fad364b` and summary SHA-256 `b80451905de9f59d07438b58ec11e4d5432668f3b9f2a15777cad6974a3d17c2`.

Fifteen files are frozen in manifest03. No live MCP/RPC call, deployment, transaction, wallet, signing, or Git operation occurred. Fresh specification review and then quality/security review remain mandatory.
