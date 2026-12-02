---
document: hook-10-reactive-monitor-independent-quality-security-review-03
verdict: NOT_APPROVED
reviewed_manifest: verification/HOOK-10-MONITOR-MANIFEST-05.json
reviewed_manifest_sha256: a3fb405827b6e74f72c43b9d264bd9eabd1111892a968e5f41fc7ac7ac2a2340
reviewed_specification_review: verification/HOOK-10-MONITOR-SPEC-REVIEW-05.md
reviewed_specification_review_sha256: fedfc6e21d3c6113e1084d53c3c810f8bbf210190bb626b8b50daa8d56837ab4
repair_receipt: verification/HOOK-10-MONITOR-REPAIR-04.md
repair_receipt_sha256: fff818582ffecfa22eb822f59e3c04ead6d653b355aff8b7faa4fb7e8c358ece
reviewer_model: fw-kimi-k31-pro
live_inputs_used: false
critical_findings: 0
important_findings: 1
minor_findings: 2
live_monitor_acceptance: UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION
---

# HOOK-10 Reactive monitor independent quality/security review 03

## Verdict

**NOT APPROVED: 0 CRITICAL, 1 IMPORTANT, 2 MINOR findings.**

The manifest05 hashes, 121-test suite, 16 inverted probe groups, deterministic reports, and both repair04 closures reproduce exactly. New real-CLI adversarial probes nevertheless produce synthetic aggregate `OK` with no findings for three invalid or incomplete relations: a subscription whose `topic1` is not the required Omni wildcard, a zero callback request key that the actual adapter rejects, and an origin/Reactive relation with both source block hashes absent.

No live MCP/RPC call, deployment, wallet/Keychain access, signing, broadcast, Git operation, Forge/Anvil command, publication, or submission occurred. All execution used explicit fixtures, local in-process doubles, local subprocess doubles, or scratch outputs. No candidate source, test, configuration, manifest, or design file was changed. The only repository file written by this review is this report.

## Frozen inputs and independent execution

| Check | Independent result |
|---|---|
| Manifest05 SHA-256 | `a3fb405827b6e74f72c43b9d264bd9eabd1111892a968e5f41fc7ac7ac2a2340` — exact match |
| Specification review05 SHA-256 | `fedfc6e21d3c6113e1084d53c3c810f8bbf210190bb626b8b50daa8d56837ab4` |
| Repair04 receipt SHA-256 | `fff818582ffecfa22eb822f59e3c04ead6d653b355aff8b7faa4fb7e8c358ece` — exact reviewed value |
| Declared candidate files | **16/16 matched before and after probes; 0 mismatches** |
| Runtime | Python `3.12.6` |
| Compile | `compileall -q tools/reactive`, exit `0`, cache redirected to scratch |
| Complete tests | **121 run, 121 passed, 0 failed, 0 skipped**, exit `0` |
| Inverted quality/security probes | **16/16 groups passed**, exit `0`; no live network |
| Inverted probe results SHA-256 | `2a37ac243898132efffc99ecbe3d87e1b35f84b89411e03f5ddbf55d30ad26c7` — exact prior match |
| Deterministic combined result SHA-256 | `7343080e3fad16e6b51c59c08a808a1590dbd82bc099a41799bc1d68ee66d5fc` — exact prior match |
| Impossible-retry result SHA-256 | `ef567d7dfb604f8b0155008024ab742ecc22778c700cf437b4b467e29da1bf01` — exact repair04/spec05 match |
| Fresh quality03 probe SHA-256 | `4dc090e4ce16cfb0c40945d8762b786fa7fcda8413dc52e7ae3beb4db43f12d7` |
| Fresh quality03 result SHA-256 | `0f893f9c342b117f6605c725cd8e463666e641c90348686bb99d48dbc6e63893` |

Commands run from `/Users/aaryanguglani/Projects/ensemble-lp`:

```bash
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review03-pycache \
  /usr/local/bin/python3 -m compileall -q tools/reactive
PYTHONDONTWRITEBYTECODE=1 \
  /usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-probes-inverted.py
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair03-deterministic.py
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review02-impossible-retry.py
PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review03-probes.py
```

