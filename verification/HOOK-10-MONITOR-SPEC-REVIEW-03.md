---
document: hook-10-reactive-monitor-independent-specification-review-03
verdict: PASS
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-03.json
reviewed_manifest_sha256: 84919311b06cad9146c1198f73115db12595db3dfd502d2c3d30410dab1efee5
prior_review: verification/HOOK-10-MONITOR-SPEC-REVIEW-02.md
prior_review_sha256: 30eb88ccd38dadddadfc6a536d08dd76eb40288b4d6473120e31f609f209fe42
repair_receipt: verification/HOOK-10-MONITOR-REPAIR-02.md
repair_receipt_sha256: 82b306074c4fc44818c84cf6cc061119525bb8a8bbb7828f72def6e22ea147af
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
quality_review_may_start: true
---

# HOOK-10 Reactive monitor independent specification review 03

## Verdict

**PASS: 0 CRITICAL, 0 IMPORTANT, 0 MINOR findings. Quality/security review may start for this frozen candidate.**

The delegated manifest and prior-review hashes match exactly. All **15/15** declared source/test hashes match before and after probing. Compilation succeeds, and complete test discovery reports **82 run, 82 passed, 0 skipped**. The unmodified review02 probe harness exits `0`; all earlier failure probes now fail closed as required. Two independent seven-component sequences and aggregates are byte-identical with the delegated report and summary hashes.

Repair02 closes both review02 IMPORTANT findings and its MINOR documentation finding. Additional null, simultaneous-omission, contradictory-debt, near-miss-signature, aggregate-schema, raw-request, and atomic-write controls found no new false-success path. The exact keeper-signature requirement is the specified keeper policy, not an unnecessary generic-monitor regression; payload-only static decoding remains available and remains insufficient for post-deployment authentication.

No candidate source, configuration, test, manifest, design document, Git state, deployment, wallet, or external service was changed or called. The only repository file written by this review is this report. Probe harnesses and outputs are confined to the designated scratch directory. No live MCP/RPC call, Forge/Anvil command, signing, broadcast, publication, or submission occurred.

## Repair02 requirement closure

### Independent destination-debt observations

- `tools/reactive/monitor.py:654-657` reads `destinationDebtClear` and `destinationDebt` independently. There is no assignment or inference between them.
- `monitor.py:692-699` emits `DESTINATION_DEBT_UNKNOWN` when numeric debt is absent/null and `DESTINATION_DEBT_CLEAR_UNKNOWN` when debt-clear is absent/null. Positive debt or false debt-clear independently produces `FAIL`/`DESTINATION_DEBT`.
- `tools/reactive/report.py:68-73,289-297` retains both fields in the exact component schema with independent types, and report severity includes the component's validated findings.

For each of `--reactive-tx` and `--payload`, deleting only `destinationDebt` returns exit `3`, `UNAVAILABLE`, and `DESTINATION_DEBT_UNKNOWN`; deleting only `destinationDebtClear` returns exit `3`, `UNAVAILABLE`, and `DESTINATION_DEBT_CLEAR_UNKNOWN`. The other normalized value is preserved rather than derived. Replacing the healthy decode input in the authenticated seven-component aggregate produces aggregate exit `3`/`UNAVAILABLE` in both cases.

New controls also passed in both source modes:

- Explicit null debt or debt-clear independently returns the same respective `UNAVAILABLE` result, including through the aggregate.
- Simultaneous omission returns both unknown findings and never `OK`.
- `destinationDebt=1` with `destinationDebtClear=true` returns component and aggregate `FAIL`.
- `destinationDebt=0` with `destinationDebtClear=false` returns component and aggregate `FAIL`.

### Mandatory exact function signature

The required value is exactly `keepEpoch(address,address,uint64,bytes32,bytes32)` at every required layer:

- `tools/reactive/cli.py:58` makes `--function-signature` mandatory.
- `tools/reactive/monitor.py:26,603-604` rejects every nonexact value before transport.
- `tools/reactive/report.py:285-286` enforces the exact value in a full decode component schema; removing the key violates the exact schema.
- `report.py:691-692` retains the aggregate relation check, and `report.py:784-789` emits `policy.expected_function_signature` with the exact canonical value.

Missing signatures exit `2` through CLI argument validation in both source modes. `wrong()` exits `2` with `INVALID_INPUT`. New trailing-space, case-change, and internal-space near misses are also rejected in both modes. Authenticated aggregate clones with a missing, null, or wrong normalized signature exit `2`; authenticated raw requests with the signature removed or changed likewise exit `2` during content replay even when normalized data claims the canonical value.

### README seven-component procedure

`tools/reactive/README.md:28-35` documents `decode-callback` with the exact signature. The aggregate procedure at `:43-57` includes all seven inputs, explicitly including the decode `result.json`, plus `--expected-callback-recipient` and `--expected-request-key`. `:59` documents independent debt observations and payload-only limitations, and `:104-110` correctly describes the seven-component deterministic test. A user can follow the documented procedure to obtain the healthy aggregate exercised here.

## Prior-probe replay

