---
document: hook-10-reactive-gas-quality-review-02-delta
date: 2026-12-03
reviewer: independent subagent
verdict: ACCEPT_WITH_FINDINGS
reviewed_commit: be4e26744c764de95c5f7d9e78dbb6c69a3c931a (branch feat/reactive-lasna-testnet), delta from c272dc3
---

# HOOK-10 Reactive gas: quality review 02 (delta to 2,550,000)

## Verdict

**ACCEPT_WITH_FINDINGS. I would not block the testnet deployment of an RC and adapter with 2,550,000.** The value is justified by a measurement that I re-ran and extended. My fixes-check shows most of my round-1 findings fixed, and a few only in part. The author's explanation of the 321,222-gas puzzle is partly wrong in mechanism, but the measurement it supports is sound.

- **The reconstruction is correct and honest.** I checked every slot against `forge inspect` and the struct packing. The script only reads and simulates.
- **The numbers reproduce.** My re-run reproduced every retained number except one block, the proxy-level bisection, which the committed script does not generate (finding 1).
- **The simulation is exact once priced.**
  - The retained script sends no gas price, so its 600,000-limit simulation shows 298,676 gas used.
  - With the observed price of 991 wei, the same simulation gives exactly **321,222**, the real failed delivery.
  - The "7% lower" the design record cites is the proxy's own charge and kickback, 22,546 gas.
- **The exact threshold is 2,003,265**, so the retained 2,004,687 is a conservative bracket end. The 2,550,000 limit is 27.3% above the exact threshold and 27.2% above the retained figure.
- **The "Forge under-measures 4x because of warm state" explanation is wrong.**
  - Sepolia now runs a state-creation repricing (Glamsterdam-style, per the block-header fields).
  - A new storage slot costs 125,026 gas against about 43,000 under the old schedule.
  - A local replay of the same finalize used 435,176 gas and finalized at 600,000. The live node needs about 4x that.
  - So the requirement is tied to the live fork's schedule (finding 2).
- **Everything passes.** All suites pass at the expected counts and the repo is clean.

I did not edit any source, test, spec or evidence file. I sent no transaction and touched no keystore, Keychain or `~/.ssh`. The re-run used the retained script from a copy outside the repo, so the retained JSON was not overwritten. The local Anvil fork replay was my own and held no signing key. I killed it afterwards. Temporary directories under `/tmp` are deleted. `git status --short` was empty before this report.

## Files reviewed (sha256)

```
a27510783f196be18a5a0740962d843212a4572bda088ad9656be7accd258047  protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol (identical to c272dc3 and 210fdfb)
b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab  protocol/src/reactive/EnsembleReactiveAdapter.sol (identical to c272dc3 and 210fdfb)
c55c6f76c714a37664b7b14783f06b98364500df63045efaa57de39885456a23  protocol/test/reactive/EnsembleEpochReactive.t.sol
f3587aee9dffb569673f31a3c624aa83719768e91884f3c6ff7ce7e599e5a5af  tools/testnet_live/reactive_lane.py
b7c9a07eb2899d7cc3fb3a523be63548f0c6ece1aa78b9afd23393029adf273c  tools/testnet_live/test_reactive_lane.py
b6f04b0594056d3481508397c7c94df1b90906e18d606f68109be833485288ec  tools/testnet_live/report.py
83a450f1f565e020ece7f3b72f687f8eacdc66bbe7664c2b4101701d80ca30a4  tools/testnet_live/test_report.py
048552c770ed578d826cbe82ff95073e39c33f504cdbd38f26f06e76678b988c  tools/reactive/monitor.py
b01962ce4ad4414090cabf994dadab520e91a8d2e12ebb8e2c89817c9140fcff  tools/reactive/tests/test_live_mcp_compat.py
f1d4a0f9e7165618274ce806225c144bf084ea4d5c6644b5a73a6a1f1028f511  verification/reactive-gas-fix/prefinalize_state_simulation.py
18a46a76952164e6fa1dcbba77e867623a862f0977f70425dd8fbe6bb16938bf  verification/reactive-gas-fix/prefinalize-state-simulation.json
2332745f9fe1cc70ab1a17cdbf707464e8a0150708c6ed51d6f9dfc94365ca0c  verification/reactive-gas-fix/ci_forge.sh
a2bcb04bf2c5ec06fe29abfa75e1da1247c010a93f2b2744f2e604d79457ce96  verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md
a8418133deb698ef9367f8f4591fcdacd5060dbde3a2f01d0e2403f3c2a9c428  docs/TESTNET.md
f62cb1e81723fe093806095e3096fafdeff159e150f88e30e69a653107bfa62e  verification/HOOK-10-REACTIVE-GAS-QUALITY-REVIEW-01.md (included in be4e267 unchanged)
```

