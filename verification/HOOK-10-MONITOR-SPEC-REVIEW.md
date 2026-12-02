---
document: hook-10-monitor-independent-specification-review
verdict: FAIL
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST.json
reviewed_manifest_sha256: 99f1745b6f92ba540b6ca4305750401d5efab5d832aeff6872aec69060d2510f
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
---

# HOOK-10 Reactive monitor independent specification review

## Verdict

**FAIL: 1 CRITICAL, 8 IMPORTANT, 1 MINOR finding.**

The 14 declared file hashes match, compilation succeeds, all 54 retained tests pass, and two independent synthetic six-component runs plus aggregate reports are byte-identical. Those checks do not close the findings below. In particular, the aggregate CLI can emit `mode=live, verdict=OK` when every component has an empty evidence array, and it can suppress a component-level `FAIL` finding.

No candidate source, configuration, test, manifest, Git state, deployment, wallet, or external service was changed or called. All command probes used explicit local synthetic fixtures. No MCP or RPC network call, Forge/Anvil command, signing, broadcast, publication, or submission occurred.

## Findings

### C-1: Evidence-free inputs produce a live `OK` aggregate

**Requirement:** `tools/reactive/README.md:59` says `report` rejects missing evidence. The monitor must never convert absent evidence into deployment success.

**Cause:** `report.py:79-100` accepts an empty evidence list; `validate_component()` at `report.py:246-262` imposes no per-component evidence minimum or kind/transport requirement. `build_report()` at `report.py:433-435` trusts each supplied component verdict. `load_component()` also does not authenticate the component against its adjacent `manifest.json`.

**Exact reproduction:** run the synthetic probe harness named below. Its `missing_evidence` probe takes the six healthy generated components, sets `evidence=[]` and `mode="live"` in each, and supplies them to the public `report` command.

**Observed:** exit `0`; aggregate `mode="live"`; aggregate `verdict="OK"`; all six `component_evidence_counts` are `0`.

**Expected:** invalid evidence (exit `2`) or explicit `UNAVAILABLE`; never live `OK`. Require the expected raw evidence and transport for each component, authenticate the adjacent output manifest, and derive component verdicts from validated content rather than trusting the asserted verdict.

### I-1: A component `FAIL` finding is suppressed by an asserted component `OK`

**Cause:** component validation checks finding shapes but never checks that `component["verdict"]` is the worst finding verdict (`report.py:103-111,246-262`). Aggregate severity uses only asserted component verdicts and new relation findings (`report.py:433-435`), not the findings nested inside components.

**Exact reproduction:** probe `inconsistent_verdict` retains all six valid raw-evidence chains, adds `{"code":"INJECTED_FAIL","verdict":"FAIL","message":"synthetic negative control"}` to the network component, and leaves that component's asserted verdict as `OK`.

**Observed:** report exit `0` and `verdict="OK"`; the embedded network component contains a `FAIL` finding while its asserted verdict remains `OK`.

**Expected:** reject the inconsistent component or aggregate `FAIL`. This is independent of C-1: all referenced raw files remain present and hash-correct.

### I-2: Ordinary unavailable traces crash `report` instead of returning `UNAVAILABLE`

**Cause:** partial unavailable `trace-origin` and `trace-reactive` objects are explicitly accepted by `_PARTIAL_DATA` (`report.py:54-60,131-139`). When all three relation component kinds exist, `build_report()` nevertheless dereferences full-only fields such as `reactive_data["origin"]` (`report.py:340-346`). `cli.py:157-158` does not catch the resulting `KeyError`.

**Exact reproduction:** probe `unavailable_aggregate` removes only `trace_origin_event` and `trace_reactive_tx` from the synthetic fixture, then runs all six component commands and aggregates their actual `result.json` files.

**Observed:** network, subscriptions, health, and destination return `0/OK`; both trace commands correctly return `3/UNAVAILABLE`; `report` exits `1`, prints no canonical JSON, and ends stderr with `KeyError: 'origin'`.

**Expected:** a canonical aggregate `UNAVAILABLE` result with exit `3`, preserving both trace failures and the independent destination result. Relation evaluation must be gated on complete usable data, not merely the presence of the three component kinds.

