---
document: hook-10-reactive-integration-independent-design-review-02
verdict: PASS
reviewed_design: verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md
reviewed_design_sha256: 1b55da4a260f9a4851976e90e0fb2f63956a0f501dee882fed279f94cb7b4561
reviewed_writer_contract: docs/agents/REACTIVE-IMPLEMENTATION-02.md
reviewed_writer_contract_sha256: 532ab58691d911360fc6f949a90860a50e340edb3958643f1021b5c65e5b85ac
prior_review: verification/HOOK-10-REACTIVE-DESIGN-REVIEW.md
prior_review_sha256: 363aba6f860eba96265e2b75d511d86cdf63304b2fdb8438a0ad20f35a4906b0
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
solidity_writer_a: MAY_START
live_monitor_acceptance: BLOCKED
---

# HOOK-10 Reactive integration independent design review 02

## Verdict

**PASS: 0 CRITICAL, 0 IMPORTANT, 0 MINOR findings. Solidity WriterA may start TDD under G2.**

All five prior findings are closed in the 02 design packet. The actual public Hook seam, two-sided Omni authentication, replay/domain binding, minimal `0.8.26` ABI boundary, no-production-change conclusion, bounded Lasna v4 absence finding, research controls, and disjoint writer gates remain sound. I found no new contradiction or unimplementable required test.

**Monitor status is separate and remains blocked.** The reviewed candidate manifest `verification/HOOK-10-MONITOR-MANIFEST-02.json` has the delegated SHA-256 `afc415f334786e276202dee11f3e2f7df647edf96304f6ab149d95849bdf054b` and records 79 passed, 0 skipped tests. Its current fresh specification review 02, SHA-256 `30eb88ccd38dadddadfc6a536d08dd76eb40288b4d6473120e31f609f209fe42`, is **FAIL** with 2 IMPORTANT and 1 MINOR findings. Therefore G1M/A16M has not passed, no live monitor aggregate may support G5/G6, and G6 remains blocked. This external monitor failure does not block WriterA because the 02 packet expressly separates the design gate from monitor acceptance and keeps their paths disjoint.

## Five required closures

### I-1 — Seventh decode component and repaired-monitor gate: CLOSED IN DESIGN; LIVE ACCEPTANCE STILL BLOCKED

- `docs/agents/REACTIVE-IMPLEMENTATION-02.md:405-451` now supplies the exact seventh `decode-callback --reactive-tx` command with destination `11155111`, adapter recipient, gas `600000`, RC, and canonical signature `keepEpoch(address,address,uint64,bytes32,bytes32)`. It also permits `--payload` only as the static/pre-deployment alternative, requires exactly one source, adds `DECODE_RUN/result.json` to `report`, and freezes `--expected-callback-recipient` plus `--expected-request-key`.
- The normalized schema at `:455-480` includes every required decode field and a strict acceptance oracle: `OK_DECODE`, all Boolean checks true, numeric destination debt zero plus debt-clear true, exact decoded destination/recipient/RC/gas, and no promotion of missing, false, mismatched, or unknown values to acceptance.
- Close and finalize callbacks require separate seven-component relations whenever their request keys differ. The report policy must contain that callback's exact recipient and request key.
- The design at `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md:407-427,442-454` and writer contract at `:386-390,632-650,674-681` require exact repaired-file hashes, fresh test counts, deterministic seven-component reports, and fresh independent monitor specification acceptance before live aggregates can support G5/G6.
- The actual candidate CLI/schema contains the seventh command and aggregate recipient/key inputs. The current monitor review's debt-field and signature findings are candidate implementation failures caught by G1M, not omissions or contradictions in this design packet. They must be repaired and freshly reviewed before live monitor use.

### I-2 — Locked policy identity versus expected scoring writes: CLOSED