The retained inverted harness SHA-256 is `0bbc2c007e1175e30de024775ef3b0b2888eb16484d8f4b0d712ec3de35f9a3c`. The fresh probe and canonical result are:

- `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review03-probes.py`
- `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-review03/results.json`

## Repair04 closure verification

### Prior MINOR-01 — impossible RPC metadata retries: closed

For both `SERVER_BUSY` and `RPC_LIMIT_REACHED`, the HTTP-200/`not-json\n` attempt-1 injection followed by a rehashed attempt-2 success now produces aggregate exit `2`, an `INVALID_INPUT` error, empty stderr, and no report mode. The observed message is `component content has unreferenced raw RPC responses`; the direct shared validator separately raises `RPC_METADATA` at `tools/reactive/transport.py:282-286`.

Valid retry paths remain operational through both the real `JsonRPCClient` and real aggregate replay:

| Local-double case | `eth_chainId` attempts | Attempt metadata | Destination evidence | Aggregate |
|---|---:|---|---:|---|
| HTTP-200 JSON-RPC error `busy` | 3 | HTTP 200 and `error_code=null` on all three | 7 | exit `0`, synthetic `OK` |
| HTTP-200 JSON-RPC error `limit reached` | 3 | HTTP 200 and `error_code=null` on all three | 7 | exit `0`, synthetic `OK` |
| Non-JSON HTTP 429 twice, then success | 3 | `HTTP_429`/429, `HTTP_429`/429, null/200 | 7 | exit `0`, synthetic `OK` |
| Non-JSON HTTP 503 twice, then success | 3 | `HTTP_503`/503, `HTTP_503`/503, null/200 | 7 | exit `0`, synthetic `OK` |

These are transport/harness controls only. The local-double destination bundles were explicitly relabelled synthetic before aggregate replay; no live provenance is claimed.

### Prior MINOR-02 — actual CLI bounded-JSON parser reachability: closed

Fresh actual subprocesses beneath a symlink-free home-directory temporary root produced:

| Case | Exit | Error code | Exact message | Traceback/stderr |
|---|---:|---|---|---|
| 5,000-digit JSON integer | 2 | `INVALID_INPUT` | `JSON integer exceeds digit bound` | none / empty |
| 2,000-level nested JSON | 2 | `INVALID_INPUT` | `malformed or excessively nested JSON` | none / empty |

The results reach the JSON parser rather than the earlier `component parent is missing, symlinked, or unsafe` guard.

## Findings

### IMPORTANT-01 — Aggregate acceptance does not bind the required three Omni wildcard topics

**Requirement:** the reference procedure requires the exact origin chain, emitter, Cron100 topic, and `topic1=any`, `topic2=any`, `topic3=any` (`docs/agents/REACTIVE-IMPLEMENTATION-02.md:411-416`). The onchain evidence relation likewise requires an active RC-owned subscription with all three Omni wildcards (`verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md:413-415`). This is the exact six-field subscription, not merely a matching chain/contract/topic0 prefix.

**Cause:**

- The aggregate CLI exposes only `--expected-topic0`, not expected topic1/2/3 policy (`tools/reactive/cli.py:65-75`).
- Replay constructs an external expected filter containing only origin chain, origin contract, and topic0 (`tools/reactive/report.py:648-660`).
- Aggregate `active_matches` checks only those three fields (`tools/reactive/report.py:771-788`). `Monitor.subscriptions` checks only fields present in that partial expectation (`tools/reactive/monitor.py:381-391`). A nonzero topic1/2/3 therefore has no canonical-policy comparison.

**Exact reproduction:** fresh result key `noncanonical_topic1`.

1. Start with the healthy seven-component fixture.
2. Change only the active raw subscription's `topic1` from `any` to `0x9999999999999999999999999999999999999999999999999999999999999999`; retain the canonical chain, emitter, topic0, and topic2/3 wildcards.
3. Run the actual seven component CLI commands and actual aggregate path with every currently exposed reviewed policy input. The subscription command supplies origin chain, origin contract, and topic0, as the retained end-to-end helper does.
4. Observed: **all seven component exits `0`; aggregate exit `0`, mode `synthetic`, verdict `OK`, `findings=[]`, empty stderr**. The authenticated active subscription topics are `[0x66…66, 0x99…99, any, any]`.

