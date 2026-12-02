---
document: hook-10-reactive-integration-independent-design-review
verdict: FAIL
reviewed_design: verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md
reviewed_design_sha256: 8296ad8044558e06d6eb09f05e2264717d5dcab6faa19c29b71f6c4d6e21f3ee
reviewed_writer_contract: docs/agents/REACTIVE-IMPLEMENTATION.md
reviewed_writer_contract_sha256: d1fc608c8823aaf6324b6e438c1522ff4096d881d65178fd011cda87ea7dede1
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
solidity_writer_a: BLOCKED
---

# HOOK-10 Reactive integration independent design review

## Verdict

**FAIL: 0 CRITICAL, 3 IMPORTANT, 2 MINOR findings. Solidity WriterA may not start.**

The selected keeper seam is sound in principle: the actual Hook exposes public, phase/time-gated `requestClose()` and `finalizeManual()`; the proposed two-sided Omni authentication and immutable lane domain are sufficient; and the adapter need not hold owner, fund-moving, scoring-input, inventory, or arbitrary-call authority. The minimal Omni ABI is technically implementable under Solidity `0.8.26`, and the bounded Lasna v4 absence finding does not block Lasna-originated automation to a canonical-v4 destination.

The packet nevertheless contains three executable-evidence contradictions and two smaller specification defects. In particular, it omits the repaired monitor's required `decode-callback` component from the frozen WriterA/WriterB interface, requires unchanged policy identity even though real finalization writes `predictorScoreSetHash`, and requires a zero-valid `finalizeManual()` path that the production lifecycle cannot reach. Repair both documents and obtain a fresh passing design review before WriterA begins TDD.

## Findings

### I-1: The frozen monitor interface omits required `decode-callback` evidence and a repaired-monitor review gate

**Locations:** `docs/agents/REACTIVE-IMPLEMENTATION.md:379-461,563-588,590-641`; `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md:398-417,432-443`; `verification/HOOK-10-MONITOR-SPEC-REVIEW.md:97-103`.

The writer contract requires MCP `decode_callback` in §9 and callback decode in testnet gate 6, but its exact CLI sequence and aggregate report contain only six components: network, subscriptions, health, origin trace, Reactive trace, and destination. It supplies no `decode-callback` command, normalized schema, or decode result input. The component schema table likewise omits it. A WriterA following the exact commands can therefore satisfy the written command sequence while omitting evidence that another section says is mandatory.

This is not a reason to edit the monitor in this review. The repair agent has already introduced the intended read-only interface in `tools/reactive/cli.py:50-58,158-167` and `tools/reactive/monitor.py:576-712`: `decode-callback` accepts exactly one of `--reactive-tx` or `--payload`, plus destination chain, recipient, gas limit, RC, and optional function signature. The repair also adds aggregate expectations for callback recipient and request key. The design packet has not absorbed that interface. The existing monitor manifest is also stale relative to the repair and the prior independent monitor review is a **FAIL**, so synthetic regressions alone must not promote the repaired monitor to accepted live evidence.

**Required repair:**

1. Add the seventh component to the exact Ethereum command sequence, for example:

   ```bash
   python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT decode-callback \
     --reactive-tx REACTIVE_TX_HASH \
     --destination-chain-id 11155111 \
     --recipient ADAPTER_ADDRESS \
     --gas-limit 600000 \
     --rc RC_ADDRESS \
     --function-signature 'keepEpoch(address,address,uint64,bytes32,bytes32)'
   ```

   Permit `--payload RAW_PAYLOAD` as the pre-deployment/static alternative, exactly one source per invocation. Require the canonical function signature for this keeper rather than leaving it optional in the acceptance procedure.

2. Add the decode run's `result.json` to `report --input`, and freeze the repaired aggregate inputs `--expected-callback-recipient ADAPTER_ADDRESS` and `--expected-request-key REQUEST_KEY`. Use a separate relation/report for each close or finalize callback when their request keys differ.

