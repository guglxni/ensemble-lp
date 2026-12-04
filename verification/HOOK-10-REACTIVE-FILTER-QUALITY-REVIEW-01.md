---
document: hook-10-reactive-filter-quality-review-01
date: 2026-12-03
reviewer: independent subagent
subject: commits d2e8d03 and 24d0db7 (base ed37ccf, HEAD 24d0db7e9946fab6df6357fcd15164af15061b9c): react() Cron100 filter, tests, monitor compatibility, reactive_lane.py safety read
verdict: ACCEPT_WITH_FINDINGS
blockers: 0
majors: 3
---

# HOOK-10 Reactive filter fix: independent quality and security review 01

Read-only review. I edited no source, test, spec or evidence file, made no commit, sent no transaction, and did not touch keystores, Keychain or `~/.ssh`. Mutation work ran on copies under `/tmp` (outside the repo); both copies were deleted. `git status --short` was empty before and after, and the only repo write is this file.

## Verdict

**ACCEPT_WITH_FINDINGS.**

- The Solidity change (A) is correct, minimal and safe. Every check in the new filter is killed by at least one test, the fixture is byte-identical to the on-chain calldata, storage layout and ABI are unchanged, and gas and size headroom are large. I found nothing in `react()` to block on.
- The monitor (C) does what it claims for the real MCP captures and does not weaken any existing rule. One change does not work end to end: the new `deployer_check: not-reported-by-mcp` state is rejected by `report.py`, so the aggregate path breaks when `--deployer` is used (finding 1).
- The `reactive_lane.py` safety read (D) is mostly sound on secrets, but it has three issues that should be fixed before the live redeploy:
  - the runner cannot redeploy as-is (finding 2);
  - signer retries can double-send after a broadcast (finding 3);
  - failure paths can leave a billing subscription running (finding 6, minor).

No blockers. Majors 1 to 3 concern tooling around the change, not the contract.

## Files reviewed (sha256, working tree at HEAD 24d0db7, clean)

| File | sha256 |
|---|---|
| protocol/src/reactive/EnsembleEpochReactive.sol | ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c |
| protocol/src/reactive/EnsembleReactiveAdapter.sol | b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab |
| protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol | 17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed |
| protocol/src/reactive/types/ReactiveKeeperTypes.sol | 362ebc68b6d8169b92529a6a34c9297f37545b6e690b790318a811b73dac64a6 |
| protocol/test/reactive/EnsembleEpochReactive.t.sol | 2b5a2215b7911c73b467162c55e3a7e556cbd7dc984883d2b3c88307ab650635 |
| protocol/test/reactive/ReactiveKeeperFuzz.t.sol | bd62b877a5746f17be6f5e041abc331aa6dc79615078fcf8482291551a58b1c9 |
| protocol/test/reactive/mocks/MockOmniSystem.sol | 9b7b58f99be07dee1347499e1498dec1746ecb42996d1f6502b1e67163548286 |
| protocol/script/ReactiveTestnet.s.sol | 86817a45582a499351a63d48712d2b298db990558f896c8e781680baa8c39177 |
| tools/reactive/monitor.py | 6c7f764e086380861e998e89b56a7541f5bcdb78c3fbea957e7ec1eaaa7357f1 |
| tools/reactive/report.py | 313df3806d41bba1a6dc4ccd085b9f0a2eb65c6b1e34bca438a9e704222c8432 |
| tools/reactive/README.md | 7f67e8aec39f5df309c1573c4bd77719d42ced557b3ad86499df468728bbf16e |
| tools/reactive/tests/test_live_mcp_compat.py | c92dab5f1ef37d24b0f0ad042f359faf87cc465b3248aafcf90af679fd9039bb |
| tools/testnet_live/reactive_lane.py | 303657be6c31e64aa3ac39a913acafc32c94ae6a58445dea5eb12b92918ced97 |
| tools/testnet_live/lane.py | 85b6484a1da593eec04dcdfbc2dfe3d2ca0a971af5321915f37cd2682d6a1161 |
| docs/agents/REACTIVE-IMPLEMENTATION-02.md | 4937371d2080837f9ad0eb3be93f43b2f215d1358eb837b472241c45b09d54bc |
| docs/agents/REACTIVE-IMPLEMENTATION.md | b057f89f007efb906d558b3e85c7acd4702ed627cd37517ad742bf54cd9372b3 |
| verification/HOOK-10-REACTIVE-FILTER-SPEC-REVIEW-01.md | c69c3f7383fdc11ab5b84c37fe819c7bad06779eaa1ff7f5309d23b619e23fa1 |
| verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md | 79a5d37049be77e1ad7fd9bfa8fcd123eac5b45467394e432c67f48329c26a63 |
| verification/HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md | 3857f4b1800304d5238375b21eb78c8a00d069b65dd5e707ae8c66f27583ae7d |
| verification/reactive-filter-fix/RED-evidence.md | d948f7f3567bb51090499114e1145b026fb2d78e8bfc425c99d48e46e9baa68e |
| verification/reactive-filter-fix/green-results.md | 3cb0efc9032de908ebc10c0c9c04da4be9a7863a704592e6e3927e3af98e4e8d |
| verification/reactive-mcp/lasna-testnet/20261202T213217Z_list_subscriptions_rc.json | b7174f848b312c9aa5623e95f208d30cd4cc1444c772d7b2f52f71ef89331592 |
| verification/reactive-mcp/lasna-testnet/20261202T213311Z_get_rc_health_rc.json | 425de4e229c2d49a1868aa166d1e077e2f83e9002f777390b037639b18a8fabb |
| deployments/reactive/state.json (retained first run, read for finding 2) | eb91897b704d5b16a14d08b79b02042e697cf0424bada83fd3c7e501d6a742e3 |

