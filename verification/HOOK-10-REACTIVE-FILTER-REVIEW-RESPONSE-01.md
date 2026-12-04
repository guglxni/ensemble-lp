---
document: hook-10-reactive-filter-review-response-01
date: 2026-12-03
responds_to: HOOK-10-REACTIVE-FILTER-SPEC-REVIEW-01.md (ACCEPT_WITH_FINDINGS) and HOOK-10-REACTIVE-FILTER-QUALITY-REVIEW-01.md (ACCEPT_WITH_FINDINGS)
note: dispositions are the author's; the reviewers did not re-review the fixes
---

# Review response 01

Both independent reviews returned ACCEPT_WITH_FINDINGS with no blockers. The `react()` change itself (`EnsembleEpochReactive.sol`, sha256 in `verification/reactive-filter-fix/green-results.md`) was found correct, minimal and byte-for-byte limited to the filter. The fixes below touch tests, the monitor and the testnet runner only; the contract source hash did not change after review.

**Review status: both independent reviews are complete on the contract change. The follow-up fixes listed here were NOT re-reviewed by an independent reviewer (PENDING).**

## Specification review findings

| # | Sev | Finding | Disposition |
|---|---|---|---|
| 1 | major | `tools/reactive` still required a one-topic Cron100 event | Fixed: the cron emitter policy now requires topic0 + indexed block number; other emitters keep one topic; tests in `test_live_mcp_compat.py` |
| 2 | minor | old-shape artifacts without a superseded pointer | Fixed for `docs/agents/REACTIVE-IMPLEMENTATION.md`; the retained MCP captures and dated reviews stay unchanged as historical records (listed in the design doc) |
| 3 | minor | 15 negative vectors in one assertion | Fixed: per-vector labelled assertions |
| 4 | minor | RED log without command/exit/hash, no fuzz RED | Fixed: `verification/reactive-filter-fix/RED-evidence.md` (second RED run includes the fuzz) |
| 5 | note | "independent" authentication wording | Fixed in the design doc |
| 6 | note | strict filter fails silently if the shape changes | Accepted; the real-callback run is the canary (design doc residual risks) |
| 7 | note | review file name, mutation-table row | Fixed |
| 8 | note | full suite not re-run by reviewer | The author's full run (347 tests) is in `green-results.md` |

## Quality/security review findings

| # | Sev | Finding | Disposition |
|---|---|---|---|
| 1 | major | `report.py` rejected `deployer_check = not-reported-by-mcp` | Fixed (schema accepts exactly that new state) + test |
| 2 | major | runner could not redeploy: committed `state.json` marks every stage done | Fixed: `--run NAME` writes to `deployments/reactive/NAME/`; run 01 evidence is untouched |
| 3 | major | signing retries could double-send | Fixed: signing never retries inside `cast`; `guarded_signing` retries only when the deployer's pending nonce did not move after a settle delay, otherwise it refuses; unit tests |
| 4 | minor | faucet request journaled only after the wait | Fixed: tx journaled immediately; resume waits instead of re-requesting; the faucet is skipped when the Lasna balance already covers the run |
| 5 | minor | looser label normalizers | Fixed: `fullmatch` with bounded character classes; tests |
| 6 | minor | failure can leave a subscribed RC | Mitigated: RC reserves are deposited before the adapter, and a failure now prints an explicit `--finish` warning (no automatic transaction in an error path) |
| 7 | minor | preflight/readback gaps, no `depositTo` caps | Fixed: `assert_cross_binding` stops before funding the adapter on any mismatch; reserve caps enforced |
| 8 | minor | `script_stage`/finish paths skipped chain-ID check | Fixed (`script_stage` override checks the chain ID before every broadcast) |
| 9 | minor | surviving mutants, aggregated vector test, fuzz never reached the valid branch | Fixed: frozen-literal gas assertion, a reentrant-system mock test for effect ordering, labelled vectors, fuzz forces the real shape in half the runs |
| 10 | minor | full `react` path against the real system contract never ran | Open until the live run below; it is the point of the run |
| 11 | minor | topic1 not bound to block number in the monitor, flat-vs-nested precedence, truncation ignored | Fixed: flat/nested conflicts are malformed evidence; `subscriptionsTruncated` is UNAVAILABLE; topic1 binding is left to the on-chain RC filter and the origin trace (documented limitation) |
| 12 | note | decision record did not mention the monitor | Fixed |
| 13 | note | password files after SIGTERM | Fixed: SIGTERM/SIGINT handlers run the cleanup |
| 14 | note | CLI tests need `$HOME` write access | Documented (run outside the sandbox) |
