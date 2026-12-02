---
document: hook-10-reactive-monitor-independent-quality-security-review-02
verdict: NOT_APPROVED
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-04.json
reviewed_manifest_sha256: 64624809dc883789b5feb78075f4471f83ea0a86ef193f8b4a7630d9dbc864e3
reviewed_specification_review: verification/HOOK-10-MONITOR-SPEC-REVIEW-04.md
reviewed_specification_review_sha256: ea1a5f62a83f28030a0c8d7365e06d1a3ef496a0acc80bfa480e72cee2e534de
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
critical_findings: 0
important_findings: 0
minor_findings: 2
live_monitor_acceptance: UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION
---

# HOOK-10 Reactive monitor independent quality/security review 02

## Verdict

**NOT APPROVED: 0 CRITICAL, 0 IMPORTANT, 2 MINOR findings.**

The frozen hashes, 120-test suite, 16 inverted probe groups, deterministic same-chain report, and deterministic Lasna-to-Ethereum report all reproduce. Repair03 closes the previously reported live-relabelling, terminal-envelope, external-policy, finality, cross-chain timestamp, valid-retry, bounded-JSON, descriptor-read, and rollback failures. Two narrower defects remain: RPC replay accepts impossible nonterminal metadata that the real transport cannot emit, and the two actual-CLI bounded-JSON regressions pass for the wrong reason beneath macOS `/var`.

No live MCP/RPC call, deployment, wallet/Keychain access, signing, broadcast, Git operation, Forge/Anvil command, publication, or submission occurred. All probes used explicit fixtures, local in-process doubles, local subprocess doubles, or scratch copies. The only repository file written by this review is this report.

## Frozen inputs and independent execution

| Check | Independent result |
|---|---|
| Manifest04 SHA-256 | `64624809dc883789b5feb78075f4471f83ea0a86ef193f8b4a7630d9dbc864e3` — exact match |
| Specification review04 SHA-256 | `ea1a5f62a83f28030a0c8d7365e06d1a3ef496a0acc80bfa480e72cee2e534de` — exact match |
| Repair03 receipt SHA-256 | `c01adf551a52919c934e3d7f175ac8b33407e6614815de43fd3dbd12aba3ccc4` — exact match |
| Coordinator addendum SHA-256 | `6d82c800b0c4080b08d1e42a7394b0a19742208d981a6d31f7b74939d1be079b` — exact match |
| Declared candidate files | **16/16 matched before and after probes; 0 mismatches** |
| Runtime | Python `3.12.6` |
| Compile | `compileall -q tools/reactive`, exit `0`, cache redirected to scratch |
| Complete tests | **120 run, 120 passed, 0 failed, 0 skipped**, exit `0` |
| Inverted quality/security probes | **16/16 groups passed**, exit `0`; no live network |
| Inverted probe results SHA-256 | `2a37ac243898132efffc99ecbe3d87e1b35f84b89411e03f5ddbf55d30ad26c7` — exact receipt match |
| Deterministic combined result SHA-256 | `7343080e3fad16e6b51c59c08a808a1590dbd82bc099a41799bc1d68ee66d5fc` — exact receipt match |

Commands run from `/Users/aaryanguglani/Projects/ensemble-lp`:

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review02-pycache \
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