Old `EnsembleEpochReactive.sol` at ed37ccf: `05fa525ef8518fe0a5ebd77a5f4ddf5eb786465eaff4367c43c30201cd3b81bd`.

## Commands run (exit codes and counts)

Repo-root commands run from `/Users/aaryanguglani/Projects/ensemble-lp`. Forge commands run from `protocol/`. Tests that write temp files under `$HOME` or `/tmp` ran with the sandbox disabled.

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | `git diff ed37ccf HEAD --stat` | 0 | 17 files; `protocol/src` change is only `EnsembleEpochReactive.sol` (+5/-3, `react()` condition and a comment) |
| 2 | `shasum -a 256` of every file in the table above (adapter, interface and types sha equal the spec-review values for ed37ccf) | 0 | hashes above |
| 3 | `forge test --offline --match-path 'test/reactive/*' -vv` | 0 | **59 passed, 0 failed, 0 skipped** (EnsembleEpochReactive 21, Adapter 20, Integration 13, Fuzz 5). Fuzz runs 256 (257 for the new real-shape fuzz). `REACTIVE_REACT_EXACT_TICK_GAS: 218541` |
| 4 | `forge build --sizes --skip test --skip script` | 0 | RC runtime 3,665 B (margin 20,911 B under 24,576), adapter 4,208 B (margin 20,368 B). Only lint-style warnings, no errors |
| 5 | `forge inspect ...:EnsembleEpochReactive storageLayout --json` and `abi --json`, new vs a `/tmp` copy with ed37ccf source | 0, 0 | storage layout byte-identical (`callback` slot 0, `remainingRequests` slot 1, `subscribed` slot 2; all other state is `immutable`); ABI sha256 identical (`be29f697...dd5a`) |
| 6 | old source + old tests in a `/tmp` copy: `forge test --offline --match-path test/reactive/EnsembleEpochReactive.t.sol -vv` | 0 | 17 passed; `REACTIVE_REACT_EXACT_TICK_GAS: 218867`. New path is 326 gas cheaper |
| 7 | `cast tx 0x7e8b1471878c3df0b417a9f8849656d71b41d2a08da67b5d3b27385c140cb05c input --rpc-url https://lasna-rpc.rnk.dev/` then compare to the test fixture `_capturedLasnaArguments()` | 0 | selector `0xcebbda8d`, 15 words after the selector; **fixture hex == live calldata (True)** |
| 8 | `cast logs` over Lasna blocks head-3000..head (head 9830734) for emitter `0x...fffFfF`, Cron100 topic0, decode in python | 0 | 30 ticks (9827800..9830700): each has 2 topics, `topic1 == blockNumber`, `data == 0x`, `logIndex 2` |
| 9 | `cast keccak "Cron100(uint256)"`; `cast code` on the emitter; `cast chain-id` | 0 | topic0 equals `CRON100_TOPIC_0`; emitter has code; chain id 5318007 |
| 10 | `cast tx ... gas`, `cast receipt ... gasUsed` for the same Reactive tx | 0 | gas limit 900000, gasUsed 65803 (early-return path of the old filter), status success |
| 11 | read-only `cast call` on old RC `0x1a7cD2B9...D0DF` (`subscribed`, `remainingRequests`, system `debt`, `reserves`) | 0 | `false`, 20, 0, 1.9300382e18. The old RC is paused and not billing |
| 12 | `python3 -m unittest discover -s tools/reactive/tests` (sandbox disabled) | 0 | **Ran 152 tests, OK** (53 errors when run in the sandbox because those tests create temp dirs under `$HOME`; this is sandbox-only) |
| 13 | `python3 -m unittest tools.reactive.tests.test_live_mcp_compat` | 0 | 14 tests OK |
| 14 | `python3 -m unittest discover -s tools/tests` | 0 | **Ran 77 tests, OK** |
| 15 | `python3 -m unittest discover -s tools/testnet_live` | 0 | Ran 28 tests, OK (covers `reactive_lane.py` helpers) |
| 16 | Adversarial python probes against `Monitor.subscriptions` / `Monitor.health` / `event_policy_finding` using the retained raw captures with single-field edits (about 45 variants) | 0 | results in the monitor section |
| 17 | End-to-end CLI replay `/tmp/qr/replay_e2e.py`: the CliTests harness with the retained real captures, `subscriptions` (with and without `--deployer`) and `health`, then `report --input` for each | 0 | without `--deployer`: component OK and `report` replays it (status 3, verdict UNAVAILABLE only because the other six components are absent). With `--deployer`: component verdict WARN, then `report` status 2, `deployer check state is invalid` (finding 1) |
| 18 | Mutation run, 34 mutants on a `/tmp` copy (`python3 -u mutate.py`, `forge test --offline --match-path 'test/reactive/*'` per mutant) | 0 | 32 killed, 2 survived (table below). Baseline of the copy re-verified GREEN (59 passed), source sha256 `ae2cf3cc...ea5c` |
| 19 | `git status --short` before and after | 0 | empty |

