# HOOK-10 monitor repair04 receipt

Repairs the two MINOR findings in `verification/HOOK-10-MONITOR-QUALITY-REVIEW-02.md` without changing the accepted monitor architecture.

## Changes

- `tools/reactive/transport.py`: replay now rejects `SERVER_BUSY` and `RPC_LIMIT_REACHED` when supplied as metadata `error_code`. Those states are only valid as validated JSON-RPC response errors; HTTP 200 plus non-JSON bytes cannot become a synthetic retry success. HTTP 429/503 status matching remains enforced.
- `tools/reactive/tests/test_monitor_repair03.py`: actual CLI bounded-JSON fixtures now use a symlink-free home-directory root and assert the exact integer/nesting parser messages, proving the path guard is not masking parser coverage. Added direct and aggregate negative controls for both impossible metadata retry codes.

## Coordinator gates

```text
Focused repair04 tests: 10/10 PASS
Full compileall: PASS
Full unittest discovery: 121/121 PASS, 0 skipped
```

The prior 120-test suite, 16 inverted quality probes, deterministic same-chain report, and deterministic Lasna `5318007 -> 11155111` timestamp report remain covered by the full suite. No live network, wallet, signing, deployment, or broadcast occurred. Fresh specification and quality/security reviews are required on manifest05.
