---
document: hook-10-reactive-monitor-independent-specification-review-04
verdict: PASS
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-04.json
reviewed_manifest_sha256: 64624809dc883789b5feb78075f4471f83ea0a86ef193f8b4a7630d9dbc864e3
repair_receipt: verification/HOOK-10-MONITOR-REPAIR-03.md
repair_receipt_sha256: c01adf551a52919c934e3d7f175ac8b33407e6614815de43fd3dbd12aba3ccc4
coordinator_addendum: verification/HOOK-10-MONITOR-REPAIR-03-ADDENDUM.md
coordinator_addendum_sha256: 6d82c800b0c4080b08d1e42a7394b0a19742208d981a6d31f7b74939d1be079b
prior_quality_review: verification/HOOK-10-MONITOR-QUALITY-REVIEW.md
prior_quality_review_sha256: a390f06ba220ceecafaef7805b090913b7990bf6c279004e9597ca972a023b88
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
critical_findings: 0
important_findings: 0
minor_findings: 0
quality_security_review_may_start: true
live_monitor_acceptance: UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION
---

# HOOK-10 Reactive monitor independent specification review 04

## Verdict

**PASS: 0 CRITICAL, 0 IMPORTANT, 0 MINOR findings. Fresh quality/security review may start on the exact manifest04 candidate.**

The delegated manifest SHA-256 and all **16/16** declared source, test, and README hashes match exactly before and after probing. Compilation succeeds. Complete test discovery independently reports **120 run, 120 passed, 0 skipped**. The unmodified inverted 16-group quality/security harness exits `0`, and both seven-component synthetic report sequences are byte-identical across two runs with the delegated hashes.

Repair03 closes all five IMPORTANT and four MINOR findings from the prior quality/security review. The coordinator's follow-up is an environment-only test correction: reverting only the fixture temporary-root change in memory reproduces exactly **24 failures**, all caused by the intended rejection of the macOS `/var` symlink ancestor; restoring the reviewed home-directory fixture root gives 120/120 PASS. No production loader or transport check was weakened.

No candidate source, configuration, test, manifest, design document, Git state, deployment, wallet, or external service was changed or called. The only repository file written by this review is this report. Probe outputs and bytecode caches were confined to scratch or temporary directories. No live MCP/RPC call, Forge/Anvil command, signing, broadcast, publication, or submission occurred.

## Frozen inputs and independent execution

| Check | Independent result |
|---|---|
| Manifest04 SHA-256 | `64624809dc883789b5feb78075f4471f83ea0a86ef193f8b4a7630d9dbc864e3` — exact match |
| Declared candidate files | **16/16 matched; 0 mismatches before and after probes** |
| Runtime | Python `3.12.6` |
| Compile | `compileall -q tools/reactive`, exit `0`, cache redirected to scratch |
| Complete tests | **120 run, 120 passed, 0 skipped**, exit `0` |
| Inverted quality/security probes | **16/16 groups passed**, exit `0`; no live network |
| Inverted probe results SHA-256 | `2a37ac243898132efffc99ecbe3d87e1b35f84b89411e03f5ddbf55d30ad26c7` — exact receipt match |
| Deterministic combined result SHA-256 | `7343080e3fad16e6b51c59c08a808a1590dbd82bc099a41799bc1d68ee66d5fc` — exact receipt match |

Commands run from `/Users/aaryanguglani/Projects/ensemble-lp`:

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-spec-review04-pycache \
  /usr/local/bin/python3 -m compileall -q tools/reactive