The inverted harness SHA-256 is `0bbc2c007e1175e30de024775ef3b0b2888eb16484d8f4b0d712ec3de35f9a3c`, matching repair03/spec04. The fresh impossible-retry harness is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review02-impossible-retry.py`, SHA-256 `64d90756e2a85285f2e3f303df9dea03cfc776fb3286192e01d81849f2937799`; its result is `hook10-quality-review02-new-probes/results.json`, SHA-256 `bc21eb3ac80f7cfd6f17214603172d8e484b08ed1b6589a91f78e2898c320405`.

## MINOR findings

### M-1 — RPC replay accepts metadata-only retry states that the real transport cannot produce

**Location:** `tools/reactive/transport.py:280-289`; replay reaches this branch from `tools/reactive/report.py:488-509`. Real RPC metadata is constructed at `transport.py:450-490`.

**Cause:** for any metadata `error_code` in `RETRY_CODES`, `validate_rpc_attempt` returns retry before parsing the response whenever `expected_attempt < attempts`. That set includes `SERVER_BUSY` and `RPC_LIMIT_REACHED`, but `JsonRPCClient` never emits either as RPC metadata. It emits `HTTP_429`/`HTTP_503` only with the matching HTTP status; a JSON-RPC busy/limit response has `error_code=null`, HTTP 200, and a validated JSON-RPC error envelope. Consequently replay accepts an HTTP-200, non-JSON record labelled `SERVER_BUSY` or `RPC_LIMIT_REACHED` even though the live transport could not have recorded it.

**Exact reproduction:** fresh probe result keys `SERVER_BUSY` and `RPC_LIMIT_REACHED`.

1. Generate the healthy seven-component synthetic report.
2. Prepend an `eth_chainId` evidence record with the exact valid request, response bytes `not-json\n`, and synthetic metadata `{attempt:1,http_status:200,error_code:SERVER_BUSY}`; repeat with `RPC_LIMIT_REACHED`.
3. Change the original successful `eth_chainId` metadata to attempt 2, recompute all referenced hashes and the adjacent result manifest, and run the real aggregate CLI path with all reviewed policy inputs.
4. For each code, observed **exit `0`, verdict `OK`, mode `synthetic`**, empty stderr, and no error. The injected HTTP-200 non-JSON response is never parsed.
5. The positive transport control in the same harness returned a real JSON-RPC busy error followed by success. Its actual attempt metadata was `error_code=null` on both attempts, confirming the mismatch.

**Impact and severity:** this falsifies authenticated retry history and violates the shared live/replay strictness requirement, but the terminal successful response still determines the normalized chain state. The repaired provenance gate prevents this from becoming `live OK`; relabelled live input remains `UNAVAILABLE`. This is therefore MINOR rather than the former terminal-envelope IMPORTANT.

**Required repair:** restrict metadata-driven RPC retries to the exact `HTTP_429`/`HTTP_503` status pairs the transport emits. Require `RPC_LIMIT_REACHED` to arise from a valid JSON-RPC error response with `error_code=null`, and reject `SERVER_BUSY` as RPC metadata. Retain both HTTP-200/non-JSON cases as aggregate negative controls and the real busy-response case as a positive control.

### M-2 — The actual-CLI bounded-JSON tests pass at the `/var` symlink guard, not the JSON parser

**Location:** `tools/reactive/tests/test_monitor_repair03.py:45-77` uses `tempfile.TemporaryDirectory()` without the symlink-free fixture root correction applied to `CliTests.setUp`. On this host, `report.py:373-389` rejects the `/var` ancestor before `report.py:577` reads `result.json`.

**Exact reproduction:** run the test's exact subprocess inputs under its default temporary root:

```text
temporary_root /var/folders/.../T/tmprj_b8s4n
integer exit 2 message component parent is missing, symlinked, or unsafe traceback False
nesting exit 2 message component parent is missing, symlinked, or unsafe traceback False
```

Both test assertions pass: exit 2, `INVALID_INPUT`, no traceback, empty stderr. Neither oversized-integer nor deep-nesting bytes reach `loads()`. The test therefore does not independently establish the actual-CLI M2 closure claimed by repair03/spec04 on this runtime.

**Product control:** repeating the same two subprocesses under `tempfile.TemporaryDirectory(dir=Path.home())` reaches the intended parser and returns exit 2 without traceback. The exact messages are `JSON integer exceeds digit bound` and `malformed or excessively nested JSON`. Direct `loads()` regressions also pass. This is a test-quality/availability-of-evidence defect, not a reproduced production parser failure.

**Required repair:** use the same symlink-free home/scratch temporary-root helper for these actual-CLI tests and assert the exact parser error messages, so an earlier path rejection cannot satisfy the regression.

## Former `/var` fixture failure and correction scope

I copied the frozen `tools/reactive` tree to scratch and changed only the current `CliTests.setUp` block back to `tempfile.TemporaryDirectory()` in that copy. The reconstructed pre-correction `test_cli_report.py` SHA-256 is `8bb1ea76306c2aa2958d11a82931fe6cf3616931ba35e619e84503b44319c0fe`, exactly matching repair03; the reviewed current hash is `949e33fe62b2ac5560e60ff18e95efc589bfb517d53ca26e5d7284dbb6ef3ff5`.

The scratch-only old-root suite produced **120 run, 24 failures, 0 errors, 0 skipped**, exit `1`. The log contains exactly 24 tracebacks and 24 terminal assertions naming `component parent is missing, symlinked, or unsafe`. Its path is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review02-var-repro/old-fixture-root.log`, SHA-256 `d9e0caf2e0e7fe4aba486acf84bfb84a5d1a95b0fa6e276f23c6433ef30052fb`. Restoring the reviewed home-directory fixture root gives the independently rerun **120/120 PASS**. This confirms the coordinator correction's intended scope and effect; M-2 is the remaining default-`/var` test seam not covered by that correction.