- Design invariant 10 now names the fields that must remain unchanged: `_state.policyDigest`, `getPolicyDigest(epoch)`, policy aggregate/grid/roster/allocation/reason fields, closed `_state.rosterHash`, grid/config, active-position-set/allocation hashes, position liquidity, protocol token balances, and Vault supply. It expressly does not freeze the entire `PolicyRecord` or persistent scoring state.
- Design invariant 11 and writer real-Hook rows 9-11 require the exact existing production writes for reachable one-/two-valid finalization: `predictorScoreSetHash`, curator and epoch score records, valid forecast `scored` flags, persistent weights, and next-epoch roster hash. The oracle uses the actual `EnsembleScoring.score` result and the production score-set/roster hash domains.
- This matches `protocol/src/EnsembleHook.sol:206-268`: scoring writes the score records/hash at `:229-265`, persistent weights at `:266`, and the next roster hash at `:267`, while the closed state roster and policy digest remain locked. Existing `ScoringLifecycle.t.sol:82-171` demonstrates the same oracle and one-valid weight preservation.
- Zero-valid and other `NO_APPLIED_FORECAST` cases require no score record/hash, no scored forecasts, and unchanged weights/roster. Malformed scoring or a scoring revert must roll back the complete Hook and adapter transition, including request-key consumption and events. These requirements are implementable through the existing external scoring-module boundary and EVM revert atomicity.

### I-3 — Zero-valid already-finalized no-op and reachable gas cases: CLOSED

- The action table and writer transition requirements now specify authenticated `FINALIZED/NO_APPLIED_FORECAST` as `ALREADY_SATISFIED`: consume the request key, emit the ignored event, perform no Hook write, and create no score record/hash.
- Real-Hook integration row 6 correctly reaches this state through real `lockCohort()` and never manufactures zero-valid `ACTIVE` or `CLOSING` state. Production `EnsembleEpochController.sol:277-300,358-362` confirms immediate zero-valid finalization.
- Gas measurement is now the authenticated zero-valid adapter no-op. Actual adapter-plus-Hook `finalizeManual()` gas is required only for reachable one-valid and two-valid `CLOSING` fixtures. No unreachable zero-valid finalize call remains.

### M-1 — Conservation-oracle sensitivity mutation: CLOSED

- The mutation now changes WriterA-owned mock behavior: the malicious mock Hook performs an unexpected token/value transfer while the real conservation snapshot/assertion remains unchanged. The named test must fail, the exact benign mock must be restored, and GREEN must be rerun with before/after hashes and outputs.
- The fixed-target/caller-supplied-target mutation remains separately required. The repair therefore proves oracle sensitivity without deleting the assertion or weakening arbitrary-call coverage.

### M-2 — Open-epoch construction, arming, pause, billing, and resume: CLOSED

- Both documents require an already-open, current, non-superseded destination epoch with exact Hook, PoolId, epoch, and current/stored config-hash validation before RC construction. The only normal order is validate, deploy RC with constructor subscription, deploy adapter, then `setCallback(adapter)`. No future-epoch alternative or `startPaused` interface remains.
- Operational `armed` is correctly the conjunction `callback == adapter && subscribed`. An unset callback does not pause the constructor-created subscription, and construction-to-pause Cron billing is expressly disclosed for an unavoidable deferral.
- Immediate owner pause, exact six-field unsubscribe/resubscribe, debt coverage, nonzero remaining budget, and complete fresh destination validation on resume are consistent. The documents correctly identify destination validation as an operational gate because the Lasna RC cannot read destination state.

## Reconfirmed design properties and required handoff answers