I did not run the full 347-test `forge test --offline` suite or `forge fmt --check`. The author's numbers for those are unverified by me.

One mutation incident: my first background launch was killed mid-run and left mutant M01 in the temp copy. I detected it (source sha differed), restored the source and interface from the repo (hashes verified equal), and only the second full run is reported.

## A. Security of the new `react()` filter

Filter: `chainId == 5318007`, `contractAddress == 0x...fffFfF`, `topic0 == Cron100`, `opCode == 2`, `topic1 == blockNumber`, `topic2 == 0`, `topic3 == 0`, `data.length == 0`.

1. **Can a non-Cron100 record trigger a callback?** No, with the caveats below.
   - `react` is `onlySystem` (msg.sender must be `0x8888...8888`). A non-system caller reverts `NotAuthorized` (`test_reactRejectsNonSystemCaller`, mutated in the spec review).
   - The system only delivers logs matching this RC's subscription (emitter `0x...fffFfF`, `topic0 == Cron100`, wildcards elsewhere). Only the cron system contract can emit from that address. Its code is non-empty on Lasna and its sibling events `Cron1` and `Cron10` carry other topic0 hashes.
   - So `Cron1` and `Cron10`, which fire in the same transaction with the same `topic1` and `data 0x`, are rejected by `topic0` both in the subscription and in-contract (M03 is killed).
   - `topic1 == blockNumber` is a cross-check between two fields that both come from the system contract, not an independent authentication. This is the same conclusion as spec review note 5. The `blockNumber` value is bound into the request key.
2. **Can a genuine tick be skipped?** Not today. 30 of 30 ticks I decoded (plus the retained 9804500 capture) match the filter exactly. Strict equality on `opCode`, `topic1` and `data.length` fails silent and billed if Reactive changes the event shape, which is how the first run failed. This residual is already in spec review note 6; the first live callback after redeploy is the canary.
3. **uint256 and topic-collision edge cases.** All comparisons are uint256 versus uint256, so there is no truncation. `topic1 == 0 && blockNumber == 0` would pass but is unreachable on a live chain. A `topic1` that differs from `blockNumber` in either direction is rejected (M09 and M10 killed). The fuzz `testFuzz_realCron100ShapeAlwaysRequestsOneCallback` covers 257 random `blockNumber` values (with `topic1 == blockNumber`), block hashes, tx hashes and log indices, all accepted.
4. **Griefing, billing and budget versus the old filter.**
   - The old filter matched nothing real. Every genuine tick was billed and ignored with no budget decrement, so the bill was unbounded.
   - The new filter spends one `remainingRequests` per genuine tick, capped by `MAX_REQUESTS` (20 in the runner). After the epoch finalizes, further ticks still request callbacks that the adapter ignores (`ALREADY_SATISFIED` or `PHASE_NOT_ACTIONABLE`) until the budget runs out or the owner pauses.
   - The RC does not de-duplicate a re-delivered identical record, so a re-delivery spends the budget twice. The adapter's `requestKey` consumption de-duplicates on-chain effects. This is unchanged from the frozen design; I note it only because the filter now actually fires.
   - No attacker-controlled input reaches the filter other than through the system contract.