**Impact:** the monitor can certify an over-narrowed, noncanonical subscription as healthy. Such a deployment can miss intended Cron100 events and is not the reviewed armed lane. The global offline provenance gate prevents this result from becoming live `OK`, but it does not make the synthetic acceptance oracle correct. Severity is IMPORTANT because the false acceptance concerns the core subscription/availability relation, not only auxiliary attempt history.

**Required repair:** make the complete reviewed six-field filter mandatory for aggregate acceptance, including exact topic1/2/3 expectations. For the reference Cron100 lane, require all three to be `any`; if other lanes need exact indexed topics, bind those values explicitly rather than dropping them. Replay the complete external policy and add actual-CLI negative controls for each of topic1, topic2, and topic3. Update the README and freeze a new manifest for fresh specification and quality/security review.

### MINOR-01 — A zero request key is accepted even though the adapter always rejects it

**Requirement:** the actual adapter executes `if (requestKey == bytes32(0)) revert ZeroRequestKey();` (`protocol/src/reactive/EnsembleReactiveAdapter.sol:93-99`). A zero key therefore cannot identify the successful keeper callback relation represented by the healthy fixture.

**Cause:** `validate_hash32` checks only 32-byte hexadecimal shape (`tools/reactive/canonical.py:130-133`). Callback normalization retains a zero key (`tools/reactive/monitor.py:191-207`), and aggregate policy validation/comparison does the same (`tools/reactive/report.py:725-726,920-923`). Neither path rejects the domain-invalid zero value.

**Exact reproduction:** fresh result key `zero_request_key`.

1. In the healthy fixture, set both the origin-trace callback and Reactive-trace callback `requestKey` to `0x0000000000000000000000000000000000000000000000000000000000000000`.
2. Run all seven actual component commands, then aggregate with `--expected-request-key` set to that same zero value and every other reviewed policy input unchanged.
3. Observed: **all seven component exits `0`; aggregate exit `0`, mode `synthetic`, verdict `OK`, `findings=[]`**. The report policy retains the zero expected request key.

**Impact:** an impossible callback identity can satisfy the monitor's request-identity gate. This is MINOR under the current boundary because the result remains synthetic and no live deployment is authenticated; it is not evidence that the onchain adapter accepted a zero key.

**Required repair:** reject zero observed and expected request keys before component or aggregate acceptance. Add direct normalization, actual component CLI, and rehashed aggregate negative controls. Keep ordinary nonzero mismatch controls unchanged.

### MINOR-02 — Missing source block hashes still produce an accepting origin/Reactive relation

**Requirement:** exact cron evidence includes block number and block hash (`verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md:416`), and source block-hash replacement/reorg must produce explicit failure rather than applied acceptance (`docs/agents/REACTIVE-IMPLEMENTATION-02.md:567`). Missing required evidence must not become success.

**Cause:** origin normalization maps an absent `sourceBlockHash` to `None` without a finding (`tools/reactive/monitor.py:538-560`), and Reactive origin normalization likewise permits `blockHash=None` (`:154-177`). Aggregate block comparison runs only when both hashes are non-null (`tools/reactive/report.py:878-883`). There is no complementary missing-hash `UNAVAILABLE` finding, so two absent values bypass the relation entirely.

**Exact reproduction:** fresh result key `missing_source_block_hashes`.

1. Start with the healthy fixture and delete `trace_origin_event.data.sourceBlockHash` and `trace_reactive_tx.data.origin.blockHash`.
2. Leave transaction hash, log index, source block number, source finality, timestamps, callbacks, receipt, and all policy inputs unchanged.
3. Run the actual seven-component and aggregate CLI path.
4. Observed: normalized `source_block_hash=null` and Reactive `origin.block_hash=null`; **all seven component exits `0`; aggregate exit `0`, mode `synthetic`, verdict `OK`, `findings=[]`**.