3. Freeze the repaired normalized decode schema and verdict rules. At minimum bind `diagnostic_verdict`, first-address-slot validity, gas validity, recipient code, callback-sender/RC match, destination debt/debt-clear, and decoded destination/recipient/RC/gas identity back to the requested values. Unknown required fields remain `UNAVAILABLE`; false or mismatched fields are not acceptance.

4. Replace the stale “54 tests/current manifest” handoff with the repaired monitor's exact file hashes and fresh executed test count when the repair agent finishes. Add an explicit fresh independent monitor specification-review acceptance gate before any live aggregate can support G5/G6. WriterA and the monitor repair can remain file-disjoint; testnet acceptance remains blocked until that gate passes.

### I-2: “Unchanged policy identity” contradicts the real finalization scoring transition

**Locations:** `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md:286-299`; `docs/agents/REACTIVE-IMPLEMENTATION.md:498-511`; `protocol/src/EnsembleHook.sol:206-268`; `protocol/test/integration/ScoringLifecycle.t.sol:115-153`.

Design invariant 10 says keeper calls do not change “policy,” and real-Hook integration row 9 requires an unchanged “grid/config/policy identity” snapshot around every call. That is false for successful one-/two-valid `finalizeManual()` execution. The existing production scoring path deliberately writes:

- `_policies[epoch].predictorScoreSetHash = scoreSetHash` (`EnsembleHook.sol:265`);
- persistent `_weights` and the next-epoch `_rosterHash` (`:266-267`);
- curator/epoch score records and forecast `scored` flags (`:229-264`).

The existing scoring tests explicitly expect `getPolicy(1).predictorScoreSetHash` to change while `getPolicyDigest(1)` and `_state.policyDigest` remain locked. An adapter test that asserts the entire `PolicyRecord` or current roster/weights are unchanged will either fail on correct production behavior or tempt an improper production edit.

**Required repair:** split immutable inventory/policy identity from expected finalization mutations in both documents and the test oracle.

- Require unchanged `_state.policyDigest`, `getPolicyDigest(epoch)`, aggregate vector, policy grid/roster/allocation hashes and reason, `_state.rosterHash`, grid/config, active-position-set/allocation hashes, position liquidity, token balances, and Vault supply.
- For one-/two-valid finalization, assert the exact expected `predictorScoreSetHash`, curator/epoch score records, forecast scored flags, persistent weights, and next-epoch roster hash against the existing production scoring oracle. These are existing `finalizeManual()` effects, not adapter-supplied scoring authority.
- For zero-valid/no-applied finalization, assert no score records or score-set hash are created.
- For malformed scoring/revert cases, assert the entire Hook and adapter transition rolls back, including consumption and applied events.

Revise design invariant 10 to name the locked policy digest/fields rather than claiming that all policy state is unchanged.

### I-3: Zero-valid `finalizeManual()` gas and integration requirements are unreachable

**Locations:** `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md:363-370`; `docs/agents/REACTIVE-IMPLEMENTATION.md:498-511`; `protocol/src/EnsembleEpochController.sol:277-300,358-362`.

The packet requires “adapter plus real Hook `finalizeManual()` gas for zero/one/two-valid cohort fixtures” and real-Hook zero-/one-/two-valid finalization behavior. A zero-valid cohort cannot reach `ACTIVE` or `CLOSING`: `lockCohort()` immediately calls `_finalizeNoAppliedForecast()` and sets `FINALIZED` with `NO_APPLIED_FORECAST`. Consequently there is no zero-valid `CLOSING -> FINALIZED` `finalizeManual()` call to measure. The adapter's correct behavior for that state is `ALREADY_SATISFIED`, with no Hook write.

**Required repair:**

- Change the zero-valid gas case to an authenticated `FINALIZED/NO_APPLIED_FORECAST` adapter no-op measurement, asserting `ALREADY_SATISFIED`, consumption of that request key, no Hook write, no score record, and unchanged inventory.
- Retain actual adapter-plus-Hook `finalizeManual()` gas measurements for reachable one-valid and two-valid `CLOSING` fixtures.
- In real-Hook integration row 6, explicitly distinguish zero-valid already-finalized behavior from one-/two-valid manual finalization. Do not weaken the production zero-valid lifecycle or manufacture an unreachable state merely to satisfy the row.

