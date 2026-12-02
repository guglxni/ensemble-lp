---
document: hook-10-reactive-monitor-repair-05
status: IMPLEMENTED_LOCAL_SYNTHETIC_VERIFICATION_PASSED
worker_model: gpt-6-astra
independent_review: NOT_PERFORMED_FRESH_SPECIFICATION_AND_QUALITY_REVIEWS_REQUIRED
live_inputs_used: false
live_monitor_acceptance: UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION
---

# HOOK-10 monitor repair05 execution receipt

## Scope and disposition

Resumed the preserved partial repair05; did not restart/discard it. Changes are confined to `tools/reactive/**` and this new receipt. No Git commands/state edits, live MCP/RPC/network calls, Forge/Anvil, wallets/Keychain, signing, deployment, broadcast, publication, or submission were used. No secrets were requested or printed. Existing transport/evidence/canonical behavior was retained.

Quality03's complete-topic, zero-key, and missing-source-hash findings now have implementation controls and exercised regressions. This is an implementation receipt, not independent specification/security approval. No live deployment is authenticated.

## Initial RED and preserved work

The first discovery command used `-s tools/reactive -p 'test_monitor_repair05.py'` and collected zero tests (exit 5); it is not coverage. Corrected discovery to `tools/reactive/tests` immediately. The preserved focused file then ran 7 tests with 3 failures (including imported CliTests cases): healthy aggregate fixtures omitted expected topic1/2/3, and two negative assertions inspected helper assertion text rather than actual CLI results. Initial full discovery ran 128 tests and reported 21 failure entries, including subtests. Logs are retained at `tools/reactive/repair05-initial-tests.log`.

After repairing the test harness, the focused RED ran 9 tests with 15 failure entries (subtests included): missing aggregate event-policy enforcement, implicit CLI wildcard defaults, accepted zero request keys, and missing source-hash acceptance. See `tools/reactive/repair05-red.log`. A separate source-binding RED ran 1 test with 24 failing subcases across origin/Reactive receipt, log, block, and finality mutations; see `tools/reactive/repair05-source-red.log`.

No existing named negative test was deleted. The repair05 import now uses module aliases rather than importing a TestCase into discovery; remaining inherited discovery repetitions are disclosed below. Existing healthy fixtures were migrated with explicit topic policy and complete source evidence, preserving their intended negative behavior rather than accepting an earlier unrelated rejection.

## Implemented behavior

- Complete reviewed six-field origin policy: chain, contract, topic0/1/2/3. Partial individual CLI policy is invalid input; missing aggregate policy is UNAVAILABLE. No omitted indexed topic silently defaults to `any`.
- Subscriptions compare the complete vector. Trace-origin, trace-reactive and decode-callback retain full event chain/emitter/topic evidence and expected policy. Schema validation, successful raw-evidence replay, and direct aggregation enforce the same policy. Fully rehashed self-consistent alternate subscription policy cannot replace the externally supplied reviewed policy.
- Reference Cron policy is `[exact topic0, any, any, any]`, requiring a one-topic observed event. Other reviewed exact indexed positions must exist and match. The all-wildcard indexed policy intentionally denotes the no-indexed-argument Cron lane, not a generic event-count wildcard. README makes this limitation explicit.
- Zero observed request keys fail callback normalization as malformed MCP evidence (UNAVAILABLE); zero expected and stored normalized keys are invalid input. Existing nonzero mismatch controls remain.
- Both origin source hash and Reactive-origin source hash are mandatory and must agree. Origin-only missing, Reactive-only missing, and both missing yield UNAVAILABLE through the actual seven-component aggregate.
- Added strict retained `sourceEvidence` / normalized `source_evidence` envelopes on origin and Reactive-origin records. Each binds the source transaction, receipt status, exact unremoved log identity/emitter/topics, receipt block number/hash, canonical block/timestamp, latest head and finalized head. Missing envelopes are UNAVAILABLE; inconsistent receipts/blocks/logs, reverted receipts and nonfinal sources fail; inconsistent heads are UNAVAILABLE. Cross-trace canonical source blocks must agree. Schema, replay and direct aggregate paths enforce these relations.
- Source evidence is still MCP diagnostic replay evidence, NOT independent RPC provenance or proof that the Reactive execution transaction itself finalized. The envelope is a new local evidence contract; actual server support/acquisition remains a live gate. README documents the exact fields and this boundary. No network collection capability was added.
- Repair04 HTTP-200/non-JSON SERVER_BUSY/RPC_LIMIT_REACHED metadata remains rejected. Bounded-JSON subprocess tests assert exact integer/nesting parser messages with empty stderr, so path guards cannot masquerade as parser coverage.