5. **Reentrancy, ordering and rollback.**
   - Unchanged in the diff: `--remainingRequests` happens before `requestCallbackV_1_0` and the emit. A system revert rolls back the decrement (`test_systemRequestRevertRollsBackBudget`; M29 killed).
   - Weakness: nothing tests the ordering itself. Mutant M30 (decrement moved after the external call) survives because the mock system is not reentrant (finding 9). The system contract is trusted, so this is not exploitable in the current design.
6. **Layout and immutables.** The diff is one `if` condition. Storage layout and ABI are byte-identical to ed37ccf (commands 5 and 6). No immutable was added, removed or reordered. The adapter, interfaces and types are byte-identical to ed37ccf per the spec review hashes, and I confirmed the same hashes now.
7. **Gas and size.**
   - Mock-measured exact-tick `react` is 218,541 gas (old shape 218,867). That figure includes the mock system's storage writes.
   - The only real system trigger I could inspect had a 900,000 gas limit and used 65,803 on the early-return path. The full callback-request path against the real system contract has never executed on Lasna. Headroom looks about 4x against the 900,000 limit, but this is untested live (finding 10).
   - EIP-170: RC 3,665 B and adapter 4,208 B, far below 24,576 B.

## B. Test quality

**Fixture authenticity.** The test fixture `_capturedLasnaArguments()` is byte-identical to the live calldata of Reactive tx `0x7e8b1471...cb05c` fetched with `cast tx` (15 words, selector `0xcebbda8d`). The test also asserts every decoded field (chain, emitter, topic0, `topic1 == 9804500`, `blockNumber`, `opCode 2`, `data.length 0`, `logIndex 2`). The shape also matches 30 further live ticks. The fixture is genuine on-chain data.

**Mutation table** (34 mutants on a `/tmp` copy; "Killed by" lists the failing tests, 59 tests in the `test/reactive` directory):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| M01 | drop `chainId` check | killed | `test_malformedOrMismatchedCronLogsReturnWithoutCallback` (label "wrong chain") |
| M02 | drop emitter check | killed | same single test ("wrong emitter") |
| M03 | drop `topic0` check | killed | same single test ("wrong topic0") |
| M04 | `opCode` 2 -> 1 (old value) | killed | 10 tests, incl. captured-record, exact-tick, malformed, replay, key-binding |
| M05 | drop `opCode` check | killed | malformed test only |
| M06 | `opCode != 2` -> `opCode < 2` (accepts 3) | killed | malformed test only ("opCode 3") |
| M07 | drop `topic1 == blockNumber` | killed | malformed test only |
| M08 | `topic1 != 0` (old rule) | killed | 10 tests |
| M09 | `topic1 < blockNumber` (accepts topic1 above) | killed | malformed test only |
| M10 | `topic1 > blockNumber` (accepts topic1 below) | killed | malformed test only |
| M11 | drop `topic2` check | killed | malformed test only |
| M12 | drop `topic3` check | killed | malformed test only |
| M13 | drop `data.length == 0` | killed | malformed test only |
| M14 | `data.length != 32` (old rule) | killed | 10 tests |
| M15 | `data.length > 32` (accepts 1..32 byte data) | killed | malformed test only |
| M16 | key: drop `logIndex` | killed | captured-record, exact-tick, `test_requestKeyBindsCronIdentityAndExactDuplicate` |
| M17 | key: drop `blockHash` | killed | same 3 |
| M18 | key: drop `txHash` | killed | same 3 |
| M19 | key: drop `address(this)` | killed | captured-record, exact-tick |
| M20 | key: drop `blockNumber` | killed | captured-record, exact-tick |
| M21 | key: drop `recipient` | killed | captured-record, exact-tick |
| M22 | key: drop `EXPECTED_CONFIG_HASH` | killed | captured-record, exact-tick |
| M23 | key: drop `REACTIVE_KEEPER_DOMAIN` | killed | captured-record, exact-tick |
| M24 | payload: `requestKey` -> `bytes32(0)` | killed | 4 tests |
| M25 | payload: `HOOK` -> `address(this)` | killed | captured-record, exact-tick |
| M26 | payload: injected reactive arg `address(0)` -> `address(this)` | killed | captured-record, exact-tick |
| M27 | `CALLBACK_GAS_LIMIT` 600000 -> 500000 (interface constant) | **SURVIVED** | none (finding 9) |
| M28 | selector constant `0xeecbeb07` -> `0xeecbeb08` | killed | `test_exactTickRequestsCanonicalBoundedCallback` (selector recomputed from the signature) |
| M29 | drop budget decrement | killed | 6 tests |
| M30 | decrement after the external call (ordering) | **SURVIVED** | none (finding 9) |
| M31 | drop `!subscribed` guard | killed | `test_pauseUnsubscribesAndStopsCallbacks` |
| M32 | drop `remainingRequests == 0` guard | killed | `test_unsetAndExhaustedConfigurationsReturnWithoutCallback` |
| M33 | request destination chain id wrong | killed | captured-record, exact-tick |
| M34 | emitted `remainingRequests` off by one | killed | exact-tick |

