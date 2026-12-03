---
document: hook-10-reactive-filter-spec-review-01
date: 2026-12-03
reviewer: independent subagent
subject: commit d2e8d03 (parent ed37ccf), react() Cron100 log-shape filter in EnsembleEpochReactive
verdict: ACCEPT_WITH_FINDINGS
blockers: 0
majors: 1
---

# HOOK-10 Reactive filter fix: independent specification review 01

Scope: specification compliance of the user-approved change that corrects only the Cron100 event-shape filter in `EnsembleEpochReactive.react()`. Read-only review. No source, test or spec file was edited, no commit was made, no transaction was sent, no keystore, Keychain or `~/.ssh` path was touched. The only write inside the repo is this file. A mutation experiment was run on a copy under `/tmp` (outside the repo) and deleted afterwards. `git status --short` was empty before this report was written.

## Verdict

**ACCEPT_WITH_FINDINGS.** The Solidity change is minimal, matches the real Lasna Cron100 record exactly, and every check in it is killed by at least one test (mutation-verified). The adapter, types and interfaces are byte-identical to `ed37ccf`. One **major** finding sits outside the Solidity: the offline Reactive monitor (`tools/reactive/monitor.py`, `tools/reactive/README.md`) still encodes the old one-topic Cron100 shape and rejects the real event, which will break evidence aggregation for the redeployed run unless fixed or consciously waived. No blockers.

## Files reviewed (sha256, working tree at HEAD d2e8d03, clean)

| File | sha256 |
|---|---|
| protocol/src/reactive/EnsembleEpochReactive.sol | ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c |
| protocol/src/reactive/EnsembleReactiveAdapter.sol | b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab (== ed37ccf) |
| protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol | 17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed (== ed37ccf) |
| protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol | 01bd38343e951f23bc770cbb3368c972ed97613402d2a8b47c65a53b2bd0f085 (== ed37ccf) |
| protocol/src/reactive/types/ReactiveKeeperTypes.sol | 362ebc68b6d8169b92529a6a34c9297f37545b6e690b790318a811b73dac64a6 (== ed37ccf) |
| protocol/test/reactive/EnsembleEpochReactive.t.sol | 995412ae5faa65b379ecd18d2cec4fd537394c461d636e9d3570fd6e2778f3b1 |
| protocol/test/reactive/ReactiveKeeperFuzz.t.sol | bd62b877a5746f17be6f5e041abc331aa6dc79615078fcf8482291551a58b1c9 |
| docs/agents/REACTIVE-IMPLEMENTATION-02.md | 8ae8901b7778b6434fd99908715b2613a2cb6eb014c595ae0582d2bed8e70ebd |
| verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md | 5d71684be455618e62e7c41be5834905ca96e183477bc9e9728529e0cebc70aa |
| verification/HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md | 3857f4b1800304d5238375b21eb78c8a00d069b65dd5e707ae8c66f27583ae7d |
| verification/reactive-filter-fix/green-results.md | 4185805da5a08eecdb2aed40a484254d76723a0ca88f38457fce2204e8e7a26a |
| verification/reactive-filter-fix/red-EnsembleEpochReactive.log | 7060312ee509ce01a608974e279e2a53ecb5ae36e11a862c73517f725e9e7b8e |
| tools/reactive/monitor.py (reviewed for finding 1) | 9d73191695932df52a9b6f87db024f9c10d912830e2ba48e61823e8e3eb774d7 |

Old `EnsembleEpochReactive.sol` at `ed37ccf`: sha256 `05fa525ef8518fe0a5ebd77a5f4ddf5eb786465eaff4367c43c30201cd3b81bd`. The sha256 values of the RC source, the two test files match those recorded in `green-results.md`.