## Commands run (exit code, counts)

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | `git diff c272dc3 be4e267 --stat`; `git status --short` | 0 | 28 files changed; the only `protocol/src` change is the constant; tree clean before this report |
| 2 | `forge fmt --check` (protocol) | 0 | clean |
| 3 | `forge test --offline --match-path 'test/reactive/*'` | 0 | **61 passed**, 0 failed, 0 skipped |
| 4 | `bash verification/reactive-gas-fix/ci_forge.sh` | 0 | `FMT_EXIT=0`; batches 19+17+16+11+41+49+56+38+86+16 = **349 passed**, 0 failed. The script now locates `protocol` from its own path. |
| 5 | `python3 -m unittest discover -s tools/tests` | 0 | 77 OK |
| 6 | `python3 -m unittest discover -s tools/testnet_live -t . -p 'test_*.py'` | 0 | **66 OK** |
| 7 | `python3 -m unittest discover -s tools/reactive/tests` (outside the sandbox) | 0 | **161 OK** |
| 8 | `forge inspect EnsembleHook storage-layout --offline`; struct packing read from `EnsembleTypes.sol` | 0 | slot table below |
| 9 | Retained script re-run from a copy outside the repo (`PYTHONPATH=<repo>`; read-only; JSON written to `/tmp`) | 0 | all adapter-level and proxy-level numbers identical; `proxyLevelBisection` absent from my output |
| 10 | Same reconstruction with `gasPrice` 991 and 1,058 wei on the proxy-level 600,000 simulation | 0 | **321,222** gas used in both cases (the real failed-delivery figure) |
| 11 | Proxy-level bisection, from the retained bracket to 1 gas | 0 | exact threshold **2,003,265** (fails at 2,003,264), at gas price 0 and at 991 wei; applied at 2,550,000 (gas used 1,764,378 at price 0, 1,786,924 at 991) |
| 12 | Three forecast variants (swap A and B, B uniform, A skewed) with the same bisection | 0 | thresholds 2,003,295 / 1,993,773 / 2,008,178 (about ±0.4%) |
| 13 | Local replay on my own Anvil fork of the live head, with the script's 24 slot overrides applied via `anvil_setStorageAt`, delivery from the validator at 600,000 with `--trace` | 0 | finalize succeeds; `finalizeManual` 435,176 gas; whole call 574,618 gas |
| 14 | `eth_simulateV1` micro-tests on the live node (code overrides): new-slot SSTORE; the same followed by REVERT; the same followed by INVALID | 0 | 125,026 / 27,112 / 1,000,000 (all gas burned) |
| 15 | `web3_clientVersion` and the latest block's header fields | 0 | `Geth/v1.17.9`; header carries `blockAccessListHash` and `slotNumber` |
| 16 | Mutation runs on the new code: Python (23 mutants), Forge (7 mutants) | n/a | tables below |
| 17 | `python3 -m tools.testnet_live.report` in a copy of HEAD | 0 | `docs/TESTNET.md` byte-identical to the committed file (sha256 `a8418133...`) |

## 1. The pre-finalize reconstruction script

### Slot layout: PASS

I compared the script's constants with `forge inspect` and with Solidity packing of the structs in `EnsembleTypes.sol`:

| Script constant | Layout | Match |
|---|---|---|
| `_weights` 2, `_rosterHash` 4 | `_weights` slot 2 (two words), `_rosterHash` slot 4 | yes |
| `_state` 9; `base+0` byte 0 is the phase | `EpochState` starts at slot 9 and is 14 slots; `phase` is the first byte of its first slot | yes |
| `base+13` bytes 0 and 1 are `validCohortLocked` and `finalizeReason` | after `elapsedSeconds` (slots 11 and 12) a new slot holds the two bytes | yes |
| `_forecasts` 24; `forecast+6` holds `revealed, valid, scored` | `commitment` slot 0, `qWad[5]` slots 1 to 5, the three bools packed in slot 6; `scored` is byte 2, so `0x010101` becomes `0x000101` | yes |
| `_policies` 25; `policy+7` is `predictorScoreSetHash` | `aggregateQWad[5]` slots 0 to 4, `gridHash` 5, `rosterHash` 6, `predictorScoreSetHash` 7 | yes |
| `_curatorScores` 32, 4 slots per record; `record+2` is `oldWeight` | `available`, `score`, `oldWeight`, `newWeight` | yes |
| `_epochScores` 33, 8 slots; `+6` is `priorRosterHash` | `available`, `yWad[5]`, `priorRosterHash`, `scoreSetHash` | yes |

- **Complete write set.** I read `_finalizeManual()` and `_scoreFinalizedEpoch()`. Every slot they write is reverted, and nothing else is written by the finalize path. The count is 24 (2 state slots, 8 curator-record slots, 8 epoch-score slots, 2 weights, 1 roster hash, 2 forecast flags, 1 policy slot), matching `overriddenSlots: 24`.
- **Assertions guard the assumptions:**
  - The phase byte must be 5.
  - `finalizeReason` must be 2 and `validCohortLocked` 1.
  - Each curator's score record must be available.
  - Each forecast's flags must equal `0x010101`.
  - The phase read back through the override must be 4.
- **Read-only:** the script uses `eth_getStorageAt`, `eth_simulateV1` and the pure `cast index` and `cast calldata`. It has no signing, sending or keystore path.

### The self-checks the design record cites

Both are present in the retained JSON:

- The adapter-level result fails at 1,700,000 (gas used 1,578,433) and applies at 1,750,000 (gas used 1,736,968). That agrees with the earlier real `eth_call` bisection near 1.75M.
- The proxy-level 600,000 simulation shows `CallbackFailure` with 298,676 gas used.

### My re-run

- **Every retained number reproduced identically** (adapter level, proxy level, 24 overridden slots, phase 4).
- **The `proxyLevelBisection` block is not generated by the committed script.** The script has no bisection code (finding 1). I confirmed the bracket and found the exact threshold, 2,003,265.
- **Why 298,676 and not 321,222.** The script sends no gas price, so the proxy skips its reserve charge and kickback (`_charge` does nothing at a zero amount). With the real price the number is **exactly 321,222**. That is a far stronger consistency check than "7% lower".

### The 321,222 explanation (finding 2)

The design record says a failing delivery "uses less than its limit minus the proxy's reserve" because of "the unspent 1/64". That is not what the numbers show:

- The unspent amounts are limit minus gas used: 301k, 329k and 345k at limits 600k, 1.5M and 2M. After the 200k reserve, that leaves about 100k, 130k and 145k of forwarded gas that was **not** burned.
- An all-gas-burning callee (an INVALID adapter) costs 421,983 gas at 600k.
- The 1/64 retention at a few nested frames cannot account for 100k to 145k.
- What does account for it: on Sepolia's current schedule, a reverted frame returns its state-creation gas. A micro-test on the live node shows a new-slot SSTORE alone at 125,026 gas, the same SSTORE followed by REVERT at 27,112, and followed by INVALID at the full 1,000,000.
- The finalize writes about two dozen new slots, so a callee that runs out of gas late hands most of that back.

## 2. Is 2,550,000 justified?

PASS.

| Quantity | Value |
|---|---:|
| Retained requirement (bracket upper end) | 2,004,687 |
| x 1.25, rounded up (`required_callback_gas`) | 2,505,859 |
| 2,500,000 over the requirement | 24.7% (below the rule) |
| 2,550,000 over the retained requirement | 27.2% |
| 2,550,000 over the exact threshold 2,003,265 | 27.3% |
| 30% ceiling (Forge test) | 2,606,093 |