Total: 32 killed, 2 survived, 0 patch or compile errors. The 12 filter mutants M01 to M03, M05 to M07 and M09 to M13 plus M15 are each killed by exactly one test, the aggregated malformed-vector test. That test labels each vector, so a failure is diagnosable, but it is a single point of failure for the loosening direction (finding 9).

**Vacuous assertions.**
- `testFuzz_cronFilterNeverSpendsOnMalformedIdentity` draws unconstrained uint256 values; the `valid` branch (`topic1 == blockNumber`, `chainId == LASNA_CHAIN_ID`, and so on) is never reached in practice, so it only proves "random junk is ignored". It killed none of the 34 mutants. The valid branch is covered by the new `testFuzz_realCron100ShapeAlwaysRequestsOneCallback` and the unit tests.
- `_assertIgnoredTick` now asserts per vector with a label, which addresses spec-review finding 3.
- The gas-limit check compares the request's `gasLimit` to the imported `CALLBACK_GAS_LIMIT`, so it is tautological with respect to the constant (M27).

## C. Monitor changes

**Existing tests and rules.** `git diff ed37ccf HEAD --stat` shows no change to any existing monitor test file; only the new `test_live_mcp_compat.py` was added. All 152 reactive tests pass (command 12). The monitor imports only the stdlib (`re` was already imported) and stays read-only.

**What the new code rejects** (probes on the retained raw captures with one edit each, all fail closed unless listed in "Accepts"):

- Rejected (FAIL or UNAVAILABLE): `NOT_SUBSCRIBED`, `UNSUBSCRIBED`, `NO_FILTERS`, `ERROR`, case or whitespace variants of `OK_SUBSCRIBED` (UNAVAILABLE); `UNHEALTHY`, `UNFUNDED`, `DEGRADED` (UNAVAILABLE); `FAILING`, `HEALTHY_FAILED`, `OK_SUBSCRIBED_FAILED` (FAIL); `HEALTHY` on `list_subscriptions` (alias is per tool); wrong chain id in the label (FAIL); inactive subscription (FAIL); wrong expected filter (FAIL); `reserves 0`, `debt > 0`, `subscriptions.active 0` (FAIL); missing nested `account` (UNAVAILABLE); trailing space after the chain label (UNAVAILABLE); a zero-hash topic1 even when labelled (FAIL); one-topic or three-or-four-topic Cron100 events for the cron emitter (FAIL); non-cron lanes keep the one-topic rule.
- Accepts, and I judge it acceptable but looser than documented (finding 5 and 7):
  - a topic label whose text does not match the hash (`<Cron100 hash> (Transfer(address,address,uint256))`), a trailing `\n` after the label (the `$` anchor), and `any (x)`;
  - a chain label with any name before `(5318007)`, including `(5318007)` alone;
  - flat and nested health fields that disagree (flat wins: flat `debt "0"` plus nested `debt "9"` returns OK);
  - `revertRate.reverts` replaces `len(reactReverts)` when both are present (WARN still fires);
  - `legacyDebt`, `legacyReserves`, `subscriptionsTruncated: true` and `revertRate.perHour` versus `flagAbovePerHour` are ignored;
  - the cron two-topic policy does not bind `topic1` to the block number (`[Cron100, 0x00..00]` and `[Cron100, 0xff..ff]` pass `event_policy_finding`, while the RC would ignore them).

  In every case the hash, address and chain id used for the verdict are compared to the expected policy, so a wrong filter or a failed verdict is not accepted.

