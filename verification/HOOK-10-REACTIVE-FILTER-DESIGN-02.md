---
document: hook-10-reactive-filter-design-02
date: 2026-12-03
status: APPROVED BY USER (see HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md); INDEPENDENT REVIEWS: verification/HOOK-10-REACTIVE-FILTER-SPEC-REVIEW-01.md and verification/HOOK-10-REACTIVE-FILTER-QUALITY-REVIEW-01.md
supersedes: docs/agents/REACTIVE-IMPLEMENTATION-02.md section 3.9 cron-log checks (only those)
---

# HOOK-10 Reactive filter design 02

## Decision

Correct only the Cron100 log-shape check inside `EnsembleEpochReactive.react()` so it matches what Reactive Lasna actually delivers. No other behavior changes.

## Real log shape (re-derived from retained evidence)

| Source | Evidence |
|---|---|
| Cron tx `0xf2cf8f1a...d713`, block 9804500, log index 2 | `topics = [0xb49937fb...3c70, 0x...959ad4]`, `data = 0x` (retained in `deployments/reactive/diagnosis/cron100-record-vs-react-filter.json`) |
| Reactive tx `0x7e8b1471...05c`, block 9804501 | Calldata `trigger(address rc, LogRecord)` (`0xcebbda8d`). Decoded record: `chainId 5318007`, `contract 0x...ffffff` (= `0x...fffFfF`), `topic0 Cron100`, `topic1 0x959ad4 = 9804500`, `topic2 = topic3 = 0`, `blockNumber 9804500`, `opCode 2`, `logIndex 2`, `data.length 0` |
| Reactive MCP `trace_origin_event` (blocks 9804400, 9804500) | `REACTED_NO_CALLBACK`, `topicCount: 2` |
| Reactive MCP topic0 registry | `Cron100(uint256 indexed number)` |

Conclusions: `opCode` is the topic count (2: topic0 plus the indexed block number); the cron "number" is the **indexed** `topic1` and equals the record's `blockNumber`; the payload is empty. The retained documentation capture that says the number is non-indexed `data` is wrong for this network.

## Exact filter, old vs new

Unchanged: the caller check (`onlySystem`), the early returns for unset callback, paused/unsubscribed and exhausted budget, the subscription itself (RC-owned, topic0 Cron100, three `REACTIVE_IGNORE` wildcards for topic1..3), the request key, the callback payload, gas and event.

| Check | Old (frozen 02) | New |
|---|---|---|
| `chainId == LASNA_CHAIN_ID` | yes | yes |
| `contractAddress == CRON_EMITTER` | yes | yes |
| `topic0 == CRON100_TOPIC_0` | yes | yes |
| `opCode` | `== 1` | `== 2` |
| `topic1` | `== 0` | `== blockNumber` (the cron tick's block; replaces the data check) |
| `topic2`, `topic3` | `== 0` | `== 0` |
| `data` | `length == 32` and decodes to `blockNumber` | `length == 0` |

Strictness is kept: every field of the real shape is pinned, and the superseded shape is now explicitly rejected (a record with `opCode 1`, `topic1 0` and 32-byte data returns without a callback). The block number the RC binds into `requestKey` is `logRecord.blockNumber`, which the new filter requires to equal the emitter's indexed value, so the tick's identity is cross-checked between two fields of the record. Both fields come from the system contract, so this is a consistency check, not independent authentication; authenticity rests on `onlySystem`, the emitter address and `topic0`.

The filter still returns instead of reverting on a mismatch (a reverted `react()` is charged, spec 3.9).

## What stays frozen

Adapter authorization and replay protection, selector `0xeecbeb07`, the callback gas limit (`600000` when this record was written; raised to `2550000` by the separate gas decision, HOOK-10-REACTIVE-GAS-DESIGN-03), role limits to `requestClose()` / `finalizeManual()`, `requestKey` fields, owner `setCallback`/`pause`/`resume`, request budget, debt cover, and payment bounds. Their tests are unchanged and must stay green.

## Adversarial cases (each has a named test that must return without a callback and without consuming budget, unless marked)

- wrong chain ID; wrong emitter; wrong topic0
- wrong opCode: 0, 1, 3
- missing or extra topics: `topic1 = 0`; `topic1 != blockNumber` (both below and above); `topic2 != 0`; `topic3 != 0`
- non-empty data: 1 byte, and the superseded 32-byte block-number payload
- the superseded whole shape (`opCode 1`, `topic1 0`, 32-byte data)
- paused / unsubscribed; callback unset; budget exhausted
- non-system caller reverts `NotAuthorized` (unchanged)
- replay: the exact captured record delivered twice yields the identical request key (adapter replay protection decides; unchanged)
- positive: the exact decoded bytes captured from block 9804500 request one callback with the unchanged payload and key derivation

## Consequences

- The deployed first RC/adapter pair cannot be repaired (immutable sender, one-time `setCallback`); it stays paused as retained failure evidence. A new RC, a new adapter and a new epoch are deployed.
- `docs/agents/REACTIVE-IMPLEMENTATION-02.md` sections 3.5, 3.9, 5.1 and 6 are amended in place to the new filter; the original text is preserved by git history and this record.
- Gas of the exact-tick path changes only by the removal of the data decode; it is re-measured by the existing gas test.

## Residual risks and historical artifacts

- A strict filter fails silently (and the tick is still billed) if Lasna ever changes the event shape again. The real-callback testnet run is the canary; the exact captured record is a regression test.
- Artifacts that describe the superseded shape are kept unchanged as historical records: `docs/agents/REACTIVE-IMPLEMENTATION.md` (v1, superseded by 02), the retained MCP plan/template captures under `verification/reactive-mcp/keeper/`, and the dated reviews `HOOK-10-REACTIVE-QUALITY-REVIEW-ASTRA.md` and `HOOK-10-REACTIVE-SPEC-REVIEW.md`. None is a live specification.
- Mutation coverage: the cron-filter vectors are asserted per vector (labelled) in `test_malformedOrMismatchedCronLogsReturnWithoutCallback`; the spec's mutation table (section 7) gains the row "weaken any cron-filter check (opCode, topic1, data length)" whose test is that vector test.
