---
document: hook-10-reactive-monitor-independent-specification-review-05
verdict: PASS
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-05.json
reviewed_manifest_sha256: a3fb405827b6e74f72c43b9d264bd9eabd1111892a968e5f41fc7ac7ac2a2340
repair_receipt: verification/HOOK-10-MONITOR-REPAIR-04.md
repair_receipt_sha256: fff818582ffecfa22eb822f59e3c04ead6d653b355aff8b7faa4fb7e8c358ece
prior_quality_review: verification/HOOK-10-MONITOR-QUALITY-REVIEW-02.md
prior_quality_review_sha256: 4b60dd2f47fe2894a9993b325b2791b9294242693870d5e6849a112af6f4f845
prior_specification_review: verification/HOOK-10-MONITOR-SPEC-REVIEW-04.md
prior_specification_review_sha256: ea1a5f62a83f28030a0c8d7365e06d1a3ef496a0acc80bfa480e72cee2e534de
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
critical_findings: 0
important_findings: 0
minor_findings: 0
quality_security_review_may_start: true
live_monitor_acceptance: UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION
---

# HOOK-10 Reactive monitor independent specification review 05

## Verdict

**PASS: 0 CRITICAL, 0 IMPORTANT, 0 MINOR findings. Fresh quality/security review may start on the exact manifest05 candidate.**

The delegated manifest SHA-256 and all **16/16** declared source, test, and README hashes match exactly before and after probing. Compilation succeeds. Complete test discovery independently reports **121 run, 121 passed, 0 failed, 0 skipped**. The unmodified inverted 16-group quality/security harness exits `0`, and both seven-component synthetic report sequences are byte-identical across two runs with the delegated hashes.

Repair04 closes both MINOR findings from quality/security review02. The impossible HTTP-200/non-JSON metadata retry cases now fail closed, valid JSON-RPC busy/limit and HTTP 429/503 retry paths still succeed, and the actual-CLI bounded-JSON cases reach the parser beneath a symlink-free temporary root with exact error messages.

No candidate source, configuration, test, manifest, design document, Git state, deployment, wallet, or external service was changed or called. The only repository file written by this review is this report. Probe outputs and bytecode caches were confined to scratch or temporary directories. No live MCP/RPC call, Forge/Anvil command, signing, broadcast, publication, or submission occurred.

## Frozen inputs and independent execution

| Check | Independent result |
|---|---|
| Manifest05 SHA-256 | `a3fb405827b6e74f72c43b9d264bd9eabd1111892a968e5f41fc7ac7ac2a2340` — exact match |
| Repair04 receipt SHA-256 | `fff818582ffecfa22eb822f59e3c04ead6d653b355aff8b7faa4fb7e8c358ece` |
| Prior quality02 SHA-256 | `4b60dd2f47fe2894a9993b325b2791b9294242693870d5e6849a112af6f4f845` |
| Prior specification04 SHA-256 | `ea1a5f62a83f28030a0c8d7365e06d1a3ef496a0acc80bfa480e72cee2e534de` — exact match to its reviewed value |
| Declared candidate files | **16/16 matched before and after probes; 0 mismatches** |
| Runtime | Python `3.12.6` |
| Compile | `compileall -q tools/reactive`, exit `0`, cache redirected to scratch |
| Complete tests | **121 run, 121 passed, 0 failed, 0 skipped**, exit `0` |
| Inverted quality/security probes | **16/16 groups passed**, exit `0`; no live network |
| Inverted probe results SHA-256 | `2a37ac243898132efffc99ecbe3d87e1b35f84b89411e03f5ddbf55d30ad26c7` — exact prior receipt match |
| Deterministic combined result SHA-256 | `7343080e3fad16e6b51c59c08a808a1590dbd82bc099a41799bc1d68ee66d5fc` — exact prior receipt match |

Commands run from `/Users/aaryanguglani/Projects/ensemble-lp`:

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-spec-review05-pycache \
  /usr/local/bin/python3 -m compileall -q tools/reactive
PYTHONDONTWRITEBYTECODE=1 \
  /usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-probes-inverted.py
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair03-deterministic.py
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review02-impossible-retry.py
```

The inverted harness SHA-256 is `0bbc2c007e1175e30de024775ef3b0b2888eb16484d8f4b0d712ec3de35f9a3c`, matching repair03/spec04/quality02. Additional inline local-only probes exercised actual CLI parser failures and valid JSON-RPC busy/limit transport plus aggregate replay. The review03 debt/signature/schema/raw-request/atomic harness was also replayed with one in-memory compatibility adaptation: it supplies the origin/proxy policy made mandatory by repair03. All of its assertions passed; its new result SHA-256 is `e5aa437dd36c774d6ead50fbe617706c251a1bfc178ccc3d054428af7d5a3816`.

## Repair04 scope

Manifest04 and manifest05 declare the same 16 paths. Exactly two file hashes changed:

- `tools/reactive/transport.py`
- `tools/reactive/tests/test_monitor_repair03.py`

The other **14/14** files are byte-identical to the accepted specification04 candidate. A diff against the exact hash-matched review02 scratch snapshot shows only the intended RPC metadata guard, the symlink-free actual-CLI fixture root and exact parser-message assertions, and the new direct/aggregate impossible-metadata regression. No production monitor, report, CLI, canonical JSON, evidence, or README behavior was otherwise changed.

## Prior MINOR finding closure

### M-1 — Impossible RPC metadata retry states fail closed

`tools/reactive/transport.py:280-305` now rejects metadata `error_code=SERVER_BUSY` and `error_code=RPC_LIMIT_REACHED` with `RPC_METADATA` before any retry return. JSON-RPC busy/limit retries instead require a validated HTTP-2xx JSON-RPC 2.0 error envelope with `error_code=null`; only the validated response drives `RPC_LIMIT_REACHED`. HTTP 429/503 metadata still requires the matching HTTP status.

Independent results:

- The former HTTP-200, `not-json\n`, attempt-1 injection followed by a rehashed attempt-2 success now returns aggregate exit `2` for both `SERVER_BUSY` and `RPC_LIMIT_REACHED`; neither produces `OK` or a report mode. The observed error is `component content has unreferenced raw RPC responses`, and the new direct validator regression separately requires `RPC_METADATA`.
- Fresh local transport doubles returned valid JSON-RPC error responses with messages `busy` and `limit reached`, followed by success. Each call used three attempts, recorded `error_code=null` and HTTP 200 on all three attempts, produced a healthy destination component with seven evidence records, and replayed through the real aggregate path as synthetic `OK`, exit `0`.
- The retained actual-CLI aggregate tests for non-JSON HTTP 429 and HTTP 503 retries passed for both statuses, preserving all seven destination evidence records. The inverted HTTP 503 retry group and MCP busy retry group also passed.

The fresh impossible-retry result is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review02-new-probes/results.json`, SHA-256 `ef567d7dfb604f8b0155008024ab742ecc22778c700cf437b4b467e29da1bf01`.