The review02 harness was replayed without modification. Its SHA-256 is `9fbff638f581e46b67909b20ab7cfca81122e2e5e3d0aec1d0461366dd732d3d`; its new result is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-independent-review02/probe-results.json`, SHA-256 `79173363d6890a8be87e222270c9ef971496b63240a35eec913090c3a02b51c1`, exactly matching manifest03.

| Prior probe / property | Independent observed result |
|---|---|
| Empty evidence relabelled `live`, with adjacent manifests rehashed | Exit `2`, `INVALID_INPUT`: component evidence must be nonempty |
| Adjacent manifest missing | Exit `2`: adjacent output manifest is missing or unsafe |
| Raw response hash tampering | Exit `2`: evidence hash mismatch |
| Hash-correct raw content changed without normalized replay change | Exit `2`: component content/findings mismatch |
| Nested `FAIL` finding with asserted component `OK` | Exit `2`: component verdict must equal its worst nested finding |
| Both traces unavailable, other five components healthy | Canonical exit `3`, aggregate `UNAVAILABLE`, `EVENT_RELATION_INPUT_UNAVAILABLE`; destination remains `OK`; no exception |
| All six MCP-backed commands with `FAIL_SYNTHETIC` | Component `FAIL`, exit `1` |
| All six MCP-backed commands with `UNKNOWN_SYNTHETIC` | Component `UNAVAILABLE`, exit `3` |
| Origin callback `failed` | `FAIL`, exit `1`, `CALLBACK_FAILED` |
| Origin callback `pending` or `unknown` | `WARN`, exit `0`, `CALLBACK_DELIVERY_UNKNOWN`; neither is `OK` |
| Authenticated health RC changed | Aggregate `FAIL`, `RC_IDENTITY_MISMATCH` |
| Origin RC and callback senders changed consistently | Aggregate `FAIL`, `RC_IDENTITY_MISMATCH` and `CALLBACK_SENDER_MISMATCH` |
| Decode RC changed consistently | Aggregate `FAIL`, `RC_IDENTITY_MISMATCH` |
| Callback recipient and request key absent in both traces | Aggregate and XIR `UNAVAILABLE`; recipient/request-key unknown findings |
| Request key alone absent | Aggregate and XIR `UNAVAILABLE` |
| Reviewed recipient/key expectations omitted | Aggregate `UNAVAILABLE` with both expectation-missing findings |
| Decode omitted | Aggregate `UNAVAILABLE`, `COMPONENT_MISSING` |
| Payload-only decode in post-deployment aggregate | Aggregate `UNAVAILABLE`, `DECODE_REACTIVE_TX_UNKNOWN` |
| Decode Reactive transaction, destination, recipient, or RC differs | Aggregate `FAIL` with the corresponding relation/RC finding |
| Cross-chain origin block `1,000,000`, destination block `100` | Aggregate `UNAVAILABLE`, `CALLBACK_DELAY_UNKNOWN`, `delay_blocks=null`; no subtraction or `DESTINATION_PREDATES_ORIGIN` |
| Zero `topic0` | `FAIL`, exit `1`, `ZERO_TOPIC_WILDCARD` |
| Empty public report | Exit `3`, `UNAVAILABLE`, `RC_NOT_CONFIGURED` and `EVENT_RELATION_INPUT_MISSING` |
| Secret-bearing destination URL | Exit `2`; `secret-canary` absent from stdout/stderr |
| Decode false/missing/mismatched non-debt checks | Required `FAIL` or `UNAVAILABLE` results retained in both source modes |
| Missing/wrong signature and missing debt fields | Closed as detailed above; none reaches component or aggregate `OK` |

## Independent execution evidence

### Compile and complete tests

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-independent-review03-pycache \
  /usr/local/bin/python3 -m compileall -q tools/reactive
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
```

- Compile: exit `0`; cache redirected outside the repository.
- Tests: **82 run, 82 passed, 0 skipped**, exit `0`.
- Retained transport tests cover argument-array/`shell=False` MCP execution, reduced child environment, bounded retries/timeouts, process-group cleanup, allowed read-only RPC methods, and malformed/duplicate response rejection.

### Deterministic seven-component CLI runs

The unmodified independent harness executed `network`, `subscriptions`, `health`, `trace-origin`, `trace-reactive`, `decode-callback`, `destination`, and aggregate `report` in two disjoint run roots, supplying both reviewed callback expectations.

| Check | Run 1 | Run 2 |
|---|---|---|
| Component commands | 7, all exit `0` | 7, all exit `0` |
| Corresponding component bytes | Identical across runs | Identical across runs |
| Aggregate | Exit `0`, synthetic `OK` | Exit `0`, synthetic `OK` |
| Aggregate result SHA-256 | `920bd50d8b4cbaa553fe5e2aaee7491a761a6301333c544d3efdaac50fad364b` | `920bd50d8b4cbaa553fe5e2aaee7491a761a6301333c544d3efdaac50fad364b` |
| Human summary SHA-256 | `b80451905de9f59d07438b58ec11e4d5432668f3b9f2a15777cad6974a3d17c2` | `b80451905de9f59d07438b58ec11e4d5432668f3b9f2a15777cad6974a3d17c2` |

Every generated run directory was verified `0700`; every generated file was `0600`; result/summary manifest hashes matched. The replayed injected `os.replace` failure returned `CanonicalError`, preserved the prior `result.json` byte-for-byte, and left no temporary file.

### Additional probe artifact

- Harness: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-independent-review03-new-probes.py`
- Harness SHA-256: `b91d0657e78974f154e9542dc9a2ad63ef102a9bb91e61a885c0c1263399f9f8`
- Result: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-independent-review03-new/new-probe-results.json`
- Result SHA-256: `8478e30b64706a77c3038da54008342fdbfc5020df9a6cefcb842a9f29ba26b9`
- Harness exit: `0`; all assertions passed. Component executions always use explicit local synthetic fixtures; there is no live transport path.

## Live boundary and next decision

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, or deployment was authenticated. Live acceptance remains **UNAVAILABLE_NO_RC_OR_CALLBACK_DEPLOYED**. Synthetic `OK` results are oracle tests only, and real-server response-variant compatibility remains unverified without a live capture.

**Quality/security review may start on the exact manifest03 hashes.** Any subsequent source/test change requires a new frozen manifest and fresh specification acceptance. Live monitor acceptance remains blocked until separately authorized deployed RC/callback evidence exists and passes the seven-component live procedure.
