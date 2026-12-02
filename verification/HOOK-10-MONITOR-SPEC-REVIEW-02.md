---
document: hook-10-reactive-monitor-independent-specification-review-02
verdict: FAIL
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-02.json
reviewed_manifest_sha256: afc415f334786e276202dee11f3e2f7df647edf96304f6ab149d95849bdf054b
prior_review: verification/HOOK-10-MONITOR-SPEC-REVIEW.md
prior_review_sha256: 60255251fe3451aaf2d0a11e686706efe097118e004e8e47adadaac6d1af058c
repair_receipt: verification/HOOK-10-MONITOR-REPAIR-01.md
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
quality_review_may_start: false
---

# HOOK-10 Reactive monitor independent specification review 02

## Verdict

**FAIL: 0 CRITICAL, 2 IMPORTANT, 1 MINOR finding. Quality/security review may not start for this frozen candidate.**

The manifest and prior-review hashes match their delegated values, all **15/15** declared file hashes match, compilation succeeds, and the complete test discovery run reports **79 run, 79 passed, 0 skipped**. Two independent seven-component CLI sequences and aggregate reports are byte-identical. Every prior failure probe was replayed with authenticated raw evidence; the original empty-evidence, suppressed-finding, partial-trace, diagnostic-verdict, callback-status, RC-identity, callback-identity, missing-decode, cross-chain-delay, and zero-`topic0` defects are closed.

The repair nevertheless introduces a new false-success path in `decode-callback`: either required destination-debt field can be absent while both the component and the authenticated seven-component aggregate return `OK`. Missing or incorrect callback function signatures also reach an aggregate `OK`, contrary to the frozen keeper acceptance oracle. The README still documents the obsolete six-component interface.

No candidate source, configuration, test, manifest, design document, Git state, deployment, wallet, or external service was changed or called. The only repository file written by this review is this report. All probes used explicit local synthetic fixtures. No live MCP/RPC call, Forge/Anvil command, signing, broadcast, publication, or submission occurred.

## Findings

### I-1: Missing destination-debt evidence is normalized into `OK`

**Requirement:** `docs/agents/REACTIVE-IMPLEMENTATION-02.md:469-480` freezes the decode acceptance oracle: numeric `destination_debt` must be `0` **and** `destination_debt_clear` must be `true`; unknown required debt state is `UNAVAILABLE`. False, missing, or unknown required values must not become acceptance through an asserted top-level `OK`.

**Cause:** `tools/reactive/monitor.py:656-661` derives `debt_clear = (destination_debt == 0)` when the Boolean is absent. The findings at `monitor.py:696-701` emit `DESTINATION_DEBT_UNKNOWN` only when **both** fields are absent. Consequently:

- absent `destinationDebt` plus `destinationDebtClear=true` returns `OK` with normalized `destination_debt=null`;
- absent `destinationDebtClear` plus `destinationDebt=0` is rewritten to normalized `destination_debt_clear=true` and returns `OK`.

`tools/reactive/report.py:518-524` replays the same weakened oracle, so raw-content authentication does not detect the missing evidence. The aggregate has no independent debt-field requirement.

**Exact reproduction:** run the synthetic-only harness below. Probe keys:

- `decode_callback.reactive.missing:destinationDebt` and `decode_callback.payload.missing:destinationDebt`;
- `decode_callback.reactive.missing:destinationDebtClear` and `decode_callback.payload.missing:destinationDebtClear`;
- `decode_aggregate_acceptance.missing_destinationDebt` and `.missing_destinationDebtClear`.

Each mutation starts from the otherwise healthy decode response and deletes only the named field. For both `--reactive-tx` and `--payload`, the component exits `0`, returns `verdict="OK"`, and has no findings. When either Reactive-transaction decode result replaces the healthy decode input in the authenticated seven-component report, the aggregate also exits `0`, returns `verdict="OK"`, and has no findings.

**Expected:** each missing field independently produces `UNAVAILABLE`; neither a component nor an aggregate may return `OK`. Require numeric debt exactly zero and debt-clear exactly true without deriving one required observation from the other. Add missing-field controls for both source modes and through `report`.

### I-2: Missing or wrong function signatures reach aggregate `OK`