### M-2 — Actual CLI bounded-JSON tests reach the parser

`tools/reactive/tests/test_monitor_repair03.py:45-80` now uses `tempfile.TemporaryDirectory(dir=Path.home())` and asserts the exact parser message in addition to exit `2`, `INVALID_INPUT`, empty stderr, and no traceback.

Independent actual subprocesses beneath a fresh symlink-free `/Users/aaryanguglani` temporary root produced:

| Case | Exit | Error code | Exact message | Traceback/stderr |
|---|---:|---|---|---|
| 5,000-digit JSON integer | 2 | `INVALID_INPUT` | `JSON integer exceeds digit bound` | none / empty |
| 2,000-level nested JSON | 2 | `INVALID_INPUT` | `malformed or excessively nested JSON` | none / empty |

These are parser results, not the former `component parent is missing, symlinked, or unsafe` path-guard result.

## Deterministic synthetic reports

Each sequence executed all seven component commands and the aggregate twice in disjoint run roots. Report and summary bytes were identical across runs.

| Case | Verdict/mode | Delay evidence | Report SHA-256 | Summary SHA-256 |
|---|---|---|---|---|
| Same chain `1301 -> 1301` | `OK` / `synthetic` | `delay_blocks=10`, `delay_seconds=null` | `f57b8f3906e49bf522a7f826be40d6dc410ec24e8ca0ae385598dc80887b2181` | `0d6cc1aa84de937ecd066a600d38407ad9ffed2593c1ae6751e7114c7348f1df` |
| Lasna `5318007 -> 11155111` Ethereum Sepolia | `OK` / `synthetic` | `delay_blocks=null`, `delay_seconds=10` | `bfd38ba722ac31e0bea2134aa79281519e2c79a35a069426687075e9478ac0a3` | `6d19a8f5db570c4aaba28be132fe915cc43fb424ef5fe88370e6f0cce020aee3` |

## Retained controls and rejected candidates

- Full seven-component live relabelling returns exit `3`, `UNAVAILABLE`, `offline-internal-consistency`; no offline path produced `live OK`.
- Rehashed terminal RPC ID 2 and MCP exit status 1 return exit `2`; valid MCP busy, JSON-RPC busy/limit, and RPC 429/503 retries replay with terminal success and complete attempt evidence.
- Removed origin/lane policy fails closed; recipient, request key, RC, sender, proxy, destination chain, decoded identity, debt pair, and exact keeper signature controls remain enforced. Null, omitted, contradictory debt and signature near-miss probes retain their required `FAIL`, `UNAVAILABLE`, or invalid-input outcomes.
- `finalized=102`, `latest=101` produces destination and aggregate `UNAVAILABLE` with `finalized=null`; same-height hash conflict, receipt reorg, nonfinal, and reverted-transaction controls remain green.
- Cross-chain block subtraction remains prohibited. Missing seconds policy/timestamps is unavailable, timestamp regression fails, excess delay warns, and the exact Lasna-to-Ethereum 10-second boundary accepts only synthetically.
- Descriptor-contained input reads reject symlinked parents/ancestors/evidence directories/final files and non-regular files; replacement-after-open reads the authenticated descriptor bytes.
- First, second, and manifest replacement failures preserve the prior result/summary/manifest bundle and leave no temporary files in the exercised fault model.
- Secret-URL canaries remain undisclosed, read-only RPC methods remain allowlisted, the local timeout descendant did not survive, and the synthetic environment canary was absent from the child environment.
- Bridge accounting and value conservation remain `NOT_APPLICABLE`; this read-only monitor invents no value flow.

## Synthetic/live boundary and next decision

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, deployment runtime, or Hook state transition was authenticated. **Live acceptance remains `UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION`.** Synthetic `OK` and offline internal consistency establish only the local harness oracle. No real-server response compatibility, DNS/redirect behavior, deployment runtime authorization, or Hook semantics were tested.

**Next decision:** fresh independent quality/security review may start on manifest05's exact hashes. Any subsequent candidate change requires a new frozen manifest and fresh specification acceptance. Live monitor acceptance remains blocked until separately trusted live collection and expected-deployment authentication exist and the actual deployed evidence passes the required gates.