**Impact:** the report accepts a relation without the block-hash evidence needed to bind and compare the origin's canonical block. Omitting both hashes also suppresses the existing mismatch control. The present result is synthetic only, so no live reorg acceptance is claimed; the defect is in the acceptance oracle's fail-closed handling of partial evidence.

**Required repair:** for an accepting post-deployment relation, require a non-null origin source block hash and a non-null Reactive origin block hash, require exact equality, and make either missing value `UNAVAILABLE`. Add actual-CLI cases for origin-only missing, Reactive-only missing, and both missing, while retaining the existing mismatch/reorg negative controls.

## Deterministic synthetic reports

Each retained sequence executed all seven component commands and the aggregate twice in disjoint run roots. Report and summary bytes were identical across runs.

| Case | Verdict/mode | Delay evidence | Report SHA-256 | Summary SHA-256 |
|---|---|---|---|---|
| Same chain `1301 -> 1301` | `OK` / `synthetic` | `delay_blocks=10`, `delay_seconds=null` | `f57b8f3906e49bf522a7f826be40d6dc410ec24e8ca0ae385598dc80887b2181` | `0d6cc1aa84de937ecd066a600d38407ad9ffed2593c1ae6751e7114c7348f1df` |
| Lasna `5318007 -> 11155111` Ethereum Sepolia | `OK` / `synthetic` | `delay_blocks=null`, `delay_seconds=10` | `bfd38ba722ac31e0bea2134aa79281519e2c79a35a069426687075e9478ac0a3` | `6d19a8f5db570c4aaba28be132fe915cc43fb424ef5fe88370e6f0cce020aee3` |

These baseline hashes reproduce the prior reports exactly. They do not override the new negative probes above.

## Retained controls and rejected candidates

- Full seven-component live relabelling returns exit `3`, `UNAVAILABLE`, mode `offline-internal-consistency`; no offline path produced live `OK`.
- Rehashed terminal RPC ID 2 and MCP exit status 1 return exit `2`. Valid MCP busy, JSON-RPC busy/limit, and HTTP 429/503 retries preserve ordered attempts and terminal success.
- Origin chain/contract/topic0 and callback-proxy policy removal fail closed. RC/sender/proxy/recipient/request-key mismatch controls, decoded identity, numeric debt plus separate debt-clear, and exact keeper signature checks remain enforced, subject to the zero-key exception in MINOR-01.
- `finalized=102`, `latest=101` produces destination and aggregate `UNAVAILABLE` with `finalized=null`. Same-height hash conflict, receipt reorg, nonfinal, and reverted-transaction controls remain green.
- Cross-chain block subtraction remains prohibited. Missing seconds policy/timestamps is unavailable, timestamp regression fails, excess delay warns, and the exact Lasna-to-Ethereum 10-second boundary accepts only synthetically.
- Descriptor-contained input reads reject symlinked parents/ancestors/evidence directories/final files and non-regular files. Replacement-after-open reads the authenticated descriptor bytes.
- First, second, and manifest replacement failures preserve the prior result/summary/manifest bundle and leave no temporary files in the exercised fault model.
- Secret-URL canaries remain undisclosed, read-only RPC methods remain allowlisted, the local timeout descendant did not survive, and the synthetic environment canary was absent from the child environment.
- Bridge accounting and value conservation remain `NOT_APPLICABLE`; this read-only monitor invents no value flow.

Source inspection and the retained probes did not establish an additional false-success path for contradictory destination heads, terminal transport envelopes, debt/signature handling, descriptor reads, atomic rollback, URL rejection, or process cleanup. Those controls do not mitigate the three independently reproduced findings.

## Synthetic/live boundary and next decision

No EnsembleLP RC, adapter, active subscription, callback, destination receipt, finality, deployment runtime, or Hook state transition was authenticated. **Live acceptance remains `UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION`.** Every accepting result in this review is explicitly synthetic harness evidence. No real-server response compatibility, DNS/redirect behavior, deployment runtime authorization, or Hook semantics were tested.

**Next gate:** repair IMPORTANT-01 and MINOR-01/02, add the real-path negative controls, freeze a new source/test/README manifest, rerun the complete suite plus all retained and new probes, and obtain fresh specification then quality/security acceptance. This candidate must not support G5/G6 or live monitor acceptance.