**Requirement:** `docs/agents/REACTIVE-IMPLEMENTATION-02.md:449` requires the canonical function signature for this keeper and makes payload-only decode a static alternative. The frozen oracle at `:473` requires `function_signature == keepEpoch(address,address,uint64,bytes32,bytes32)` and classifies a wrong or missing canonical signature as invalid input. `:478-480` requires all seven authenticated inputs and forbids conversion of missing or mismatched required values into acceptance.

**Cause:** `tools/reactive/cli.py:58` makes `--function-signature` optional. `tools/reactive/monitor.py:602-605` checks only that it is bounded text; no exact or expected-signature comparison exists. `tools/reactive/report.py:683-692` binds Reactive transaction, destination, and recipient, but not function signature, and the report policy at `:784-788` contains no expected function signature.

**Exact reproduction:** harness probe keys:

- `decode_callback.reactive.missing_signature` and `decode_callback.payload.missing_signature`;
- `decode_callback.reactive.wrong_signature` and `decode_callback.payload.wrong_signature`;
- `decode_aggregate_acceptance.missing_signature` and `.wrong_signature`.

The missing-signature probes omit only `--function-signature`. The wrong-signature probes replace only its value with `wrong()`. All four component probes exit `0` with `OK` and no findings. Both corresponding Reactive-transaction seven-component aggregates exit `0` with `OK` and no findings.

**Expected:** keeper acceptance must reject a missing/wrong canonical signature, and a post-deployment aggregate must not report `OK` without binding the expected signature. Keep generic/static decoding separate if desired, but add a mandatory expected-signature input or equivalent exact keeper policy and negative aggregate tests for missing and wrong values.

### M-1: README retains the obsolete six-component procedure

**Locations:** `tools/reactive/README.md:35-46,90-96`.

The aggregate example omits the required decode result, `--expected-callback-recipient`, and `--expected-request-key`; the run section has no `decode-callback` example. Line 96 says the deterministic test executes “all six component commands,” although the repaired interface and test execute seven. A user following the README cannot obtain the healthy aggregate demonstrated by the repair receipt.

**Repair:** document the seventh command and decode input, both mandatory aggregate expectations, payload-only limitations, and the seven-component deterministic test.

## Prior-finding replay and required closures

| Prior probe / required property | Independent observed result |
|---|---|
| `missing_evidence`: all seven results emptied and relabelled `live`, with adjacent result manifests rehashed | Exit `2`, `INVALID_INPUT`: `component evidence must be nonempty`; no live `OK` |
| Adjacent manifest required | Missing manifest exits `2`: `adjacent output manifest is missing or unsafe` |
| Raw hash authentication | Modified response without reference update exits `2`: `evidence hash mismatch` |
| Successful raw-content replay | Hash-correct response `head 100 -> 101` with unchanged normalized result exits `2`: content/findings mismatch |
| `inconsistent_verdict`: nested network `FAIL`, asserted component `OK`, manifest rehashed | Exit `2`: `component verdict must equal its worst nested finding` |
| `unavailable_aggregate`: both traces unavailable, other five components healthy | Canonical exit `3`, aggregate `UNAVAILABLE`, `EVENT_RELATION_INPUT_UNAVAILABLE`; destination remains `OK`; no exception |
| Top-level MCP verdicts | All six MCP-backed commands: `FAIL_SYNTHETIC -> FAIL/exit 1`; `UNKNOWN_SYNTHETIC -> UNAVAILABLE/exit 3` |
| Origin callback `failed` | `FAIL`, exit `1`, `CALLBACK_FAILED` |
| Origin callback `pending` / `unknown` | Both `WARN`, exit `0`, `CALLBACK_DELIVERY_UNKNOWN`; neither is `OK` |
| Health RC changed to the other address using a freshly authenticated health run | Aggregate `FAIL`, exit `1`, `RC_IDENTITY_MISMATCH` |
| Origin RC and both callback senders changed consistently in raw evidence | Aggregate `FAIL`, exit `1`, `RC_IDENTITY_MISMATCH` and `CALLBACK_SENDER_MISMATCH` |
| Decode RC changed consistently in raw evidence | Aggregate `FAIL`, `RC_IDENTITY_MISMATCH` |
| Missing callback recipient and request key in both raw traces | Aggregate `UNAVAILABLE`; recipient/request-key unknown findings; XIR status `UNAVAILABLE` |
| Missing request key alone | Aggregate and XIR `UNAVAILABLE` |
| Missing reviewed recipient/key expectations | Aggregate `UNAVAILABLE` with both expectation-missing findings |
| Decode omitted from otherwise healthy inputs | Aggregate `UNAVAILABLE`, `COMPONENT_MISSING` |
| Payload-only decode in post-deployment aggregate | Aggregate `UNAVAILABLE`, `DECODE_REACTIVE_TX_UNKNOWN` |
| Decode Reactive transaction, destination, recipient, or RC differs from the other authenticated components | Aggregate `FAIL` with the corresponding relation/RC finding |
| Cross-chain origin `11155111`, source block `1,000,000`, destination `1301` block `100` | Aggregate `UNAVAILABLE`, `CALLBACK_DELAY_UNKNOWN`, `delay_blocks=null`; no subtraction or `DESTINATION_PREDATES_ORIGIN` |
| Zero `topic0` | `FAIL`, exit `1`, `ZERO_TOPIC_WILDCARD` |
| Empty public report | Exit `3`, `UNAVAILABLE`, `RC_NOT_CONFIGURED` and `EVENT_RELATION_INPUT_MISSING` |