## Commands run (all from `/Users/aaryanguglani/Projects/ensemble-lp` unless noted)

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | `git diff ed37ccf d2e8d03 --stat` | 0 | 12 files; src change is only `protocol/src/reactive/EnsembleEpochReactive.sol` (+5/-3) |
| 2 | `git diff ed37ccf d2e8d03 -- protocol/src docs` | 0 | reviewed in full (see Q2, Q4) |
| 3 | `git diff ed37ccf HEAD --stat -- protocol/src protocol/test` | 0 | only RC source + the two reactive test files |
| 4 | per-file `git show ed37ccf:<f> \| shasum -a 256` vs working tree, for adapter, 2 interfaces, types | 0 | all four SAME |
| 5 | `cast tx 0x7e8b1471...05c input --rpc-url https://lasna-rpc.rnk.dev/` | 0 | live calldata, decoded below |
| 6 | `cast logs --from-block 9804500 --to-block 9804500 --address 0x0000000000000000000000000000000000fffFfF --rpc-url ...` | 0 | three logs, Cron100 has 2 topics, `data 0x` |
| 7 | `cast logs --from-block 9804000 --to-block 9804999 --address <cron> <Cron100 topic0> --json` + python decode | 0 | 10 ticks, all `topic1 == blockNumber`, 2 topics, `data 0x` |
| 8 | `cast keccak "Cron1(uint256)"`, `"Cron10(uint256)"`, `"Cron100(uint256)"` | 0 | Cron100 = `0xb49937fb...3c70` (matches constant); the other two match logIndex 0 and 1 of the same tx |
| 9 | `forge test --offline --match-path 'test/reactive/*'` (cwd `protocol/`, sandbox disabled) | 0 | **59 passed, 0 failed, 0 skipped** (Adapter 20, EnsembleEpochReactive 21, Integration 13, Fuzz 5) |
| 10 | Mutation run on a `/tmp` copy of `protocol/` (11 mutants of the filter, sandbox disabled); baseline in the copy re-verified GREEN (59 passed, source sha256 `ae2cf3cc...ea5c`) | 0 | 11 of 11 killed (table in Q3); temp directory removed |
| 11 | `python3` call of `tools.reactive.monitor.event_policy_finding` with the real 2-topic Cron100 event | 0 | returns `ORIGIN_EVENT_FILTER_MISMATCH / FAIL` (finding 1) |
| 12 | `rg` sweeps for `opCode`, `non-indexed`, `data.length`, `abi.decode(data`, `topic1`, `opCode 1` over docs/, verification/, tools/, protocol/, README | 0 | results in Q4 |

Note on command 10: the first attempt of the mutation script was interrupted mid-run and left one mutant in the temp copy; I discarded those results, re-copied the source from the repo (hash verified), re-ran the baseline, and only the second run is reported.

## Question-by-question

### 1. Does the new filter exactly match the real Cron100 shape? **PASS**

Filter (`protocol/src/reactive/EnsembleEpochReactive.sol:149-154`): return unless `chainId == LASNA_CHAIN_ID` (5318007), `contractAddress == CRON_EMITTER`, `topic0 == CRON100_TOPIC_0`, `opCode == 2`, `topic1 == blockNumber`, `topic2 == 0`, `topic3 == 0`, `data.length == 0`.

Independent derivation (not taken from the design doc):

- Live calldata of Reactive tx `0x7e8b1471...05c` (selector `0xcebbda8d`, `trigger(address,(uint256,address,uint256,uint256,uint256,uint256,bytes,uint256,uint256,uint256,uint256,uint256))`). Decoded words after the selector: rc `0x1a7cd2b9...0df`; struct offset `0x40`; `chainId 0x512577 = 5318007`; `contractAddress 0x...ffffff`; `topic0 0xb49937fb...3c70`; `topic1 0x959ad4 = 9804500`; `topic2 = 0`; `topic3 = 0`; data offset `0x180` (= 12 head words, correct); `blockNumber 0x959ad4`; `opCode 2`; blockHash `0x1ae92644...3d00`; txHash `0xf2cf8f1a...d713`; `logIndex 2`; data length word `0`. These 15 words are identical to the embedded `_capturedLasnaArguments()` (`protocol/test/reactive/EnsembleEpochReactive.t.sol`).
- Live chain read of block 9804500 on the cron emitter: three logs in one tx, topic0 `Cron1`, `Cron10`, `Cron100` at logIndex 0, 1, 2, each with `topics = [topic0, 0x...959ad4]` and `data = 0x`. Cron100 is logIndex 2, 2 topics, empty data. So `opCode` (topic count) is 2.
- Population check: all ten Cron100 ticks in blocks 9804000..9804999 have number == block number, two topics, empty data.
- Retained MCP evidence agrees: `trace_origin_event` for blocks 9804500 and 9804400 report `topics: 2` / `topicCount: 2`; `validate_subscription` reports `Cron100(uint256 indexed number)`, `indexedCount 1`.
- The same emitter also emits `Cron1` and `Cron10` with identical topic1 and empty data on the same block, so the `topic0` check is what separates Cron100 from them. The subscription already filters on topic0, and the in-contract check is retained.