PYTHONDONTWRITEBYTECODE=1 \
  /usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-probes-inverted.py
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair03-deterministic.py
```

The inverted harness SHA-256 is `0bbc2c007e1175e30de024775ef3b0b2888eb16484d8f4b0d712ec3de35f9a3c`, matching the repair receipt. It uses explicit fixtures, local in-process doubles, and local subprocess doubles only.

## Prior IMPORTANT finding closure

### I-1 — Offline relabelling cannot produce live OK

- `tools/reactive/report.py:742-747` adds `LIVE_PROVENANCE_UNAVAILABLE` whenever any input declares `live`; `:992-997` forces mixed/live offline input to `offline-internal-consistency`, and `:1056-1058` keeps live acceptance unavailable.
- The full seven-component relabel-and-rehash probe returns exit `3`, `UNAVAILABLE`, mode `offline-internal-consistency`, never `live OK`.
- Synthetic inputs remain `synthetic`; synthetic `OK` is only a harness oracle.

### I-2 — Strict transport envelopes, process state, and retry state are replayed

- Live transport and replay share `validate_mcp_metadata`, `validate_mcp_attempt`, `validate_rpc_metadata`, and `validate_rpc_attempt` (`tools/reactive/transport.py:137-301`; `tools/reactive/report.py:450-510,598-660`).
- Replay checks exact metadata schemas, synthetic state, attempt order, response size, MCP process exit/error state, JSON-RPC 2.0 envelopes, ID `1`, exactly one result/error, error shape, terminal success, and absence of unreferenced RPC records.
- Rehashed RPC ID `2` and MCP `exit_status=1` both return exit `2`; neither reaches aggregate acceptance.

### I-3 — External origin/proxy/recipient/request-key policy is mandatory

- CLI report inputs expose expected origin chain, origin contract, topic0, callback proxy, callback recipient, and request key (`tools/reactive/cli.py:65-75,118-140`).
- Aggregate acceptance emits unavailable findings for missing origin/proxy policy and fail findings for removed or wrong policy (`tools/reactive/report.py:748-816`). Recipient and request-key checks remain mandatory when callback evidence exists (`:904-927`).
- Raw replay receives the external origin/proxy expectations rather than deriving trust solely from normalized evidence (`:513-566,648-660`).
- Removing lane policy and substituting the wrong proxy produces `FAIL`; removing the reviewed subscription filter and changing raw identities is rejected with exit `2`. Missing recipient/request-key expectations remain `UNAVAILABLE` in the retained suite.

### I-4 — Contradictory finality is unavailable, not finalized OK

- `tools/reactive/monitor.py:802-826` rejects `finalized > latest`, rejects different latest/finalized hashes at the same height, preserves reorg/finality conflicts, and sets `finalized=null` on contradictory heads.
- The `finalized=102`, `latest=101` probe produces destination and aggregate `UNAVAILABLE`, with `finalized=null`.
- The same-height latest/finalized hash-conflict regression also passes; existing receipt, reorg, nonfinal, and reverted-transaction controls remain green.

### I-5 — Lasna to Ethereum has an explicit timestamp/seconds acceptance path

- Cross-chain reports require an explicit `--max-callback-delay-seconds` policy and both raw-replayed origin `sourceTimestamp` and destination RPC block `timestamp` (`tools/reactive/report.py:951-977`; `tools/reactive/monitor.py:540-547,767-776`).
- Missing policy or either timestamp is `UNAVAILABLE`; timestamp regression is `FAIL`; excess delay is `WARN`. Cross-chain block-number subtraction remains prohibited and `delay_blocks=null`.
- The exact synthetic Lasna `5318007` to Ethereum Sepolia `11155111` relation accepts with `delay_seconds=10` under a 10-second policy.

## Prior MINOR finding closure

- **M-1 retry success:** ordered MCP busy attempts and RPC 429/503 attempts, including non-JSON HTTP error bodies, replay through terminal success. The inverted probes produce synthetic aggregate `OK` with all three MCP and all seven destination RPC evidence records retained.
- **M-2 bounded JSON:** `tools/reactive/canonical.py:35-44,74-96` bounds integer digits and converts integer/recursion failures to `CanonicalError`. The actual-CLI oversized-integer and deep-nesting tests return exit `2`, `INVALID_INPUT`, without traceback.
- **M-3 descriptor-contained no-follow reads:** `tools/reactive/report.py:356-447,569-686` opens normalized absolute paths from filesystem-root descriptors, rejects symlinked parents/ancestors/evidence directories/final files and non-regular files, and reads validated descriptors. Parent/ancestor probes exit `2`; replacement-before-open fails and replacement-after-open cannot alter authenticated descriptor bytes.
- **M-4 atomic rollback:** `tools/reactive/evidence.py:93-137` snapshots and restores the prior result/summary/manifest bundle. First, second, and manifest replacement-failure tests preserve every prior byte and leave no temporary files; the independent second-replacement probe confirms the same.

## Deterministic synthetic reports

Each sequence executed all seven component commands and the aggregate twice in disjoint run roots. Report and summary bytes were identical across runs.

| Case | Verdict/mode | Delay evidence | Report SHA-256 | Summary SHA-256 |
|---|---|---|---|---|
| Same chain `1301 -> 1301` | `OK` / `synthetic` | `delay_blocks=10`, `delay_seconds=null` | `f57b8f3906e49bf522a7f826be40d6dc410ec24e8ca0ae385598dc80887b2181` | `0d6cc1aa84de937ecd066a600d38407ad9ffed2593c1ae6751e7114c7348f1df` |
| Lasna `5318007 -> 11155111` Ethereum Sepolia | `OK` / `synthetic` | `delay_blocks=null`, `delay_seconds=10` | `bfd38ba722ac31e0bea2134aa79281519e2c79a35a069426687075e9478ac0a3` | `6d19a8f5db570c4aaba28be132fe915cc43fb424ef5fe88370e6f0cce020aee3` |

## Coordinator environment-correction review

The only post-receipt candidate change is in `tools/reactive/tests/test_cli_report.py:242-249`: `CliTests.setUp` now uses `tempfile.TemporaryDirectory(dir=Path.home())` and documents the macOS `/var -> /private/var` symlink issue.

Two independent checks establish the correction's scope and effect:

1. Replacing only that new setUp block in memory with the former `tempfile.TemporaryDirectory()` reconstructs SHA-256 `8bb1ea76306c2aa2958d11a82931fe6cf3616931ba35e619e84503b44319c0fe`, exactly the repair03 receipt's pre-correction file hash. The reviewed current hash is `949e33fe62b2ac5560e60ff18e95efc589bfb517d53ca26e5d7284dbb6ef3ff5`.
2. Running the complete suite with only the old default temporary-root behavior restored in memory produces **120 run, 24 failures, 0 errors, 0 skipped**. Every failure's terminal assertion contains `component parent is missing, symlinked, or unsafe`; this is the intended no-follow control, not a transport, identity, debt, signature, finality, or rollback regression. The unmodified reviewed suite then passes 120/120.

The production descriptor/no-follow implementation is unchanged by this correction. The change only gives CLI fixtures a symlink-free temporary ancestor on this host.

## Retained controls and residual boundary

The complete suite and inverted probes retain contradictory-debt `FAIL`, exact keeper-signature near-miss rejection, RC/sender/proxy/recipient/request-key identity binding, payload-only post-deployment unavailability, unrehashed hash-swap rejection, secret-URL non-disclosure, read-only RPC method allowlisting, process-group cleanup, reduced child environment, callback failure/pending/duplicate/delay handling, and canonical verdict aggregation.

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, deployment runtime, or Hook state transition was authenticated. **Live acceptance remains UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION.** Synthetic `OK` and offline internal consistency do not establish live provenance, real-server compatibility, deployment authorization, or applied Hook semantics.

**Next decision:** fresh independent quality/security review may start on manifest04's exact hashes. Any subsequent candidate change requires a new frozen manifest and fresh specification acceptance. Live monitor acceptance remains blocked until separately trusted live collection and expected-deployment authentication exist and the actual deployed evidence passes the required gates.