- **Arithmetic confirmed.** The retained 2,004,687 is 1,422 gas above the exact threshold, so it is conservative by 0.07%.
- **Forge tests:** the margin rule (`limit * 100 >= requirement * 125`), 600,000 and 2,500,000 both below the rule, the 100,000 and 16,777,216 bounds, and a 30% ceiling.
- **Python gate:** `LIVE_PROXY_PATH_MIN_GAS` 2,004,687 gives a requirement of 2,505,859. 2,550,000 passes; 2,500,000 and 600,000 are rejected; the cap is accepted and cap+1 rejected.
- **Cross-check:** the Python/Solidity agreement test parses the `.sol` source.
- **State sensitivity.** I perturbed the pre-state's forecasts (three variants) and found thresholds within about ±0.4% (1,993,773 to 2,008,178). That is small next to the 27% margin. It does not cover a change in the live fork's gas schedule (finding 2).

## 3. My round-1 findings against the fixes

| # | Round-1 finding | Result | Evidence |
|---|---|---|---|
| 1 | `gas_probe` untested and not robust | **PARTIAL** | The probe now uses `eth_simulateV1` only for its simulations (`epoch_state` still does a read-only `cast call`). The helpers are well tested: `classify_simulated_call` (status alone is never success; a proxy failure log wins) and `bisect_threshold` (the final bracket re-probe flags a non-monotone probe without crashing). A 3,000,000-gas precondition guards against probing a non-finalizable state. The probe's own wiring is still untested: mutants N1 (precondition removed), N2 (`valid` forced True), N3 (grace wait removed) and N4 (accepts any non-revert) all survive. |
| 2 | Failing finalize used less gas than forwarded; mechanism unknown | **PARTIAL** | The design record now explains it with a measurement. The measurement is sound; the 1/64 mechanism is not (finding 2). |
| 3 | Signing intent journal | **PASS** | `begin_inflight` journals before signing and a leftover blocks the next attempt (`--clear-inflight` releases it). Failures proven not to have broadcast release it; "NOT retrying" failures keep it. Mutants N7 and N8 killed. The wiring in `send()` (N9) is untested. |
| 4 | SIGHUP | **PASS (untested)** | The handler is installed with SIGTERM and SIGINT. N16 survives. |
| 5 | Lazy Keychain unlock | **PASS (untested)** | Unlock only for `--live`, `--fork`, `--pause`, `--finish`, `--fallback`; the read-only commands skip it. N17 survives. |
| 6 | Generic-error warning | **PARTIAL** | `except Exception` prints the "RC may still be subscribed" warning and re-raises. SIGTERM, SIGHUP and SIGINT raise `SystemExit`, which this does not catch, so those paths print no warning (finding 8). N18 survives. |
| 7 | Proxy `_extraGas` and `_maxChargeGas` preflight | **PASS** | `keeper_preflight` reads both and the coefficient, records them, and `check_proxy_overhead` rejects a sum above 200,000 (N5 killed). The preflight wiring (N6) is untested. |
| 8 | Test gaps | **PARTIAL** | New tests cover the helpers, the intent journal, cross-binding, faucet skip and the boundary of the cap. Still unpinned: N1 to N4, N6, N9, N16 to N20 (below). The byte-for-byte calldata test still skips on a runner without `cast`. |
| 9 | RC request gas limit cross-check in `collect` | **PASS** | `collect` records `rcRequestGasLimitsMatchConfiguration` and logs a warning on mismatch. It does not fail or surface in the report. N19 survives. |
| 10 | Report narrative | **PARTIAL** | The "ran out of gas" claim is softened ("consistent with... running out of gas") and the no-callback branch only mentions a fallback when one exists (N22 killed). Two unconditional statements remain (finding 6). |
| 11 | Stale text | **PARTIAL** | Fixed: the 225k figure, the 2.55M constants across the spec, the monitor tests. Still stale: finding 9. |
| 12 | Monitor non-object health sections | **PASS** | `_optional_object` rejects a present non-object. N23 killed by `test_a_present_but_non_object_nested_health_section_is_malformed_not_empty`. |
| 13 | CI script path | **PASS** | `ci_forge.sh` derives `protocol` from its own location. It ran correctly here. It still uses `--offline`, unlike the real CI step, which is acceptable for local evidence. |