### 2. Is the diff limited to the filter, and everything else frozen? **PASS**

- `git diff ed37ccf d2e8d03 -- protocol/src` is a single hunk in `react()` (comment + the `if` condition). Nothing else in the file moved.
- Adapter, `IOmniReactiveMinimal.sol` (constants, selector `0xeecbeb07`, `CALLBACK_GAS_LIMIT = 600000`, `OmniLogRecord`, system interface), `IEnsembleEpochKeeperHook.sol`, `ReactiveKeeperTypes.sol`: sha256 identical to `ed37ccf` (command 4). `EnsembleReactiveAdapter.t.sol`, `ReactiveKeeperIntegration.t.sol` and `mocks/` have no diff in the commit.
- Unchanged in `react()`: the first early-return (callback unset, `!subscribed`, `remainingRequests == 0`) at line 146; `requestKey` field list and order (lines 156-174); decrement-before-request; `requestCallbackV_1_0` with `DESTINATION_CHAIN_ID`, `recipient`, `CALLBACK_GAS_LIMIT`, payload `abi.encodeWithSelector(KEEP_EPOCH_SELECTOR, address(0), HOOK, EPOCH, EXPECTED_CONFIG_HASH, requestKey)`; the `EpochCallbackRequested` event; the filter still returns (does not revert) on mismatch; `onlySystem` unchanged.
- `setCallback` / `pause` / `resume` / budget / `pay` / `coverDebt` untouched.
- Net strictness: the old filter checked 8 conditions and the new one checks 8; the only functional change is the shape (opCode 2, `topic1 == blockNumber`, `data.length == 0`). The new `topic1 == blockNumber` replaces the old `data` decode, so the cron block number is still cross-checked against the `blockNumber` that the request key binds.

### 3. Does every adversarial case have a named test that fails if the check is removed? **PASS (with finding 3 on granularity)**

Design-doc cases and covering tests:

| Case | Test |
|---|---|
| wrong chain / emitter / topic0 | `test_malformedOrMismatchedCronLogsReturnWithoutCallback` |
| opCode 0, 1, 3 | same |
| `topic1 = 0`; `topic1` below and above `blockNumber`; `blockNumber` mismatching topic1 | same |
| `topic2 != 0`; `topic3 != 0` | same |
| data 1 byte, 31 bytes, superseded 32-byte payload | same |
| superseded whole shape | `test_supersededShapeNoLongerRequestsCallback` |
| unset callback; non-system caller on the real shape | `test_unsetCallbackAndNonSystemCallerOnRealShape`, `test_reactRejectsNonSystemCaller` |
| paused / unsubscribed | `test_pauseUnsubscribesAndStopsCallbacks` |
| budget exhausted | `test_unsetAndExhaustedConfigurationsReturnWithoutCallback` |
| exact replay yields identical key | `test_replayOfCapturedRecordYieldsIdenticalRequestKey` |
| positive: captured block 9804500 record | `test_capturedRealLasnaCron100RecordRequestsCallback` |
| positive fuzz of the real shape; fuzz oracle for the filter | `testFuzz_realCron100ShapeAlwaysRequestsOneCallback`, existing fuzz test with updated oracle |

Mutation test (on a temp copy, each mutant applied alone to the verified-identical source, full `test/reactive/*` run):

