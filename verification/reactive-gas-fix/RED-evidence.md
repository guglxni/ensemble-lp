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