## 4. Mutation results on the new code

Python (`tools.testnet_live`, 66 tests; plus one monitor mutant over 161 tests):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| N1 | `gas_probe` 3M precondition removed | **survives** | none |
| N2 | `gas_probe` `valid` forced True | **survives** | none |
| N3 | `gas_probe` grace wait removed | **survives** | none |
| N4 | `adapter_applied` accepts any non-revert | **survives** | none |
| N5 | `check_proxy_overhead` `>` to `>=` | killed | `test_proxy_overhead_is_checked_against_the_assumption` |
| N6 | `check_proxy_overhead` call removed from preflight | **survives** | none |
| N7 | `begin_inflight` leftover no longer blocks | killed | `test_intent_is_journaled_before_signing_and_a_leftover_blocks_the_next_attempt` |
| N8 | `end_inflight_unless_broadcast` always releases | killed | `test_failures_proven_not_to_have_broadcast_release_the_intent_but_possible_broadcasts_keep_it` |
| N9 | `send()` no longer calls `begin_inflight` | **survives** | none |
| N10 | `bisect_threshold` `verified` forced True | killed | `test_a_non_monotone_probe_is_flagged_by_the_final_bracket_verification_and_never_crashes` |
| N11 | `bisect_threshold` branches swapped | killed | `test_a_clean_threshold_verifies`, `test_finds_the_threshold_within_the_resolution_and_records_every_step` |
| N12 | `classify_simulated_call` status check removed | killed | `test_finalize_close_ignored_failure_revert_and_nothing` |
| N13 | `classify_simulated_call`: failure no longer wins | killed | `test_a_proxy_failure_log_wins_over_an_applied_log_and_status_alone_is_never_success` and one more |
| N14 | runner requirement 2,004,687 to 2,100,000 | killed | `test_requirement_is_the_live_proxy_path_minimum_plus_margin` and one more |
| N15 | runner constant 2,550,000 to 2,500,000 | killed | 5 tests, including the agreement and gate tests |
| N16 | SIGHUP handler removed | **survives** | none |
| N17 | lazy unlock replaced by always unlock | **survives** | none |
| N18 | generic-error warning removed | **survives** | none |
| N19 | `collect` gas cross-check inverted | **survives** | none |
| N20 | report shows `verified` as constant True | **survives** | none |
| N21 | report drops proxy-row classification | killed | `test_gas_probe_and_the_runs_own_gas_limit_are_rendered` |
| N22 | report no-callback branch always claims a fallback | killed | `test_no_fallback_text_without_a_fallback_transaction` |
| N23 | monitor: non-object health section silently empty | killed | `test_a_present_but_non_object_nested_health_section_is_malformed_not_empty` |

Forge (`forge test --offline --match-path 'test/reactive/*'`, 61 tests; baseline green):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| G1 | constant 2,500,000 (24.7%) | killed | margin test and the literal-pin test |
| G2 | constant 2,505,000 (just under the rule) | killed | margin test and the literal-pin test |
| G3 | constant 2,606,094 (just over the 30% ceiling) | killed | margin test and the literal-pin test |
| G4 | constant 2,549,999 | killed | `test_capturedRealLasnaCron100RecordRequestsCallback` only |
| G5 | test requirement 2,004,687 to 2,100,000 | killed | margin test |
| G6 | test margin multiplier 125 to 100 | survives (self-weakening; the other assertions still pin 2,500,000 below the rule) | none |
| G7 | test ceiling 130 to 200 | survives (self-weakening) | none |

Totals: Python 12 of 23 killed; Forge 5 of 7 killed (the two survivors only weaken the test itself).

## Findings

1. **Minor. The retained evidence includes a block the committed script does not generate, and the threshold figure is a bracket end.**
   - `prefinalize-state-simulation.json` has a `proxyLevelBisection` block (bracket 2,003,125 / 2,004,687, 7 steps). My re-run of `prefinalize_state_simulation.py` produced the same file without it, so that part came from code that was not kept.
   - The script is hard-coded to the run-02 addresses and writes its JSON beside itself, so a re-run overwrites the evidence file.
   - The JSON records no block number or client fingerprint.
   - Separately, the exact threshold is 2,003,265 (my bisection); 2,004,687 is the bracket's upper end.
   - **Fix:** put the bisection in the script, write to a new file name or take an output path, record the head block number, client version and the 24 override slots, and state that 2,004,687 is a bound.