### I-3: Network, subscriptions, and health ignore a top-level MCP failure verdict

**Cause:** `network()` records but never evaluates `diagnostic_verdict` (`monitor.py:233-266`). `subscriptions()` and `health()` do not evaluate the response verdict at all (`monitor.py:294-343,348-413`). This differs from the trace commands, which at least inspect for `FAIL`.

**Exact reproduction:** for each of `get_network_info`, `list_subscriptions`, and `get_rc_health`, probe `diagnostic_failures` changes only the synthetic response's top-level verdict to `FAIL_SYNTHETIC`, leaving otherwise valid data unchanged, then invokes the corresponding public CLI command.

**Observed:** all three commands exit `0` with normalized `verdict="OK"`. Network preserves `diagnostic_verdict="FAIL_SYNTHETIC"` while still returning `OK`.

**Expected:** explicit `FAIL` or `UNAVAILABLE`, never `OK`, for a diagnostic-reported failure. Add equivalent negative controls for every MCP-backed component.

### I-4: `trace-origin` returns `OK` for an explicitly failed callback

**Cause:** `trace_origin()` normalizes callback statuses but its findings at `monitor.py:495-506` never inspect them. `trace_reactive()` does recognize `failed`, `reverted`, and `failure` at `monitor.py:445-448`, so the two public trace commands apply inconsistent oracles.

**Exact reproduction:** probe `origin_failed_callback` changes the origin trace's recorded callback status from `success` to `failed`, retains a Reactive transaction and finalized source evidence, and runs `trace-origin`.

**Observed:** exit `0`, `verdict="OK"`, no findings, and normalized `callback_status="failed"`.

**Expected:** `CALLBACK_FAILED` with `FAIL`, matching the existing Reactive-trace rule. Unknown or pending statuses must remain non-OK as well.

### I-5: RC identity is not bound across subscriptions, health, origin, and callback evidence

**Cause:** `build_report()` chooses `expected_rc` from the origin trace, falling back only to subscriptions (`report.py:384-386`). It never requires the origin RC, subscription RC, and health RC to agree. Health's RC is otherwise unused in relation checks.

**Exact reproduction:** two probes retain valid raw evidence:

- `cross_component_rc_mismatch`: change only `health.data.rc` from the configured RC to `0x00000000000000000000000000000000000000bb`.
- `origin_rc_mismatch`: change the origin trace RC and both observed callback senders to that other address while subscriptions and health retain the original RC.

**Observed:** both aggregates exit `0`, return `verdict="OK"`, and have no findings.

**Expected:** a cross-component RC mismatch must be `FAIL`; an unavailable expected RC must not silently disable sender authentication.

### I-6: Callback destination/request identity can be absent while XIR identity reports `OK`

**Cause:** `_validate_callback()` explicitly permits null `recipient` and `request_key` (`report.py:114-128`). Relation checks at `report.py:392-406` check sender, proxy, chain, and transaction hash but never require recipient or request-key identity. There is no CLI input for the reviewed destination recipient or expected request-key rule.

**Exact reproduction:** probe `missing_callback_identity` sets `recipient=None` and `request_key=None` in both traces' otherwise healthy callback records, retaining valid raw evidence.

**Observed:** aggregate exit `0`, `verdict="OK"`, no findings, and `xir-domain-delivery-identity.status="OK"`.

**Expected:** missing destination/request identity must be `UNAVAILABLE` or `FAIL`, and the XIR check must not report `OK`. A later live keeper report needs the reviewed recipient and request-key relation as explicit inputs.

### I-7: Required post-deployment `decode_callback` verification is absent

**Requirement:** `docs/agents/REACTIVE-MCP.md:155-161` requires `trace_reactive_tx` **and** `decode_callback` after deployment. The captured schema at `verification/reactive-mcp/tools-schema.json:333-385` defines checks for the first address slot, gas, recipient code, callback-sender/RC match, and destination debt.

**Observed:** `python3 -m tools.reactive --help` exposes only `network`, `subscriptions`, `health`, `trace-reactive`, `trace-origin`, `destination`, and `report`. No source path calls `decode_callback`; the CLI has no destination recipient, payload, function signature, or gas inputs for that check.

