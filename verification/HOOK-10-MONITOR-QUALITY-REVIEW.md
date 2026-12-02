---
document: hook-10-reactive-monitor-independent-quality-security-review
verdict: NOT_APPROVED
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-03.json
reviewed_manifest_sha256: 84919311b06cad9146c1198f73115db12595db3dfd502d2c3d30410dab1efee5
reviewed_specification_review: verification/HOOK-10-MONITOR-SPEC-REVIEW-03.md
reviewed_specification_review_sha256: a1c769d4af7f74aedecf0e2f6b94d054f8111445495efb40bdcf48076a81e20c
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
critical_findings: 0
important_findings: 5
minor_findings: 4
live_monitor_acceptance: UNAVAILABLE_NO_RC_OR_CALLBACK_DEPLOYED
---

# HOOK-10 Reactive monitor independent quality/security review

## Verdict

**NOT APPROVED: 0 CRITICAL, 5 IMPORTANT, 4 MINOR findings.**

The delegated hashes and all 82 tests pass, but the candidate does not satisfy the frozen live-evidence boundary. Independent probes reproduced aggregate `OK` results for synthetic evidence relabelled as live, malformed raw transport evidence, removed callback-proxy/subscription policy, and contradictory finality. Separately, the actual Lasna-origin/Ethereum-destination reference lane cannot produce an accepting aggregate with the implemented CLI.

No live MCP/RPC call, deployment, wallet/Keychain access, signing, broadcast, Git operation, Forge/Anvil command, publication, or submission occurred. All probes used explicit fixtures, local in-process doubles, or local subprocess doubles. The only repository file written by this review is this report; probe code and outputs are confined to scratch.

## Frozen inputs and execution evidence

| Check | Independent result |
|---|---|
| Manifest03 SHA-256 | `84919311b06cad9146c1198f73115db12595db3dfd502d2c3d30410dab1efee5` — exact match |
| Specification review03 SHA-256 | `a1c769d4af7f74aedecf0e2f6b94d054f8111445495efb40bdcf48076a81e20c` — exact match |
| Declared source/test/README hashes | **15/15 matched before and after probing; 0 mismatches** |
| Runtime | Python `3.12.6` |
| Compile | `compileall -q tools/reactive`, exit `0`, cache redirected to scratch |
| Complete tests | **82 run, 82 passed, 0 skipped**, exit `0` |
| Deterministic synthetic aggregate | Report `920bd50d8b4cbaa553fe5e2aaee7491a761a6301333c544d3efdaac50fad364b`; summary `b80451905de9f59d07438b58ec11e4d5432668f3b9f2a15777cad6974a3d17c2` — both match manifest03 |
| Output permissions | Baseline **17/17 directories `0700`; 57/57 files `0600`** |
| Adversarial probes | **16 probe groups**, harness exit `0`; negative and positive controls included |

Commands:

```bash
cd /Users/aaryanguglani/Projects/ensemble-lp
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch \
  /usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch \
  /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-probes.py
```

Retained reproduction artifacts:

- Harness: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-probes.py`
- Harness SHA-256: `3830c6955b8ce6c6d1e4bbe20ebd68f03d5af91da4fe04e14b925a1bd72f1d10`
- Results: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-review/probe-results.json`
- Results SHA-256: `79c19ae7aad076be2870261f6354ed8da9177c23737d2ee23f231ce013420f1c`

Each finding below names its exact result key in this JSON. The harness starts from the deterministic seven-component synthetic report, performs the stated mutation, recomputes referenced hashes where stated, and invokes the real `main()`/aggregate path.

## IMPORTANT findings

### I-1 — Fixture-generated evidence can be rehashed into aggregate `live OK`

**Requirement:** `docs/agents/REACTIVE-IMPLEMENTATION-02.md:403,478-480` says fixtures are always synthetic, synthetic `OK` is not live evidence, and only authenticated seven-component inputs are eligible for a live report. `tools/reactive/README.md:102` repeats that boundary.

**Cause:** `tools/reactive/report.py:483-485` checks only that each metadata Boolean equals the component's self-declared `mode`. `report.py:723-733` then derives aggregate mode and verdict from those same components. SHA-256 references and adjacent manifests provide internal consistency, not provenance: an offline editor can flip both labels and recompute every unkeyed hash. No external deployment identity, trusted live collection, or server authentication is required before `cli.py:174-180` exits `0`.

**Exact reproduction:** probe key `synthetic_relabelled_live`.