2. **Minor, but it corrects the record. The explanation of the 321,222 puzzle and the "Forge under-measures 4x, warm state" statement have the wrong mechanism; the requirement depends on the live fork's schedule.**
   - Sepolia runs a Glamsterdam-style state-creation repricing (geth 1.17.9; headers with `blockAccessListHash` and `slotNumber`). A new slot costs 125,026 gas, and a reverted frame gives it back (27,112 with REVERT).
   - A local replay of the same state on my own Anvil fork finalized at 600,000 with a 435,176-gas `finalizeManual`, which is the Forge-like figure.
   - The design record, the Forge test comment, the runner comment and the finding doc attribute the 4x to "warm state from test setup". The 1/64 argument cannot explain the 100k to 145k unspent.
   - **Fix:** correct those passages, add the live schedule evidence to the record and the probe (client version, an SSTORE micro-measurement), and note that any Sepolia repricing or a different network invalidates the 2,003,265 figure and needs a re-measurement before reuse.
3. **Minor. The probe's wiring is still untested.** N1 to N4 survive: the 3M precondition, the `valid` flag, the grace wait and the `adapter_applied` predicate. **Fix:** a test with a stubbed RPC that runs `gas_probe` end to end for these cases: finalizable state, finalize landing mid-probe, non-finalizable state, non-monotone probe.
4. **Minor. The probe's simulations send no gas price.** The proxy then skips its charge and kickback, so proxy-level `gasUsed` is about 22.5k lower than a real delivery (298,676 against 321,222). The threshold is unaffected (identical at price 0 and at 991 wei). **Fix:** pass a price near the recent validator price (991 to 1,058 wei) so the retained gas figures match what the chain will charge.
5. **Minor. Other wiring survivors.** N6 (preflight proxy-overhead call), N9 (`send()` journaling), N16 (SIGHUP), N17 (lazy unlock), N18 (generic warning), N19 (`collect` cross-check) and N20 (report `verified` flag). **Fix:** small injected-transport tests for each.
6. **Minor. Two unconditional statements remain in the generated report.** The "NOT achieved" line says the epoch "was finalized by a labelled manual fallback" whenever failures exist, even with no fallback transaction (`report.py:250`). The full-cycle "What this proves" text says the Hook is "read back as FINALIZED" without checking the readback (`report.py:242`). **Fix:** condition both on the recorded data.
7. **Note. `collect` only records and logs a mismatch of RC request gas limits.** It does not fail, and the report does not surface it. A mismatch would reach the retained evidence as a boolean only.
8. **Note. The "RC may still be subscribed" warning is skipped on SIGTERM, SIGHUP and SIGINT.** Those handlers raise `SystemExit`, which the new `except Exception` does not catch. **Fix:** print the warning in the `finally` block when an RC is recorded and not paused.
9. **Note. Stale text and dead code.**
   - `docs/agents/REACTIVE-IMPLEMENTATION.md:9` still says "now `2500000`".
   - The `test_live_mcp_compat.py` docstring says "raised 2,500,000".
   - `README.md:534` still presents "the frozen 600000 callback gas limit" with no mention of the raise.
   - `LIVE_ADAPTER_FRAME_GAS` in `reactive_lane.py` is defined and never used.
10. **Note. `tools.testnet_live` tests that need `cast` (including the calldata byte-for-byte test) still skip on a runner without Foundry.** I did not re-run the clean-runner replay in this delta; round 1's result (skipped=3) still holds for the tests that existed then.

## 5. Would I block the deployment?

**No.** Nothing here blocks a testnet deploy of an RC and adapter at 2,550,000. Before relying on the run as validation:

- Keep the pre-tick probe, but treat its output as advisory until finding 3 is closed.
- Do not describe the gas requirement as a property of the contracts. It is a property of Sepolia's current schedule (finding 2).
- Run 03 remains the only evidence of validator-side delivery and callback-driven finalization.