**Can the aliasing mask a real failure?** No. The aliases are applied by `_aliased_verdict(response, tool)` to exactly two (tool, verdict) pairs. All non-verdict findings (debt, reserves, inactive filter, missing filter, zero topics, duplicate active subscriptions, deployer subscriptions) are computed by the monitor from the data. The tests prove that a wrong-tool alias and a suffixed alias fail.

**"not-reported-by-mcp" honesty.** The monitor side is honest: when `--deployer` is requested and the MCP returns no deployer list, `deployer_check = "not-reported-by-mcp"` and a WARN `DEPLOYER_CHECK_NOT_REPORTED` is emitted. The old behaviour silently treated the absence as an empty list. The README says the same. But `report.py:244` (`validate_component`) accepts only `{"checked", "not-configured"}`, so the component is rejected on replay (finding 1).

**`report.py` replay.** `_replay_component` builds a `Monitor` over the retained raw bytes and calls `monitor.subscriptions(...)` and `monitor.health(...)`, so replay uses the same normalizers. Confirmed end to end (command 17): the real-capture `subscriptions` (no `--deployer`) and `health` components load and replay (`report` exits 3 only because the other components are missing). The `--deployer` variant fails.

## D. `reactive_lane.py` and `ReactiveTestnet.s.sol` safety read (context, not part of the diff)

**Sound**