### M-1: The inventory mutation row disables the oracle instead of proving sensitivity

**Location:** `docs/agents/REACTIVE-IMPLEMENTATION.md:534-553`.

The last mutation is “Skip inventory snapshot assertion,” with the expected result “Malicious mock transfers value without detection.” Removing the assertion removes detection by construction; it cannot produce the required named failing test and proves nothing about the surviving oracle. This makes the stated mutation-acceptance procedure impossible to follow literally.

**Required repair:** keep the conservation assertions intact and mutate the behavior instead. For example, make the WriterA-owned malicious mock Hook perform an unexpected token/value transfer during a callback and require the real conservation test to fail; restore the mock and rerun GREEN with hashes and output. Label this a fixture/oracle sensitivity control, not deletion of the assertion. Retain the separate fixed-target production mutation for arbitrary-call coverage.

### M-2: Constructor subscription and the future-epoch “keep paused” arm rule need one consistent procedure

**Locations:** `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md:158-176`; `docs/agents/REACTIVE-IMPLEMENTATION.md:219-243`.

The RC must subscribe in its constructor, while the arm rule says that if the target epoch does not already exist the RC should “keep paused while the callback is unset.” A newly constructed RC is subscribed, not paused. Calling `pause()` later can stop future ticks, but does not make the construction-to-pause interval paused; Cron ticks are billed even while the callback is unset and `react()` returns. This is a fee/procedure ambiguity, not an authorization bypass.

**Required repair:** the smallest no-interface-change fix is to prohibit RC deployment until the destination epoch is already open and independently validated, then deploy RC, deploy adapter, and arm with `setCallback`. Delete the future-epoch alternative. If any step must be deferred, require an immediate owner `pause()` and disclose that construction-to-pause billing remains possible; `resume()` repeats fresh destination validation. Define operational “armed” as both callback configured and subscription active. A constructor `startPaused` alternative would change the frozen interface and require another design review.

## Verified design properties

### Production seam and authority

- `EnsembleHook.requestClose()` is external with no owner/router check (`protocol/src/EnsembleHook.sol:271-278`). It flushes only at/after observation end and delegates to `_requestClose()`, which requires `ACTIVE`, initialized observation, and `block.timestamp >= observationEndsAt` (`EnsembleEpochController.sol:206-211`).
- `EnsembleHook.finalizeManual()` is also external with no owner/router check (`EnsembleHook.sol:192-204`). `_finalizeManual()` requires `CLOSING`, initialized observation, and end plus `callbackGracePeriod` (`EnsembleEpochController.sol:193-200`). The Hook separately rejects an incomplete cursor.
- Epochs start at one and the opening config hash binds chain, Hook, PoolId, epoch, generation, opening tick, grid, roster, and complete config (`EnsembleEpochController.sol:104-169`). The adapter's epoch plus current/stored config-hash checks therefore bind generation-compatible state without a production change.
- The adapter exposes no owner, arbitrary target/data/value, token, Router, Vault, PoolManager, forecast, mark, score, weight, allocation, or removal input. Finalization invokes the existing scoring path, but the RC/caller supplies none of its inputs and cannot choose its result.

### Omni ABI, authentication, and replay domain

- The retained `IReactive.LogRecord` field order matches `OmniLogRecord`; the retained system callback configuration and typed `requestCallbackV_1_0` match the minimal declarations. The callback sender is the injected RC address, not a separate legacy RVM identity.
- Independent local Keccak computation confirmed `keepEpoch(address,address,uint64,bytes32,bytes32)` selector **`0xeecbeb07`**, matching the retained plan and writer constants.
- Exact proxy `msg.sender` authentication plus exact injected RC authentication is the correct Omni boundary. The immutable destination/Hook/PoolId/epoch/config domain, current-state reads, consumed keys, and phase-derived action prevent caller-selected cross-lane substitution and repeated transitions.
- The request key binds the RC, exact cron chain/emitter/topic/block/transaction/log identity, destination chain, adapter, Hook, PoolId, epoch, and config. Omitting an explicit action is safe because the adapter derives the only permitted action from authenticated current phase; no action is caller-selected. The proxy is separately authenticated by the adapter rather than merely hashed into an unverified key.
- Early, duplicate, delayed, reordered, destination-reorged, and manual-racing callbacks cannot bypass the Hook's own phase/time checks. Failed Hook calls/postconditions roll back consumption. The design correctly does not claim exactly-once or atomic delivery.