**Impact:** a future aggregate can report `OK` without the runbook-required callback ABI/gas/recipient/debt diagnosis. Independent receipt status does not replace those checks. Either implement the required read-only check and bind it into the aggregate, or keep live authentication explicitly unavailable until that evidence exists.

### I-8: Callback delay subtracts block numbers from unrelated chains

**Cause:** `report.py:412-419` computes `destination_block_number - origin_source_block_number` without requiring a shared chain domain or using timestamps. HOOK-8 explicitly supports distinct origin and destination chains; their block heights have no ordering or common delay units.

**Exact reproduction:** probe `cross_chain_delay` changes the matching origin identities in origin/Reactive traces to Ethereum Sepolia `11155111`, sets origin source block `1,000,000`, and retains the Unichain Sepolia destination receipt at block `100`.

**Observed:** aggregate exit `1`, `DESTINATION_PREDATES_ORIGIN`, and `delay_blocks=-999900`.

**Expected:** cross-chain delay is `UNKNOWN`/`UNAVAILABLE` unless a reviewed timestamp or chain-specific policy supplies comparable units. The current calculation can both falsely fail a valid relation and falsely accept an actually delayed callback.

### M-1: Zero `topic0` escapes the zero-topic wildcard check

**Cause:** `monitor.py:328-329` checks only `topics[1:]`. The binding Reactive documentation describes zero-topic wildcard mistakes for subscription topics generally, not only topics 1 through 3.

**Exact reproduction:** probe `zero_topic0` supplies one active subscription with zero `topic0` and `any` for topics 1 through 3, then runs `subscriptions --rc RC` without an expected filter.

**Observed:** exit `0`, `verdict="OK"`, and no findings.

**Expected:** `ZERO_TOPIC_WILDCARD`/`FAIL`, or a precisely justified exception if a zero topic0 is intentionally supported. The current rule is inconsistent across topic positions.

## Independent execution evidence

### Manifest and source hashes

Manifest SHA-256 matched the delegated value exactly:

`99f1745b6f92ba540b6ca4305750401d5efab5d832aeff6872aec69060d2510f`

All **14/14** declared files exist and match:

| File | SHA-256 |
|---|---|
| `tools/reactive/README.md` | `43ac78124d0947de753847032b9145497145b00da7832c796a949fa5167888ad` |
| `tools/reactive/__init__.py` | `802472035bbdcf2a29d8c2bbc4ee3aa368aaf3bac4986bd7cab9bd36a28b9b08` |
| `tools/reactive/__main__.py` | `935a1c1166b0c1ea35a82256345000bf2c73ded718d77773bc27a71ecce28f7d` |
| `tools/reactive/canonical.py` | `86f42acb4c343b74441bcf741ef0187d01520a7f1366645925388eb36104d395` |
| `tools/reactive/cli.py` | `412297160017b4db97fc621d10381bb101d4592f5ebc216f645f2cf68519dd22` |
| `tools/reactive/evidence.py` | `9bca14a531473887354187b6063e3ab04faa2590d4763c21e7421d1dd78c331b` |
| `tools/reactive/monitor.py` | `1ac8ac0d552cddea988735087d1b465577acc80ee1722ff861edeb71112740de` |
| `tools/reactive/report.py` | `a757cf54fff5f4eaebc35b81eed5f2c4f11f86c72d0423d333598d4f3e2e5ab9` |
| `tools/reactive/tests/test_canonical_evidence.py` | `b8095467961b7f56627fe64c5babb15bab873fce2c2f32182273a5231a53eea6` |
| `tools/reactive/tests/test_cli_report.py` | `4de66e14154cc4b6ecbc0be6053b6f0f563d2d52e26aa2df06f005d355ff7ff7` |
| `tools/reactive/tests/test_monitor.py` | `7775fa216ce7199bc5df324ccf033cd856b49d1ffac8642bcff5936b5541f31a` |
| `tools/reactive/tests/test_regressions.py` | `426df330f375bdad1d040d697e4520d702ed98f3a3d712f5c2a920c626e2644e` |
| `tools/reactive/tests/test_transport.py` | `d6311cd83e2a1f86f6cc5a297aef01609bd64effabd7a44923f1403c9e4ea236` |
| `tools/reactive/transport.py` | `ee0fbd8069eb492ad52fefe4029e25d67d8e8f7cda70bea73a7c27e6bec9f6af` |