| Mutant | Killed by |
|---|---|
| remove `chainId` check | `test_malformedOrMismatchedCronLogsReturnWithoutCallback` |
| remove emitter check | same |
| remove `topic0` check | same |
| remove `opCode` check | same |
| `opCode != 2` -> `opCode > 2` (accept 0, 1) | same |
| `opCode != 2` -> `opCode < 2` (accept 3) | same |
| remove `topic1 == blockNumber` | same |
| remove `topic2` check | same |
| remove `topic3` check | same |
| remove `data.length` check | same |
| `data.length != 0` -> `data.length > 32` | same |

11 of 11 killed. Every mutant is killed, but always by the single aggregated negative test (finding 3). The positive/RED tests and the fuzz oracle give independent coverage of most of these as well.

### 4. Are the spec amendments accurate, complete and limited? Any residue of the old shape? **PASS for the spec; CONCERN for surrounding artifacts (findings 1, 2)**

Spec `docs/agents/REACTIVE-IMPLEMENTATION-02.md` (diff `ed37ccf d2e8d03`, 15 lines changed):

- Section 3.5 (line 198): now says `opCode` is the topic count, Cron100 has two topics, `opCode == 2`, block number is indexed `topic1`, empty `data`. Accurate against Q1 evidence.
- Section 3.9 (lines 291-299): checklist is `opCode == 2`, `topic1 == blockNumber`, `topic2/topic3 == 0`, `data.length == 0`, plus the unchanged chain/emitter/topic0 lines; adds an amendment note that names the design and decision records. Accurate, complete, and keeps the "do not revert as a log filter" sentence.
- Section 5.1 item 5 (line 515): wrong chain/emitter/topic/opCode/data/topics return without callback, includes the superseded shape, and the captured block 9804500 record requests a callback. Matches the tests.
- Section 6 Cron decoding row (line 564): opCode 0/1/3, non-empty data, `topic1` missing or unequal to `blockNumber`, nonzero `topic2/topic3`, superseded shape. Matches the tests.
- The diff contains no unrelated edits. The section 7 mutation table has no Cron-filter row; that is not required by this defect (note in finding 7).
- `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md`: no statement of opCode, topic1 or data layout; section 6.4 key derivation and section 3 text are independent of the log shape. No change needed. PASS.
- Tests and mocks: the only remaining `opCode = 1` literals are the intentional negative vectors (`EnsembleEpochReactive.t.sol:371`, `_supersededTick`). `MockOmniSystem` does not construct logs. The fuzz oracle was updated.

Residue that still encodes the old shape (swept with `rg` for `opCode`, `non-indexed`, `no indexed arguments`, `data.length`, `abi.decode(...data`):

- `tools/reactive/monitor.py:193-195` and `tools/reactive/README.md:46` require a one-topic Cron100 event ("no indexed arguments"). Reproduced: the real event `[topic0, 0x...959ad4]` returns `ORIGIN_EVENT_FILTER_MISMATCH / FAIL` (command 11). This is **finding 1**.
- `docs/agents/REACTIVE-IMPLEMENTATION.md` (the superseded v1 contract) still says `opCode == 1` / non-indexed data (lines 193, 287-289) without a superseded banner. **Finding 2.**
- Retained MCP plan outputs (`verification/reactive-mcp/plan-ensemblelp-request-close.json:70`, `.../keeper/2026-12-02T091850Z-plan-epoch-keeper-ethereum.json:73`, `.../lasna-testnet/20261202T205003Z_plan_rc_epoch-keeper-ethereum-sepolia.json:74`) say "A Cron event carries one non-indexed uint256 (the block number) in log_.data". These are retained tool output (the source of the original error). They must not be edited, but a pointer is useful (finding 2).
- `verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md`, `...-TESTNET-FINDING-01.md`, `docs/TESTNET.md`, `docs/agents/REACTIVE-MCP.md` mention the old shape only as the described defect. Fine.
- `verification/HOOK-10-REACTIVE-QUALITY-REVIEW-ASTRA.md:182-183` and `HOOK-10-REACTIVE-SPEC-REVIEW.md:88` describe the old filter as accepted. They are dated historical reviews of the pre-fix code; they should not be edited, but readers need to know they are superseded for this filter (finding 2).

### 5. Does the captured block 9804500 record request exactly one callback with the unchanged payload layout? RED-before-GREEN consistent? **PASS**