The two debt-field omissions and two signature cases in the findings are exceptions to the otherwise successful decode negative controls.

## New `decode-callback` execution matrix

The captured input schema at `verification/reactive-mcp/tools-schema.json:333-385` permits exactly the implemented argument names and bounds: mutually exclusive Reactive hash/raw payload, destination chain, recipient, gas, RC, optional function signature, and Lasna network. The CLI supplies all reviewed fields and rejects zero/both input sources through its required mutually exclusive group.

Both `--reactive-tx` and `--payload` were exercised independently:

- Healthy baseline: `OK`, exit `0` for each source mode.
- False `firstAddressSlotValid`, `gasValid`, `recipientHasCode`, `callbackSenderMatchesRc`, and `destinationDebtClear`: each `FAIL`, exit `1`, with its specified finding in both modes.
- Missing first-address, gas, recipient-code, and sender-match fields: each `UNAVAILABLE`, exit `3`, in both modes.
- Decoded destination chain, recipient, RC, and gas mismatches: each `FAIL`, exit `1`, with its specified mismatch finding in both modes.
- Missing `destinationDebt` or `destinationDebtClear`: **incorrectly `OK` in both modes**, as detailed in I-1.
- Missing/wrong function signature: **incorrectly `OK` in both modes and in the post-deployment aggregate**, as detailed in I-2.

No captured live `decode_callback` output exists in the reviewed evidence. Compatibility of the implementation's expected `OK_DECODE` token and response aliases with a real server remains unverified; no live call was made to resolve it.

## Independent execution evidence

### Manifest and source hashes

Delegated manifest SHA-256 matched exactly:

`afc415f334786e276202dee11f3e2f7df647edf96304f6ab149d95849bdf054b`

Delegated prior FAIL review SHA-256 matched exactly:

`60255251fe3451aaf2d0a11e686706efe097118e004e8e47adadaac6d1af058c`

All **15/15** declared files exist and match, both before and after probing:

| File | SHA-256 |
|---|---|
| `tools/reactive/README.md` | `43ac78124d0947de753847032b9145497145b00da7832c796a949fa5167888ad` |
| `tools/reactive/__init__.py` | `802472035bbdcf2a29d8c2bbc4ee3aa368aaf3bac4986bd7cab9bd36a28b9b08` |
| `tools/reactive/__main__.py` | `935a1c1166b0c1ea35a82256345000bf2c73ded718d77773bc27a71ecce28f7d` |
| `tools/reactive/canonical.py` | `86f42acb4c343b74441bcf741ef0187d01520a7f1366645925388eb36104d395` |
| `tools/reactive/cli.py` | `1d3e08111df3d0aea86b9a8e623b8fa3dbb96825bce54fc08699f29e4871395e` |
| `tools/reactive/evidence.py` | `9bca14a531473887354187b6063e3ab04faa2590d4763c21e7421d1dd78c331b` |
| `tools/reactive/monitor.py` | `8cb94396b9abf30e0f198349ad104e5a48eecfabb74dbcfdcfddf1861c42398f` |
| `tools/reactive/report.py` | `a66ceab16d20a63ed0fd71019aa86df36ef0ce334c91be41ac20b94cfaa40fd0` |
| `tools/reactive/tests/test_canonical_evidence.py` | `b8095467961b7f56627fe64c5babb15bab873fce2c2f32182273a5231a53eea6` |
| `tools/reactive/tests/test_cli_report.py` | `11944356a604c8f09b30ea3bdafc0b7f8554c18cb0b200ef96aa733eb9f521ce` |
| `tools/reactive/tests/test_monitor.py` | `7775fa216ce7199bc5df324ccf033cd856b49d1ffac8642bcff5936b5541f31a` |
| `tools/reactive/tests/test_monitor_repair.py` | `70321c8d45121d7b4e8b8f7f2eb472f029f3478a586729ac21e4eddb0944b9ca` |
| `tools/reactive/tests/test_regressions.py` | `6f14aa737bab1291cee4f9a78927669753b729c7021e4c512925753f6c853480` |
| `tools/reactive/tests/test_transport.py` | `d6311cd83e2a1f86f6cc5a297aef01609bd64effabd7a44923f1403c9e4ea236` |
| `tools/reactive/transport.py` | `ee0fbd8069eb492ad52fefe4029e25d67d8e8f7cda70bea73a7c27e6bec9f6af` |

### Compile and complete tests

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-review02-pycache \
  /usr/local/bin/python3 -m compileall -q tools/reactive
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
```

- Compile: exit `0`; cache redirected outside the repository.
- Tests: **79 run, 79 passed, 0 skipped**, exit `0`.

### Independent deterministic seven-component CLI runs

The independent harness executed `network`, `subscriptions`, `health`, `trace-origin`, `trace-reactive`, `decode-callback`, `destination`, and aggregate `report` in two disjoint run roots. It supplied both reviewed callback expectations.

| Check | Run 1 | Run 2 |
|---|---|---|
| Component commands | 7, all exit `0` | 7, all exit `0` |
| Corresponding component bytes | Identical across runs | Identical across runs |
| Aggregate | Exit `0`, synthetic `OK` | Exit `0`, synthetic `OK` |
| Aggregate result SHA-256 | `f34c4d368b8729416440bfebe4eba98d5fa26e8ba6d97a13d8eb85d622d3c923` | `f34c4d368b8729416440bfebe4eba98d5fa26e8ba6d97a13d8eb85d622d3c923` |
| Human summary SHA-256 | `b80451905de9f59d07438b58ec11e4d5432668f3b9f2a15777cad6974a3d17c2` | `b80451905de9f59d07438b58ec11e4d5432668f3b9f2a15777cad6974a3d17c2` |

Every generated run directory was verified `0700`; every generated file was `0600`; result/summary manifest hashes matched. An independent injected `os.replace` failure returned `CanonicalError`, preserved the prior `result.json` byte-for-byte, and left no temporary file.

### Exact probe replay

```bash
cd /Users/aaryanguglani/Projects/ensemble-lp
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-review02-probes.py
```

- Harness SHA-256: `9fbff638f581e46b67909b20ab7cfca81122e2e5e3d0aec1d0461366dd732d3d`
- Result JSON: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-independent-review02/probe-results.json`
- Result JSON SHA-256: `595d219b7abb109843c94eed6f600110320bf41983b29e2eafa45c7b1687df54`
- Harness exit: `0`; it contains no live transport path and always supplies `--fixture` for component commands.

### Secret, process, and filesystem controls

- The secret-bearing destination URL probe exited `2` and did not reflect `secret-canary` in stdout/stderr.
- The retained transport tests passed for argument-array/`shell=False` MCP execution, reduced child environment, bounded retries/timeouts, process-group descendant cleanup, allowed read-only RPC methods, and malformed/duplicate response rejection.
- Source inspection found no private-key material. Synthetic secret strings occur only in negative tests.
- No new process or filesystem regression was observed beyond the documented findings.

## Live boundary and next decision

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, or deployment was authenticated. Live acceptance remains **UNAVAILABLE_NO_RC_OR_CALLBACK_DEPLOYED**. Synthetic `OK` results are oracle tests only.

**Quality/security review may not start for this candidate.** Repair I-1 and I-2, update the README, freeze a new manifest, rerun the complete suite and these negative controls, and obtain another fresh independent specification review before quality/security review or any live monitor acceptance.