| # | Answer | Basis |
|---|---|---|
| 1 | **Yes** | `EnsembleHook.requestClose()` at `:271-278` and `finalizeManual()` at `:192-204` are public and have no owner/router check. Controller `_requestClose()` and `_finalizeManual()` preserve phase, observation, and time gates. No production change is needed. |
| 2 | **Yes, within the stated boundary** | The factual Omni ABI, struct order, constants, selectors, and error shapes can be independently declared under `0.8.26`. Controller/payment logic must be separately authored; no `UNLICENSED` Omni implementation bodies or expressive comments may be copied, and no `^0.8.29` import/profile is an implicit fallback. |
| 3 | **Yes** | The request key binds RC, cron chain/emitter/topic/block/transaction/log identity, destination, adapter, Hook, PoolId, epoch, and config. Proxy authentication is separate and mandatory. Action is safely phase-derived rather than caller-selected. |
| 4 | **No invalid transition by design** | Early and non-actionable calls do not consume keys; applied and already-finalized calls do; Hook phase/time checks, postconditions, and revert atomicity cover duplicates, delay, reorder, reorgs, and manual races. Executable WriterA tests remain pending. |
| 5 | **No added authority** | The adapter has no owner, arbitrary target/data/value, token/Router/Vault/PoolManager, allocation/removal, forecast/mark/score/weight input, or owner/time bypass. Valid finalization performs only the existing production scoring writes. |
| 6 | **Yes** | `600000` and old cost figures remain planning inputs requiring measured gas, proxy overhead, fresh fees, and budgets. Zero-valid gas is only the authenticated already-finalized no-op. |
| 7 | **Yes** | Both retained official Uniswap capture hashes match the search record and contain zero `5318007`/case-insensitive Lasna occurrences. The bounded absence blocks direct Lasna LP deployment only, not Lasna RC automation to a canonical-v4 destination. |
| 8 | **Yes for the design/writer interface** | WriterA/WriterB paths are disjoint; the seventh CLI command, schema, verdicts, aggregate expectations, separate relations, and G1M gate are executable as specified. Current monitor candidate acceptance separately remains FAIL/blocked. |
| 9 | **Yes** | XChainWatcher, conditional-transaction, XIR, and Count of Monte Crypto citations map to concrete falsifying relations/tests without becoming protocol-security guarantees. Bridge accounting remains `NOT_APPLICABLE`; local inventory conservation is tested directly. |
| 10 | **Yes** | The evidence model distinguishes cron observation, Reactive execution, callback request, decode, destination receipt, canonical finality, and local application, with supplemental runtime/Hook/scoring/inventory evidence. |
| 11 | **Yes** | Locked identity is separated from exact one-/two-valid scoring writes, zero-valid/no-applied score absence, and full malformed-scoring/adapter rollback. |
| 12 | **Yes** | The malicious behavior mutation must fail the unchanged conservation oracle, then restore exact sources/mocks and rerun GREEN; arbitrary-target coverage is retained. |
| 13 | **Yes** | Open-epoch validation precedes constructor subscription, armed requires callback plus subscription, future-epoch deployment is prohibited, and deferral/resume billing and validation are consistent without `startPaused`. |

## Verification notes

- Recomputed both delegated 02 document SHA-256 values and the prior review SHA-256; all match the assigned values.
- Independently recomputed the callback selector as **`0xeecbeb07`**, matching the design, writer constant, and retained plan.
- Inspected production Hook/controller/types/scoring and existing scoring/lifecycle tests. Production file hashes remain `EnsembleHook.sol` `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc` and `EnsembleEpochController.sol` `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de`.
- Inspected the pinned Omni captures at commit `3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8`, retained Reactive documentation, official Uniswap captures/search record, candidate monitor CLI/schema/report, candidate manifest, and current monitor specification review 02.
- No live MCP/RPC, web retrieval, Git, Forge/Anvil, wallet/Keychain, signing, funding, broadcast, publication, or submission action occurred. No design, production, test, monitor, manifest, or deployment file was edited. This report is the only created file.

## Next gate

WriterA may begin the prescribed RED-GREEN-REFACTOR sequence only within its assigned new paths and the accepted minimal-ABI/legal boundary. This PASS does not accept any Solidity implementation, monitor candidate, deployment, or live evidence. Monitor repair must resolve its current review findings and obtain a fresh passing specification review before G1M/A16M can pass or any live monitor aggregate can support G5/G6.