- `test_capturedRealLasnaCron100RecordRequestsCallback` ABI-decodes the embedded 15-word capture into `(address, OmniLogRecord)`, asserts every field of the real shape (including `opCode 2`, `data.length 0`, `logIndex 2`), calls `react` as SYSTEM, and asserts `requestCount == 1`, `remainingRequests == max - 1`, destination chain, recipient, gas `600000`, and that the payload equals `abi.encodeWithSelector(0xeecbeb07, address(0), hook, epoch, configHash, expectedKey)` where `expectedKey` is recomputed independently in the test (`_requestKey`) from the unchanged field list. I re-derived the same record from the live chain (Q1), so the fixture is the network's record, not spec-shaped.
- Replay: the same record delivered twice produces the same key (`test_replayOfCapturedRecordYieldsIdenticalRequestKey`); the RC does not dedupe, as before, and the adapter's key consumption decides (unchanged behavior).
- RED log (`verification/reactive-filter-fix/red-EnsembleEpochReactive.log`): new tests against the old source, 12 passed / 9 failed. The failures are what the old code would produce: the captured record and exact tick get no callback (`0 != 1`, `log != expected log`), the superseded shape is wrongly accepted (`1 != 0`), and every test that needs a successful `react` to read `_lastRequestKey()` or a decrement fails (panic 0x11 on payload length underflow, "next call did not revert", `0 != 1`). The passing ones in RED (`test_malformedOrMismatched...`, `test_unsetCallbackAndNonSystemCallerOnRealShape`, owner/payment tests) are the expected "old code also rejects those" results. Consistent with the code. Limits of the RED record are in finding 4.
- GREEN (`green-results.md`): hashes match my working tree; I reproduced the 59 tests passing (command 9). I did not re-run the full 347-test suite or `forge build --sizes`; those numbers are the author's claims.

### 6. Can the changed filter pass a non-genuine record or skip a genuine tick? **PASS, residual notes only**

Passing a non-Cron100 record:

- `react()` is `onlySystem`; the system contract (`0x8888...8888`) builds the `LogRecord` from logs it matched against this RC's subscription (`CRON_EMITTER`, `CRON100_TOPIC_0`, wildcards). A log's `address` is the emitting contract, so only code at `0x...fffFfF` can produce `contractAddress == CRON_EMITTER`; `topic0` is the event-signature hash, and the sibling events `Cron1`/`Cron10` have different topic0 (command 8). No caller-controlled input reaches the filter other than through the system contract.
- The loosening is not a loosening of what can be accepted: the old filter pinned topic1 to 0 and the data to a block number; the new one pins topic1 to `blockNumber` and the data to empty. The set of accepted records is a single shape parameterised by one value that the system supplies twice (`topic1`, `blockNumber`). `topic1 == blockNumber` is a consistency check, not an independent authentication (finding 5), because both values come from the system contract; it does bind the key's `blockNumber` to the event's own number, which is useful.
- Forged `blockHash`, `txHash`, `logIndex` are not validated by the filter (pre-existing: they are trusted delivery metadata from the system contract and only feed the key).

Skipping a genuine tick:

- Observed shape is uniform: 10/10 ticks in blocks 9804000..9804999 and the two retained traces match the filter. The `Cron100` number equals the block number at every observed tick; if Reactive ever emitted a number different from the block (not observed), every tick would be skipped silently while still being billed. Strict equality on `opCode` and `data.length` has the same fragility: any future change of the event shape or of how `opCode` is derived makes the RC silently inert. This is inherent to a strict filter and is the very failure that happened on the first run; the mitigation is operational (finding 6).
- Edge: `blockNumber == 0 && topic1 == 0` would pass; unreachable on a live chain and harmless.
- `chainId` is 5318007 for own-chain cron logs (matches the live capture).

## Findings