1. Generate all seven components with `--fixture`; baseline aggregate is synthetic `OK`, report SHA-256 `920bd50d...364b`.
2. Make no transport call and change no MCP/RPC response content. Change every component `mode` to `live`, every evidence metadata `synthetic` value to `false`, and recompute the metadata, result, and adjacent-manifest hashes.
3. Run the seven-component `report` with the reviewed recipient/request key.

Observed: **exit `0`, `mode="live"`, `verdict="OK"`**. Thus no RC, subscription, callback, receipt, or deployment is needed for the CLI's live-success output.

**Required repair:** do not treat offline hash/replay consistency as live provenance. Until a separately trusted live-collection and expected-deployment authentication path exists, offline aggregates must not emit `live OK`; label them internal-consistency/synthetic evidence and keep live acceptance unavailable. Add a full seven-component relabel-and-rehash regression, not only the existing empty-evidence control.

### I-2 — Aggregate replay bypasses transport-envelope and process-status validation

**Requirement:** successful raw content must be authenticated and replayed before live eligibility (`docs/agents/REACTIVE-IMPLEMENTATION-02.md:480`). Replayed evidence must represent a response the actual transport would accept.

**Cause:**

- The real RPC transport requires JSON-RPC `2.0`, matching `id == 1`, exactly one result/error, and a valid error shape at `tools/reactive/transport.py:339-362`. `_ReplayRPC` at `tools/reactive/report.py:375-387` checks only for a `result` member and no `error`; it never validates the raw response envelope or ID.
- The real MCP transport rejects nonzero process exit at `transport.py:245-259`. `_ReplayMCP` at `report.py:358-367` checks only `error_code is None`; it ignores `exit_status` and does not apply the transport's retry/status policy. `load_component` also has no exact metadata schema validation.

**Exact reproduction:**

- `wrong_rpc_id_rehashed`: change the destination `eth_chainId` raw response from `id:1` to `id:2`, update only its evidence hash and adjacent result manifest. The real transport would raise `RPC_ID_MISMATCH`; aggregate observed **exit `0`, `OK`**.
- `mcp_nonzero_exit_rehashed`: change network raw metadata to `exit_status:1`, leave `error_code:null`, and rehash. The real transport would raise `MCP_EXIT_STATUS`; aggregate observed **exit `0`, `OK`**.

**Required repair:** use one shared strict response/metadata validator for live transport and replay. Validate the complete JSON-RPC envelope, exact MCP metadata schema, process status, error/retry state, response size, and synthetic mode before monitor normalization. Retain both reproduced cases as aggregate negative controls.

### I-3 — Reviewed origin-filter and callback-proxy policy can be absent while wrong identities pass

**Requirement:** the frozen reference procedure requires exact origin chain/contract/topics (`docs/agents/REACTIVE-IMPLEMENTATION-02.md:411-416`) and XIR must bind chain, RC sender, proxy, recipient, request key, decoded identity, and delivery identity (`:498`). Missing required values must not become acceptance (`:478-480`).

**Cause:**

- Network replay derives its expected lanes from mutable normalized `required_lanes` (`tools/reactive/report.py:397-401`). `Monitor.network({})` accepts an empty policy. Aggregate proxy checking at `report.py:657-678` sets `expected_proxy=None` when no matching required lane exists, which disables mismatch detection.
- Subscription replay similarly takes `expected_filter` from normalized evidence (`report.py:402-406`). `Monitor.subscriptions` accepts `None`, and the aggregate has no independent requirement for a reviewed origin chain/contract/topic filter. The report CLI exposes no expected origin-filter or expected-proxy inputs (`cli.py:65-70`). README `:41` explicitly makes subscription expectations optional.

**Exact reproduction:**

- `required_proxy_policy_removed`: set network `required_lanes=[]` and change both authenticated trace callbacks to proxy `0x00000000000000000000000000000000000000bb` instead of the required Unichain proxy. Rehash consistently. Observed **exit `0`, aggregate `OK`**, with no proxy finding.
- `reviewed_subscription_filter_removed`: set `expected_filter=null` and replace the active subscription with unrelated contract `0x00000000000000000000000000000000000000bb` and topic0 `0x9999...9999`. Rehash consistently. Observed **exit `0`, aggregate `OK`**.

**Required repair:** make reviewed origin filter and destination lane/proxy mandatory aggregate acceptance inputs, or bind them from an independently authenticated policy manifest. Require nonempty policy and exact matches; never derive the expected policy solely from the evidence being authenticated. Update the README and add policy-removal plus wrong-identity aggregate tests.

