# RED evidence: gas-limit tests against CALLBACK_GAS_LIMIT = 600000

Source under test: protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol with `CALLBACK_GAS_LIMIT = 600000` (sha256 17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed).
Command (cwd protocol/): `forge test --offline --match-path 'test/reactive/*'`. Forge tests: 59 passed, 2 failed (the two new gas tests).
Python RED (same change): `python3 -m unittest tools.testnet_live.test_reactive_lane` -> FAILED (failures=2, errors=4) before the runner constants/gate existed.

[FAIL: assertion failed: 60000000 < 246903000] test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin() (gas: 3499)
[FAIL: assertion failed: 600000 != 2500000] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1275690)
Suite result: FAILED. 21 passed; 2 failed; 0 skipped; finished in 24.57ms (31.92ms CPU time)
Suite result: ok. 13 passed; 0 failed; 0 skipped; finished in 28.54ms (113.18ms CPU time)
Suite result: ok. 5 passed; 0 failed; 0 skipped; finished in 46.25ms (176.73ms CPU time)
Ran 4 test suites in 46.61ms (101.82ms CPU time): 59 tests passed, 2 failed, 0 skipped (61 total tests)
[FAIL: assertion failed: 60000000 < 246903000] test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin() (gas: 3499)
[FAIL: assertion failed: 600000 != 2500000] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1275690)

---
exit_code: 0
elapsed_ms: 33335
ended_at: 2026-12-03T06:57:56.497Z
---

## Round 2 (2,550,000): RED

After the pre-finalize state reconstruction measured the whole proxy path at 2,004,687 (verification/reactive-gas-fix/prefinalize-state-simulation.json), 2,500,000 has only a 24.7% margin, below the 25% rule. Tests were updated first to 2,550,000 / the new rule and failed against the 2,500,000 constant:

[FAIL: assertion failed: 250000000 < 250585875] test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin() (gas: 3499)
[FAIL: assertion failed: 2500000 != 2550000] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1275690)
Suite result: FAILED. 21 passed; 2 failed; 0 skipped; finished in 14.53ms (27.38ms CPU time)
[FAIL: assertion failed: 250000000 < 250585875] test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin() (gas: 3499)
[FAIL: assertion failed: 2500000 != 2550000] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1275690)

---
exit_code: 0
elapsed_ms: 16937
ended_at: 2026-12-03T08:10:27.197Z
---

Python (same step): python3 -m unittest tools.testnet_live.test_reactive_lane -> FAILED (failures=2, errors=3) before the runner constants changed.