### Compiler/legal boundary

The standalone `0.8.26` path is technically acceptable and avoids importing the retained `^0.8.29` implementation. It is legally acceptable only under the packet's rights-independent, separately authored boundary: mirror the factual ABI, constants, struct layout, selectors, and error shapes, but independently write the small controller/payment logic and do not copy Omni implementation bodies or expressive comments from the `UNLICENSED` source. Any blind template/library import or copied implementation requires a stop and separate legal review; an isolated `0.8.29` profile is not an implicit fallback.

### Network, cost, and evidence boundaries

- The two retained official Uniswap capture hashes match `lasna-v4-search.json`. Both contain zero `5318007`/case-insensitive Lasna occurrences and do list the Ethereum, Unichain, and Base PoolManagers used in the design. The conclusion is correctly bounded: no official canonical Lasna v4 PoolManager was found in those listings; this blocks direct LP deployment there, not an RC calling another chain.
- `600000` is consistently treated as a requested gas limit requiring real close/finalize/no-op/react measurements and fresh proxy-overhead reads, not as a proven fit. The old REACT and destination-native figures are labelled planning estimates. Operational budgeting must use Lasna lREACT and each destination's native token, with fresh measured inputs.
- The evidence model properly separates cron observation, Reactive execution, callback request, destination receipt, destination finality, and local application. Research citations are used as test-design motivation, not protocol guarantees. WriterA/WriterB ownership is path-disjoint, subject to repairing I-1's interface and acceptance drift.

## Required answers from the writer handoff

| # | Answer | Basis |
|---|---|---|
| 1 | **Yes** | Both actual write functions are public and preserve phase/time/observation gates; no production change is needed. |
| 2 | **Yes, conditionally** | Minimal factual ABI plus independently authored logic is acceptable; no Omni implementation copying/import is permitted. |
| 3 | **Yes** | Cron, RC, destination, adapter, Hook, PoolId, epoch, and config identity are bound; action is phase-derived. |
| 4 | **Yes, by design** | Phase/time/post-state checks and rollback cover early, duplicate, delayed, reordered, reorged, and manual races; executable tests remain pending. |
| 5 | **Yes** | No such authority is exposed. Existing finalization scoring effects must be asserted as described in I-2, not denied. |
| 6 | **Yes** | Gas and cost values are planning inputs with explicit measurement/fresh-fee gates. |
| 7 | **Yes** | The bounded absence finding blocks only direct Lasna LP deployment. |
| 8 | **Not yet** | Paths are disjoint, but I-1 must absorb `decode-callback` and repaired-monitor acceptance into the frozen interface. |
| 9 | **Yes** | Each paper maps to falsifying relations without becoming a security guarantee; M-1 separately repairs the mutation oracle. |
| 10 | **Not yet** | The state/evidence model is appropriate, but I-1 through I-3 must be repaired for the specified evidence and tests to be executable. |

## Review execution boundary

- Recomputed both delegated document SHA-256 values; they exactly match the assigned hashes. Production files inspected were `EnsembleHook.sol` SHA-256 `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc` and `EnsembleEpochController.sol` SHA-256 `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de`.
- Used the actual production interfaces/types/tests, retained plan/template/network/cost/docs, pinned Omni captures, HOOK-8/HOOK-9, monitor review and repair interface, and all four retained research-paper captures. No live MCP/RPC, Forge/Anvil, Git, wallet/Keychain, signing, broadcast, publication, or submission action occurred.
- No design, production, test, monitor, manifest, or deployment file was edited. This report is the only created file. No implementation or live deployment claim is made.