### I-4 — `finalized > latest` is accepted as finalized `OK`

**Requirement:** independent destination receipt/finality evidence must be internally valid; malformed RPC evidence cannot support acceptance.

**Cause:** `tools/reactive/monitor.py:768-781` reads latest and finalized blocks but never requires `finalized_number <= latest_number`. `:797` sets `finalized` solely from `finalized_number >= block_number and canonical_hash == block_hash`. `report.py:699-700` accepts that Boolean without checking the contradictory block relation.

**Exact reproduction:** probe key `finalized_ahead_of_latest`. Starting from the healthy destination fixture, change only the finalized block number from `0x64` to `0x66`; latest remains `0x65` and the receipt remains in block `0x64`.

Observed: `latest_block_number=101`, `finalized_block_number=102`, `finalized=true`, destination **`OK`**, and seven-component aggregate **`OK`**. This is impossible chain-head evidence, not valid finality.

**Required repair:** reject `finalized_number > latest_number` as malformed/unavailable evidence and add related head-consistency controls. Do not set `finalized=true` or allow aggregate acceptance from contradictory RPC responses.

### I-5 — The frozen cross-chain reference lane is unconditionally ineligible for acceptance

**Requirement:** the exact writer procedure uses Lasna origin `5318007` and Ethereum Sepolia destination `11155111` (`docs/agents/REACTIVE-IMPLEMENTATION-02.md:408-446`) and requires a live aggregate capable of supporting G5/G6 (`:390`). It also describes a cross-chain delay diagnostic and actual timestamps for latency analysis (`:494`).

**Cause:** `tools/reactive/report.py:702-708` emits `CALLBACK_DELAY_UNKNOWN` with severity `UNAVAILABLE` whenever origin and destination chain IDs differ. The CLI has no authenticated source/destination timestamp or reviewed cross-chain delay-policy input. Therefore the block-only `--max-callback-delay-blocks` option can never produce an accepting report for the actual reference lane. README's same-chain `1301 -> 1301` example does not expose this limitation.

**Exact reproduction:** probe key `actual_cross_chain_reference_lane` builds a fully hash-consistent synthetic relation with origin `5318007`, destination `11155111`, the retained Ethereum proxy, matching RC/recipient/request key/signature, successful finalized destination receipt, and exact active subscription.

Observed: **all seven component verdicts `OK`**, but aggregate **exit `3`, `UNAVAILABLE`**, solely `CALLBACK_DELAY_UNKNOWN`; `delay_blocks=null`. No cross-chain block subtraction occurs, which is the correct safety property, but no accepting path exists either.

**Required repair:** implement authenticated comparable timestamps and an explicit reviewed cross-chain delay policy, then test the exact Lasna/Ethereum procedure. Keep cross-chain block-number subtraction prohibited. Until implemented, document that the current monitor cannot accept the reference lane rather than presenting same-chain synthetic determinism as reference-lane readiness.

## MINOR findings

### M-1 — Successful MCP/RPC retries produce components that the aggregator rejects

**Cause:** live transports retain every attempt, but `_ReplayMCP` requires exactly one evidence record (`tools/reactive/report.py:358-361`). RPC replay expects every stored attempt to be a successful ordered response and rejects leftover records (`:375-387,427-430`); raw non-JSON HTTP error bodies can fail even earlier at `:487`.

**Exact reproduction:**

- `mcp_retry_success_aggregate`: a local subprocess double returns `SERVER_BUSY` twice, then a healthy network response. Component: **`OK`, 3 evidence records**. Aggregate: **exit `2`**, `component content replay requires one successful MCP response`.
- `rpc_retry_success_aggregate`: a local opener returns HTTP 503 twice for `eth_chainId`, then healthy responses. Component: **`OK`, 7 evidence records**. Aggregate: **exit `2`**, `component content has unreferenced raw RPC responses`.

No external server was contacted. Ordinary transient retry success therefore cannot be aggregated.

**Required repair:** authenticate ordered failed attempts and replay the terminal successful attempt without discarding retry evidence. Add full seven-component aggregate tests after MCP busy and RPC 429/503 recovery, including non-JSON error bodies.

### M-2 — A bounded JSON integer escapes as an uncaught `ValueError` and traceback

**Cause:** `tools/reactive/canonical.py:61-82` catches JSON decode/Unicode errors but not the Python 3.12 integer-string conversion `ValueError`. `cli.py:181-182` also does not catch it. The 2 MiB input bound does not prevent a 5,000-digit integer.