## Deterministic synthetic reports

Each sequence executed all seven component commands and the aggregate twice in disjoint run roots. Report and summary bytes were identical across runs.

| Case | Verdict/mode | Delay evidence | Report SHA-256 | Summary SHA-256 |
|---|---|---|---|---|
| Same chain `1301 -> 1301` | `OK` / `synthetic` | `delay_blocks=10`, `delay_seconds=null` | `f57b8f3906e49bf522a7f826be40d6dc410ec24e8ca0ae385598dc80887b2181` | `0d6cc1aa84de937ecd066a600d38407ad9ffed2593c1ae6751e7114c7348f1df` |
| Lasna `5318007 -> 11155111` Ethereum Sepolia | `OK` / `synthetic` | `delay_blocks=null`, `delay_seconds=10` | `bfd38ba722ac31e0bea2134aa79281519e2c79a35a069426687075e9478ac0a3` | `6d19a8f5db570c4aaba28be132fe915cc43fb424ef5fe88370e6f0cce020aee3` |

## Retained controls and rejected candidates

- Full seven-component live relabelling returns exit `3`, `UNAVAILABLE`, `offline-internal-consistency`; no offline path produced `live OK`.
- Rehashed terminal RPC ID 2 and MCP exit status 1 return exit `2`; valid MCP busy and RPC 429/503 retry success replay with all attempts.
- Removed origin/lane policy fails closed; recipient, request key, RC, sender, proxy, destination chain, decoded identity, debt pair, and exact keeper signature controls remain enforced.
- `finalized=102`, `latest=101` produces destination and aggregate `UNAVAILABLE` with `finalized=null`; same-height hash conflict coverage also passes.
- Cross-chain block subtraction remains prohibited. Missing seconds policy/timestamps is unavailable, timestamp regression fails, and excess delay warns.
- Descriptor-contained input reads reject symlinked parents/ancestors/evidence directories/final files and non-regular files; replacement-after-open reads the authenticated descriptor bytes.
- First/second/manifest replacement failures preserve the prior result/summary/manifest bundle and leave no temporary files in the exercised fault model.
- Secret-URL canaries remain undisclosed, read-only RPC methods remain allowlisted, the local timeout descendant did not survive, and the synthetic environment canary was absent from the child environment.
- Bridge accounting and value conservation remain `NOT_APPLICABLE`; this read-only monitor invents no value flow.

## Synthetic/live boundary and residual limits

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, deployment runtime, or Hook state transition was authenticated. **Live acceptance remains `UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION`.** Synthetic `OK` and offline internal consistency establish only the local harness oracle. M-1 is a defect in that oracle, not evidence of a live deployment or a route to `live OK`.

No real-server response compatibility, DNS/redirect behavior, deployment runtime authorization, or Hook semantics were tested. Those remain separate trusted-live/readiness gates and do not mitigate the two reproduced local defects.

**Next gate:** repair M-1 and M-2, freeze a new manifest, rerun the complete suite plus the 16 inverted probes and these two fresh reproductions, then obtain fresh specification and quality/security acceptance. This candidate must not support G5/G6 or live monitor acceptance.