### Compile and retained tests

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-pycache \
  /usr/local/bin/python3 -m compileall -q tools/reactive
/usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
```

- Compile: exit `0`.
- Tests: **54 run, 54 passed, 0 skipped**, exit `0`.
- The compile cache was redirected outside the repository.

### Independent deterministic CLI runs

The independent harness executed `network`, `subscriptions`, `health`, `trace-origin`, `trace-reactive`, `destination`, and aggregate `report` with fully populated synthetic MCP/RPC doubles. It repeated the complete sequence in disjoint run roots.

| Check | Run 1 | Run 2 |
|---|---|---|
| Component commands | 6, all exit `0` | 6, all exit `0` |
| Aggregate | exit `0`, synthetic `OK` | exit `0`, synthetic `OK` |
| Aggregate result SHA-256 | `ce93858e3196406cd888ff0cac921159908eb7fba896bbe7a1817916104d537b` | `ce93858e3196406cd888ff0cac921159908eb7fba896bbe7a1817916104d537b` |
| Human summary SHA-256 | `46d9f496d018e4f1ccfc00e684217ff432373ec5473e8a3e9dff69b1a3bca776` | `46d9f496d018e4f1ccfc00e684217ff432373ec5473e8a3e9dff69b1a3bca776` |

Canonical report bytes and human summaries are identical across runs. Every generated run directory was verified `0700`; every generated file was `0600`; result/summary manifest hashes matched. An injected atomic-replace failure preserved the prior `result.json` and left no temporary file.

The empty public report was independently exercised: exit `3`, `verdict="UNAVAILABLE"`, findings `RC_NOT_CONFIGURED` and `EVENT_RELATION_INPUT_MISSING`. Bridge accounting and value conservation remain `NOT_APPLICABLE`.

### Probe harness and exact replay

```bash
cd /Users/aaryanguglani/Projects/ensemble-lp
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-review-probes.py
```

- Harness SHA-256: `665aa15c1f2b835d5cd2179434a41bcb1386588394ac728261dfced912c9fbf5`
- Result JSON: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-independent-review/probe-results.json`
- Result JSON SHA-256: `96561adb0bb8407e7cceb6e3a038889fa45975834d718c6b736d064c54b5efe5`
- Each finding above names its exact probe key and mutation. The harness uses only local files and `--fixture`; it contains no live endpoint execution path.

### Schema, validation, and transport checks that passed

- Captured MCP input schemas match the implemented tool names and arguments: `get_network_info(network)`, `list_subscriptions(rc,deployer?,network)`, `get_rc_health(rc,network)`, `trace_origin_event(originChainId,txHash,logIndex,rc?,network)`, and `trace_reactive_tx(txHash,network)`.
- JSON duplicate keys, floats/non-finite numbers, malformed UTF-8, malformed addresses/hashes/integers, and noncanonical RPC quantities are rejected by the retained suite and source inspection.
- Secret-bearing/userinfo/query/fragment and non-global literal URLs are rejected without canary reflection; the CLI negative control confirms no child/network call.
- MCP uses argument arrays with `shell=False`, a reduced environment, at most three attempts, bounded timeout/backoff, and process-group kill on timeout. The descendant-cleanup test passed. JSON-RPC methods are restricted to the four declared reads.
- Raw request/response/metadata hash tampering is rejected when references exist; C-1 is the separate empty-reference bypass. MCP diagnostic and independent RPC labels are preserved in normal outputs, but C-1 requires strengthening kind/transport enforcement.
- Synthetic `OK` results are test verdicts only. No live RC, adapter, subscription, callback, destination receipt, finality, or deployment was authenticated in this review.

## Live-input boundary and residual unknowns

No live input was used, so current MCP response-variant compatibility, present Lasna/Unichain lane health, actual RPC behavior, callback ABI/runtime authorization, and destination state-transition semantics remain unverified. Existing captured network artifacts are historical diagnostics, not current proof. No EnsembleLP RC, adapter, active subscription, callback, or deployment is asserted. The empty report's `UNAVAILABLE` result is the only valid current deployment-status conclusion.