**Exact reproduction:** probe key `oversized_integer_json`, input `{"n":` + 5,000 decimal digits + `}`. Direct `main()` raises `ValueError`. The actual CLI command was also run independently:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 -m tools.reactive \
  --run-root /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-review/oversized-integer/actual-cli-report \
  report --input /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-review/oversized-integer/bad-input/result.json
```

Observed: **process exit `1` with a traceback**, ending `ValueError: Exceeds the limit (4300 digits)...`, rather than canonical invalid-input exit `2`.

**Required repair:** use a bounded `parse_int` hook and convert integer conversion/recursion failures to `CanonicalError`; add actual-CLI tests for oversized integers and deep nesting.

### M-3 — A symlinked component parent bypasses unsafe-path rejection

**Cause:** `tools/reactive/report.py:437-475` rejects a symlink only for the final `result.json` and for evidence path components below `base`; it never rejects `base` itself or its ancestors. `_read_bounded_file` at `:346-351` is also pathname check-then-read rather than descriptor-contained.

**Exact reproduction:** probe key `symlinked_component_parent`. Replace the healthy network input path with `linked-network-run/result.json`, where `linked-network-run` is a symlink to the original run directory. All other inputs are unchanged.

Observed: **exit `0`, aggregate `OK`**, despite README `:72` stating that unsafe paths are rejected.

**Required repair:** open the component bundle by descriptors from a normalized trusted root, reject every symlinked parent/final component and non-regular file, and read from the validated descriptor. Add final-parent and ancestor-symlink tests plus replacement-race controls.

### M-4 — Failure after the first atomic replacement leaves a partially updated bundle

**Cause:** `tools/reactive/evidence.py:93-107` replaces `result.json`, `summary.txt`, and `manifest.json` in three independent transactions. `_atomic_write` cleans its temporary file but does not roll back earlier replacements.

**Exact reproduction:** probe key `atomic_second_replace_failure`. Write an old valid bundle, then inject `os.replace` failure only for the second (`summary.txt`) replacement while writing a new result.

Observed: `CanonicalError("atomic evidence write failed")`; **new `result.json`, old `summary.txt`, old `manifest.json`**, and no temporary file. The prior valid bundle is not preserved. Subsequent authentication fails closed on the stale manifest, so this is an availability/recovery defect rather than a false-success path.

**Required repair:** use versioned bundles or rollback/commit handling that preserves the prior complete bundle at every injected replacement point. Test first, second, and manifest replacement failures.

## Controls that passed

- Unmodified hash swap: `unrehashed_hash_swap_control` exits `2` with `evidence hash mismatch`.
- Contradictory debt: `destinationDebt=1` with `destinationDebtClear=true` exits `1`, `FAIL`, `DESTINATION_DEBT`; the two fields remain independent in source.
- Signature near miss: a trailing space in the canonical keeper signature exits `2`, `INVALID_INPUT`.
- URL canary: userinfo containing `secret-canary` is rejected with exit `2`; the canary is absent from stdout/stderr.
- Process cleanup: the local timeout double's descendant did not survive; the synthetic environment canary was absent from the child environment.
- Empty evidence/report behavior, exact address/hash/schema checks, callback failure/pending/duplicate/delay handling, reorg detection, read-only RPC method allowlisting, and verdict aggregation otherwise have retained passing coverage in the 82-test suite, subject to the new findings above.
- Targeted source inspection found no private key, mnemonic, password, or service credential. Secret strings are synthetic negative-test canaries; addresses and hashes are public fixtures.

## Synthetic/live boundary and residual limits

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, or deployment was authenticated. **Live acceptance remains `UNAVAILABLE_NO_RC_OR_CALLBACK_DEPLOYED`.** Synthetic `OK` results are harness-oracle results only. The reproduced `live OK` in I-1 is a defect, not live evidence.

MCP records remain diagnostic and JSON-RPC records remain separately labelled, but I-1/I-2 prevent the current offline aggregate from proving live provenance or strict raw-transport validity. No real-server response compatibility, DNS/redirect behavior, deployment runtime authorization, or Hook state transition was tested. Those remain separate live/readiness gates and do not mitigate the reproduced synthetic failures.

**Next gate:** repair I-1 through I-5 and M-1 through M-4, freeze a new manifest, rerun all tests plus this 16-probe harness with the vulnerable expectations inverted, and obtain fresh independent specification review followed by quality/security review. This candidate must not support G5/G6 or any live monitor acceptance.