## Final commands and actual results

Working directory: `/Users/aaryanguglani/Projects/ensemble-lp` (no symlink ancestors).
Declared launcher: `python3`; resolved executable: `/usr/local/bin/python3`; Python `3.12.6`.

Executed in this order with `&&`, so no later success masks an earlier failure:

```bash
mkdir -p tools/reactive/repair05-evidence
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/reactive/tests -p 'test_monitor_repair05.py' -v > tools/reactive/repair05-evidence/focused.log 2>&1
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.reactive.tests.test_monitor_repair03.CanonicalBoundaryRepair03Tests tools.reactive.tests.test_monitor_repair03.AggregateTransportRepair03Tests.test_impossible_rpc_metadata_retries_are_rejected_by_aggregate -v > tools/reactive/repair05-evidence/repair04.log 2>&1
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/reactive/tests -v > tools/reactive/repair05-evidence/full-suite.log 2>&1
PYTHONPYCACHEPREFIX=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair05-pycache python3 -m compileall -q tools/reactive
PYTHONDONTWRITEBYTECODE=1 python3 -m tools.reactive.tests.run_repair05_evidence --output /Users/aaryanguglani/Projects/ensemble-lp/tools/reactive/repair05-evidence/deterministic > tools/reactive/repair05-evidence/deterministic.log
```

| Gate | Observed result | Exit |
|---|---|---|
| Focused repair05 | 17 run/passed, 0 failures/errors/skips; 76.713s | 0 |
| Focused repair04 retention | 3 run/passed, 0 failures/errors/skips; 0.793s | 0 |
| Complete unittest discovery | 138 executions passed, 0 failures/errors/skips; 81.127s | 0 |
| compileall | Silent success; cache redirected to scratch | 0 |
| Deterministic real CLI runner | 32 subprocess commands, all exit 0; four seven-component+aggregate sequences | 0 |

Programmatic parsing of full-suite output counted exactly 138 `... ok` lines and 134 distinct displayed test IDs; four repeated IDs come from existing imported TestCase discovery. Module aliases also mean distinct module IDs can cover the same source test. These are execution counts, not a claim of 138 unique behavioral scenarios. Repair05's 17 focused tests are distinct methods, many containing multiple mutation subcases.

### Deterministic synthetic reports

Two disjoint run roots per lane; canonical report and human summary bytes matched exactly. Each report contains seven components, no findings, verdict OK and mode synthetic.

| Lane | Delay evidence | Report SHA-256 | Summary SHA-256 |
|---|---|---|---|
| 1301 -> 1301 | blocks=10, seconds=null | deff57c6f7ad0221e9ca3b6b39a946328151ec7ae84f431aed39b7cf4c32aba3 | 83788f0114a718c32f4522404df6d9f788467240191c89967d06c237fd001544 |
| 5318007 -> 11155111 | blocks=null, seconds=10 | 06652c2be7fc6dbb08425b678b96ec6cba0965c98b3ab58f343079e6ec8215f2 | 171d206c7aa027b1871c11c4ecbbad2a268f0da055116a614cf9365ed50aaa19 |

Retained reports under `tools/reactive/repair05-evidence/deterministic/`:

- same-chain-one/run-wshnydo5/result.json
- same-chain-two/run-o_pw_sl_/result.json
- lasna-ethereum-one/run-81a5fii0/result.json
- lasna-ethereum-two/run-uu32__fk/result.json

All component manifests, raw request/response/metadata files, summaries and fixtures are retained alongside them. `deterministic-results.json` records all 32 exact subprocess argument vectors and exits; its SHA-256 is `ee334e39511e0dd32460faeb2164ce6bc4c7c81c48eaac03b55270c10fde17ff`. This runner index includes output paths and therefore is not itself a location-independent deterministic oracle; the report/summary bytes above are.

### Execution log SHA-256