| # | Severity | Finding | Concrete fix |
|---|---|---|---|
| 1 | **major** | `tools/reactive/monitor.py:193-195` rejects any Cron100 log with more than one topic ("Cron100 has no indexed arguments"), and `tools/reactive/README.md:46` documents "one-topic event". Reproduced with the real event: `event_policy_finding(...)` returns `ORIGIN_EVENT_FILTER_MISMATCH / FAIL`. The monitor's accepting aggregate for the redeployed RC/adapter/new epoch will fail on the genuine cron origin evidence (or force a workaround). Existing monitor tests use `topics: [TOPIC0]`, so they cannot detect this. | Needs explicit owner approval, as the 2026-12-03 decision names only `react()` and its spec/tests. If approved: replace the blanket `len(topics) != 1` rule with a policy-supplied expected topic count (for Cron100: `[topic0, topic1]` where topic1 equals the origin block number), update README line 46, and add a test using the captured 2-topic tick (`topics [0xb49937fb...3c70, 0x...959ad4]`, block 9804500). If not approved: record the waiver in the decision log and do not use the monitor's accepting aggregate for this run. |
| 2 | minor | Superseded or historical artifacts still describe the old shape without a pointer: `docs/agents/REACTIVE-IMPLEMENTATION.md` (v1 contract, `opCode == 1` at lines 193 and 287-289), the retained MCP plan JSONs ("non-indexed uint256 ... in log_.data"), and the dated reviews `HOOK-10-REACTIVE-QUALITY-REVIEW-ASTRA.md:182-183` and `HOOK-10-REACTIVE-SPEC-REVIEW.md:88`. | Add a one-line "superseded for the Cron100 log shape by HOOK-10-REACTIVE-FILTER-DESIGN-02.md" banner to the v1 contract and a note in the filter design doc listing the retained artifacts that are intentionally left unedited. |
| 3 | minor | The design doc promises "a named test" per adversarial case, but wrong chain/emitter/topic0/opCode/topic1/topic2/topic3/data are 15 vectors inside one test with one final assertion. All 11 mutants are killed, but a failure does not say which check regressed, and `_assertIgnoredTick` itself asserts nothing per vector. | Assert `system.requestCount() == 0` and unchanged `remainingRequests` inside `_assertIgnoredTick`, or split into one test per check (opCode, topic1, topic2/3, data, chain/emitter/topic0). |
| 4 | minor | RED evidence is thin: the log lacks the command line, exit code and the hash of the old source it ran against; only `EnsembleEpochReactive.t.sol` was run RED (no RED for the changed fuzz oracle or the new fuzz test); and the negative tests pass under the old code (as expected), so RED does not by itself show they discriminate. | Add exit code, command and old-source sha256 (`05fa525e...81bd` is `ed37ccf`'s) to the RED log header, and reference this review's mutation table (or retain a mutation log) as the discrimination evidence. |
| 5 | note | Design doc line "the identity of the tick is authenticated by two independent fields" overstates: `topic1` and `blockNumber` are both supplied by the system contract. It is a consistency check. | Reword to "cross-checked" in the design doc. |
| 6 | note | Strict equality filters fail silent and billed (the original defect). The fix is right for today's network (10/10 observed ticks), but a future Cron shape change would recur. | Keep the planned real-callback run as the canary; after redeploy, confirm the first Cron100 tick yields `EpochCallbackRequested` before relying on the keeper, and keep the budget cap and `pause()` as the operational brake. |
| 7 | note | The design doc front matter says the independent review is `verification/HOOK-10-REACTIVE-FILTER-REVIEW-*.md`; this report is `HOOK-10-REACTIVE-FILTER-SPEC-REVIEW-01.md`. The spec's section 7 mutation table has no Cron-filter row. | Update the design doc link; optionally add a "weaken a Cron-shape check" row to section 7 pointing at the malformed-log test. |
| 8 | note | Not independently re-run: the full `forge test --offline` (347 tests), `forge build --sizes`, and `forge fmt --check` claimed in `green-results.md`. Their source hashes match mine. | None required for this spec review; the repo-level gate should re-run them. |

## Conclusion

The change does what the user approved and nothing else: the filter now equals the shape the network actually delivers (re-derived from the live calldata, the live logs, and ten consecutive ticks), every other part of the Reactive keeper is byte-frozen, the spec amendments are accurate and limited, and each filter check is exercised by a test that fails when it is removed. Resolve or waive finding 1 before using the monitor to accept the redeployed run; the rest are documentation and test-hygiene items.