- Value-moving calls:
  - the faucet `request(address)` is sent with `FUND_WEI = 0.05 ETH`, validated by `check_funding_amount` (positive integer, at most 0.1 ETH, at most the faucet's documented 5 ETH);
  - `depositTo` calls use hardcoded constants (2 lREACT to the system contract, 0.005 ETH to the callback proxy);
  - the exact lREACT delta is asserted after the faucet call.
- Chain and code checks: `keeper_preflight` verifies the lane chain id against an allow-list, the faucet and callback-proxy runtime sha256, Lasna chain id, system contract runtime size and cron emitter code, and that the hook owner is the deployer. `send()` and `create()` call `expect_chain` before every transaction.
- Secrets: passwords come from the Keychain via `security ... -w` (captured over a pipe, never in argv), are written to `0600` files in a `0700` temp dir, and are passed only as `--password-file <path>`. Not in env, not in logs. Keystore permission bits are checked. `Wallets.cleanup()` runs in `finally`. Error messages include only command output tails; I found no path that prints a password.
- `--fork` impersonates the callback proxy only on an owned Anvil fork. `ReactiveTestnet.s.sol` only adds owner-broadcast `resetEpoch`, `openEpoch` at the current tick, and `removeFiveRangeAllocation` with a zero-liquidity assertion. It deploys nothing.

**Concerns** (findings 2, 3, 4, 6, 7, 8 below)

- The runner journals every stage and `deployments/reactive/state.json` (committed) already has all 22 stages done, including `deploy-rc`, `deploy-adapter`, `pause-rc` and `remove`; `OUTPUT` is the fixed `deployments/reactive`. A `--live` re-run would skip every stage and keep the old RC, or mutate retained evidence.
- Signer retries re-send after a broadcast that returned a 429 on receipt polling.
- `fund-lasna` is only marked done after a wait and an exact-delta check, so a failure there leads to a second faucet request on resume.
- After `deploy-rc` the RC is already subscribed with no reserves until `fund-rc-reserves`; there is no pause-on-failure path.
- Preflight and readback gaps: system contract checked by size only; RC and adapter readback recorded after funding and never asserted; no cap helper for the two `depositTo` constants.
- `script_stage` (every `forge script` call) and the `--finish`, `--fallback` and `--collect` entry points do not re-check the chain id, even though `--rpc-url` can override the lane RPC.

## Findings

| # | Severity | Finding | Concrete fix |
|---|---|---|---|
| 1 | **major** | `tools/reactive/report.py:244` only allows `deployer_check` in `{"checked","not-configured"}`. The monitor's new `"not-reported-by-mcp"` (emitted with `--deployer` against the live MCP) makes `report` fail with `deployer check state is invalid` (reproduced, command 17). Fail-closed, so not a security hole, but the live path the change is meant to support cannot be aggregated, and no test exercises monitor to report with this state (the compat tests stop at the monitor result). | Add `"not-reported-by-mcp"` to the validator (and require the matching WARN finding so the state cannot be forged to hide a missing check), then add a CLI end-to-end test using the retained real captures with `--deployer`. If `report.py` is deliberately frozen, document that `--deployer` must be omitted against the live MCP. |
| 2 | **major** | `reactive_lane.py` cannot perform the planned redeploy. `deployments/reactive/state.json` (retained evidence) marks all 22 stages done (`deploy-rc`, `deploy-adapter`, `pause-rc`, `remove`, ...). `--live` would skip everything or overwrite retained run-1 evidence (`OUTPUT` is a constant). It is also a single-shot "epoch 2" script (`open_epoch_two`, fixed stage names, `fund-lasna` skipped). | Add an `--output`/run-tag parameter so a second run writes a new state dir, copy only the lane environment from the live lane state, and make `priorEpoch` and stage names generic. Do not run `--live` against the committed `deployments/reactive` directory. |
| 3 | **major** | Signer retries can double-send. `ReactiveRun.cast(..., signer=True)` and `create()` retry on any text containing `429` (and `nonce too low`, `block not found`). A 429 on the receipt poll after a successful broadcast makes the retry send a second transaction: a second faucet `request` (another 0.05 ETH), a second `depositTo`, or a second `forge create` of the RC (an orphaned, subscribed, billing RC that the journal does not know about). `lane.py` guards this with `sent = "Sending transactions" in text`; `reactive_lane.py` does not. | Before any signer retry, compare the deployer's `latest` and `pending` nonce (or record the nonce before the first attempt and verify it is unchanged) and treat `429` as retryable only when no transaction was broadcast. Remove `429` from the signer-retry set, and re-use `Lane.run_with_retry` semantics. |
| 4 | minor | `fund_lasna` journals the funding only after the arrival wait and the exact-delta check. A 25-minute timeout, or an unrelated incoming transfer breaking `now - before == lreact_for_wei(amount)`, raises before `mark("fund-lasna")`; resume sends another faucet request. `FUND_CAP_WEI` is per call, not cumulative. | Write the faucet tx hash and `before` balance to the journal immediately after the send. On resume, wait for that transaction's effect instead of re-sending. Make the delta check `>=` plus a recorded delta. |
| 5 | minor | Monitor label normalizers are looser than the documented "exact label shape". `_LABELLED_TOPIC` accepts any label text (the event name is never matched to the hash), a trailing `\n` (because `$` matches before a final newline) and `any (x)`. `_CHAIN_LABEL` accepts any name before `(5318007)`, including `(5318007)` alone. The hash and chain id are still compared to the expected policy, so no wrong filter is accepted, but the wording overstates. | Use `re.fullmatch` or `\Z`. Verify the label equals `Cron100(uint256)` for the Cron100 hash (or drop the label only when it equals the known name), and require `Reactive Lasna (5318007)` for the chain label, or soften the README wording. |
| 6 | minor | Failure paths can leave a billing subscription running. The RC constructor subscribes immediately (before the adapter deploy, `setCallback` and reserve deposit), and nothing pauses it if a later stage or `await_callbacks` (1800 s timeout) fails; only a manual `--finish` does. `MAX_REQUESTS` bounds only successful callbacks, so ticks that fail the filter are billed without a decrement (run 1: reserves went 2.0 -> 1.98834 at readback -> 1.93004 after pause, debt 0, no harm). Between `deploy-rc` and `fund-rc-reserves` the RC has no reserves while Cron100 ticks every about 100 s. | Wrap stages after `deploy-rc` in `try/except LaneError` and call `pause()` on failure (or at least print the exact `--finish` command). Consider depositing reserves to the precomputed RC address, or passing `value` to the payable constructor, so the RC is funded from the first tick. Keep the reserve small. |
| 7 | minor | Preflight and readback gaps. The Lasna system contract is checked by runtime size (239 B) only, not hash. The RC/adapter readback (immutables, owner, callback) is recorded after `fund-rc-reserves` and `fund-adapter-reserves` and is never asserted. `RC_RESERVE_WEI` and `ADAPTER_RESERVE_WEI` have no cap helper (only the faucet has one). | Assert the readback against expected values before sending `depositTo`. Pin the system runtime hash. Add a `check_deposit_amount` cap. |
| 8 | minor | Chain-id checks are incomplete. `script_stage` (all `forge script` stages), and the `--finish`, `--fallback` and `--collect` entry points, do not call `preflight` or `expect_chain`; `--rpc-url` can override the lane RPC. `lane.py`'s docstring promises "any other chain ID aborts before signing". `ReactiveTestnet.s.sol` has no `block.chainid` allow-list either. | Call `expect_chain` at the top of `script_stage` and in `ReactiveRun.__init__` when live, or add a chain-id allow-list `require` to `ReactiveTestnet`. |
| 9 | minor | Test-strength gaps (mutation). M27 (gas limit 600000 -> 500000) and M30 (decrement after the external call) survive. Solidity tests compare to the same constant and never pin the literal; the mock is not reentrant. Twelve filter mutants are killed by exactly one aggregated test. `testFuzz_cronFilterNeverSpendsOnMalformedIdentity` never reaches its valid branch. | Add `assertEq(CALLBACK_GAS_LIMIT, 600000)` and `assertEq(requested.gasLimit, 600000)`. Add a reentrant `MockOmniSystem` mode that re-enters `react` (must not double-spend). Split the malformed test into one test per check, or add a loop test that fails on the first accepted vector with the name. Constrain the first fuzz so it exercises the valid branch (for example by deriving `topic1` from `blockNumber` half the time). |
| 10 | minor | The full `react` to `requestCallbackV_1_0` path has never run against the real Lasna system contract (run 1 early-returned; that Reactive tx used 65,803 of 900,000 gas). Mock gas is 218,541. | After the redeploy, record the first real Cron100-driven `react` gas from the Reactive tx receipt and compare with 900,000. |
| 11 | minor | The monitor's Cron policy does not bind `topic1` to the origin block number, so `[Cron100, 0x00..00]` and `[Cron100, 0xff..ff]` are accepted while the RC would ignore those logs. Also in health normalization: flat fields silently win over conflicting nested fields; `revertRate.reverts` replaces `len(reactReverts)`; `legacyDebt`, `legacyReserves`, `subscriptionsTruncated` are ignored. | Require `topic1 == block number` when the observed block is available; at least reject the zero hash. Return UNAVAILABLE when flat and nested values both exist and differ. Surface `legacyDebt > 0` and `subscriptionsTruncated` as WARN. |
| 12 | note | The user decision record (`HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md`) names only the `react()` filter, spec and tests. The monitor, README and new monitor test are justified in the 24d0db7 commit message by spec-review finding 1, which asked for explicit owner approval. I found no recorded approval for the monitor edit (the prompt for this review states it is user-approved). | Add a line to the decision record, or the next review, citing the approval for `tools/reactive/*`. |
| 13 | note | Secret handling residuals in `lane.py`/`reactive_lane.py`: password files remain on SIGKILL/SIGTERM (cleanup only in `finally`, no signal handler); `run()` passes the full parent environment to forge/cast; the Anvil stderr file has a fixed `/tmp/ensemblelp-anvil.err` path. | Install a SIGTERM handler that runs `cleanup()`; pass a minimal environment to child processes; use `tempfile` for the Anvil log. |
| 14 | note | Python test suites that create temp dirs under `$HOME` (the CLI tests) produce 53 errors in the sandbox and pass with the sandbox disabled (152 OK). A CI or sandboxed local run will look red. | Use `tempfile.gettempdir()`-based dirs, or document that the suite needs write access to `$HOME`. |
| 15 | note | Prior spec-review findings: 1 (monitor shape), 3 (per-vector assertions) and the v1-contract superseded banner (2) are addressed in the diff; I verified the code and test side only. The retained MCP plan JSONs and the dated historical reviews keep the old shape text by design. | None. |

## Answers to the review questions

- **A.** No new way for a non-Cron100 record to pass: `onlySystem` plus the system's subscription match plus an exact in-contract shape check. No genuine tick is skipped today (30 of 30 live ticks and the 9804500 capture match). `topic1`/`blockNumber` equality is a consistency check only. Billing and budget behave as designed (bounded by `MAX_REQUESTS` for matched ticks). Decrement-before-call and revert rollback are unchanged, with an untested ordering (finding 9). Storage layout and ABI are identical; gas is 326 lower than before and runtime size is 3,665 B.
- **B.** The new tests fail for the right reasons and kill 32 of 34 mutants. The two survivors are the gas-limit literal and the decrement ordering. The fixture is byte-identical to the on-chain calldata. No vacuous assertion besides the first fuzz test and the constant-versus-constant gas check (finding 9).
- **C.** Aliases and normalizers do not mask a failing verdict, inactive filter, unfunded RC or wrong chain. They accept looser label decoration than documented (finding 5). `report.py` replay works for the real subscriptions and health captures but not for the `not-reported-by-mcp` state (finding 1).
- **D.** Secret handling is correct. Retry and journaling logic can double-send or orphan a subscription (findings 3, 4, 6), the runner cannot rerun on the committed state (finding 2), and preflight and readback gaps remain (findings 7, 8).
- **E.** I would not block the filter change. I would not run `reactive_lane.py --live` for the redeploy until findings 2 and 3 are fixed (or consciously waived), and 1 is fixed or `--deployer` is omitted.