```text
5cc4d0e8189370fdb0690583e188ac13844e045d46435e1ed3980986c0005a15  tools/reactive/repair05-evidence/deterministic.log
9497ceab01ec32f541a1a92fd714dd4c6d313c2260b215d8847aca72056b2221  tools/reactive/repair05-evidence/focused.log
6a56b837aec8dab972cfc8b97e3a65acdcb4dc471009743ca42a2982e2c997c5  tools/reactive/repair05-evidence/full-suite.log
8357783a1b27647c3efd57ec781f6658d4dd03fab0c764c05db925efa6e40842  tools/reactive/repair05-evidence/repair04.log
```

## Candidate source/test/README SHA-256 inventory

18 files, computed after final execution; includes unchanged foundations for a complete scoped candidate inventory. No existing verification manifest was changed. This receipt does not claim to replace the coordinator's next frozen review manifest.

```text
6e9a653e3f7bc885056e04dd7d7a21c205eca5178a6bf02f4b1cbc48ef339b65  tools/reactive/README.md
802472035bbdcf2a29d8c2bbc4ee3aa368aaf3bac4986bd7cab9bd36a28b9b08  tools/reactive/__init__.py
935a1c1166b0c1ea35a82256345000bf2c73ded718d77773bc27a71ecce28f7d  tools/reactive/__main__.py
21eef5583a2849492b2cb4ab2ece17e7409ca5e957b7f47834db24a983d25a0e  tools/reactive/canonical.py
590af1292dbda3a0a5bad907a66372a87f183875dfa8a5b1344582a10feedcc9  tools/reactive/cli.py
1a7b88448bcb481d93fb837c2f809954b4b653d87994e358d7cbe2b731f9a6e0  tools/reactive/evidence.py
9d73191695932df52a9b6f87db024f9c10d912830e2ba48e61823e8e3eb774d7  tools/reactive/monitor.py
313df3806d41bba1a6dc4ccd085b9f0a2eb65c6b1e34bca438a9e704222c8432  tools/reactive/report.py
edda5e3c421a5da67167461d024b5152869c93e40ea1e427b4615bec156f214a  tools/reactive/tests/run_repair05_evidence.py
b8095467961b7f56627fe64c5babb15bab873fce2c2f32182273a5231a53eea6  tools/reactive/tests/test_canonical_evidence.py
1c4eba7f2fdd5fa5e5e9498971b6060d5c57dadba42db071207d0e7791427ea6  tools/reactive/tests/test_cli_report.py
dab7c8158db1a294a17670d5aade12f39d32c2600dcfb1e1396153bfc158d14b  tools/reactive/tests/test_monitor.py
62c2c72c569401b517d5a540e7a3792985b43ebe68e9da1f347c121a0a601467  tools/reactive/tests/test_monitor_repair.py
634405f52e71e29dcafe8e034f4655de77e7880bedb14ee212e0b1fd60019fd9  tools/reactive/tests/test_monitor_repair03.py
16b338cab143e13860336256c221c6d6b5d9490f59abc351c4acd9ffe4293762  tools/reactive/tests/test_monitor_repair05.py
1b38dc536c8107f93a75ed47e04e7e26448e367a96d803df39cc4eea19e2d115  tools/reactive/tests/test_regressions.py
d6311cd83e2a1f86f6cc5a297aef01609bd64effabd7a44923f1403c9e4ea236  tools/reactive/tests/test_transport.py
a0f5d2a8bc72c20410a7dd1929aed4c3a323e97815255085697617e5299a9e97  tools/reactive/transport.py
```

## Remaining acceptance gates

1. Fresh independent specification review, then fresh quality/security review of these exact bytes and the additional source-evidence contract. No approval is claimed here.
2. Coordinator freeze of a new manifest and independent reproduction; prior manifests/reviews were not edited.
3. Actual MCP schema compatibility, source-evidence acquisition, and trusted live collector/provenance. Retained diagnostic envelopes and local rehash/replay are internal consistency only, not chain consensus or cryptographic live provenance.
4. Authenticated deployed RC/adapter identities, runtimes/immutables, active exact subscription, genuine cron and Reactive execution receipts, source canonical blocks/finality, callback records, independent destination receipt/finality, and reviewed delay policy.
5. Supplemental adapter/Hook state, scoring/occupancy, recovery/idempotence and no-value-transfer evidence required by the integration design. No G5/G6, live monitor, deployment or submission acceptance follows from synthetic OK.
