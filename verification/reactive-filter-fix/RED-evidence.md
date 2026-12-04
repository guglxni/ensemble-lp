# RED evidence: new tests against the frozen (old) filter

Old source under test: `protocol/src/reactive/EnsembleEpochReactive.sol` at commit ed37ccf, sha256 `05fa525ef8518fe0a5ebd77a5f4ddf5eb786465eaff4367c43c30201cd3b81bd`.
Command (cwd `protocol/`): `forge test --offline --match-path 'test/reactive/{EnsembleEpochReactive,ReactiveKeeperFuzz}.t.sol'`
Tests: the new real-shape tests (captured Lasna block 9804500 record, negative controls, fuzz over the real shape), test hashes as in `green-results.md` except `EnsembleEpochReactive.t.sol`, which only gained per-vector labels afterwards.
Forge exit code: 1 (10 failed, 16 passed of 26). The new source was restored afterwards (sha256 `ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c`).

The first RED run (same tests, before the labelled-vector refactor; EnsembleEpochReactive.t.sol only) is the second section below.

## RED run 2: EnsembleEpochReactive + ReactiveKeeperFuzz (raw filtered output)

ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c
[FAIL: assertion failed: 0 != 1] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1067760)
[FAIL: log != expected log] test_exactTickRequestsCanonicalBoundedCallback() (gas: 1066604)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_replayOfCapturedRecordYieldsIdenticalRequestKey() (gas: 1072104)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsCronIdentityAndExactDuplicate() (gas: 1071588)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsEveryLaneField() (gas: 1070889)
[FAIL: next call did not revert as expected] test_resumeRequiresConfiguredCallbackAndRemainingBudget() (gas: 1992867)
[FAIL: ignored: 1 != 0] test_supersededShapeNoLongerRequestsCallback() (gas: 1280880)
[FAIL: next call did not revert as expected] test_systemRequestRevertRollsBackBudget() (gas: 1085318)
[FAIL: assertion failed: 0 != 1] test_unsetAndExhaustedConfigurationsReturnWithoutCallback() (gas: 1072939)
Suite result: FAILED. 12 passed; 9 failed; 0 skipped; finished in 2.39ms (3.84ms CPU time)
[FAIL: assertion failed: 0 != 1; counterexample: calldata=0x1da7a2be0000000000000000000002fb2c8455d7023bad957a89efcd668ee79c115f215100000000000000b0e64ec5e085c23b16c288d7
Suite result: FAILED. 4 passed; 1 failed; 0 skipped; finished in 30.44ms (93.96ms CPU time)
Ran 2 test suites in 31.25ms (32.83ms CPU time): 16 tests passed, 10 failed, 0 skipped (26 total tests)
[FAIL: assertion failed: 0 != 1] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1067760)
[FAIL: log != expected log] test_exactTickRequestsCanonicalBoundedCallback() (gas: 1066604)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_replayOfCapturedRecordYieldsIdenticalRequestKey() (gas: 1072104)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsCronIdentityAndExactDuplicate() (gas: 1071588)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsEveryLaneField() (gas: 1070889)
[FAIL: next call did not revert as expected] test_resumeRequiresConfiguredCallbackAndRemainingBudget() (gas: 1992867)
[FAIL: ignored: 1 != 0] test_supersededShapeNoLongerRequestsCallback() (gas: 1280880)
[FAIL: next call did not revert as expected] test_systemRequestRevertRollsBackBudget() (gas: 1085318)
[FAIL: assertion failed: 0 != 1] test_unsetAndExhaustedConfigurationsReturnWithoutCallback() (gas: 1072939)
[FAIL: assertion failed: 0 != 1; counterexample: calldata=0x1da7a2be0000000000000000000002fb2c8455d7023bad957a89efcd668ee79c115f215100000000000000b0e64ec5e085c23b16c288d7
forge exit=1

---
exit_code: 0
elapsed_ms: 6605
ended_at: 2026-12-03T05:23:24.901Z
---

## RED run 1: EnsembleEpochReactive only (raw filtered output)

Ran 21 tests for test/reactive/EnsembleEpochReactive.t.sol:EnsembleEpochReactiveTest
[FAIL: assertion failed: 0 != 1] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1067760)
[PASS] test_constructorPerformsExactRcOwnedCronSubscription() (gas: 1037880)
[PASS] test_constructorRejectsWrongChain() (gas: 39140)
[PASS] test_constructorRejectsZeroAndUnsupportedLaneFields() (gas: 247968)
[FAIL: log != expected log] test_exactTickRequestsCanonicalBoundedCallback() (gas: 1066604)
[PASS] test_malformedOrMismatchedCronLogsReturnWithoutCallback() (gas: 1112761)
[PASS] test_pauseAndResumeAreOwnerOnly() (gas: 1060986)
[PASS] test_pauseUnsubscribesAndStopsCallbacks() (gas: 1057619)
[PASS] test_payAndCoverDebtUseOnlySystemProvider() (gas: 1080316)
[PASS] test_paymentFailuresRevert() (gas: 1094612)
[PASS] test_reactRejectsNonSystemCaller() (gas: 1064750)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_replayOfCapturedRecordYieldsIdenticalRequestKey() (gas: 1072104)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsCronIdentityAndExactDuplicate() (gas: 1071588)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsEveryLaneField() (gas: 1070889)
[PASS] test_resumeCoversDebtAndPreservesRequestBudget() (gas: 1140730)
[FAIL: next call did not revert as expected] test_resumeRequiresConfiguredCallbackAndRemainingBudget() (gas: 1992867)
[PASS] test_setCallbackIsOwnerOnlyNonzeroOneTimeAndEmitsLane() (gas: 1066806)
[FAIL: assertion failed: 1 != 0] test_supersededShapeNoLongerRequestsCallback() (gas: 1280583)
[FAIL: next call did not revert as expected] test_systemRequestRevertRollsBackBudget() (gas: 1085318)
[FAIL: assertion failed: 0 != 1] test_unsetAndExhaustedConfigurationsReturnWithoutCallback() (gas: 1072939)
[PASS] test_unsetCallbackAndNonSystemCallerOnRealShape() (gas: 1067980)
Suite result: FAILED. 12 passed; 9 failed; 0 skipped; finished in 6.73ms (9.55ms CPU time)
Ran 1 test suite in 11.84ms (6.73ms CPU time): 12 tests passed, 9 failed, 0 skipped (21 total tests)
[FAIL: assertion failed: 0 != 1] test_capturedRealLasnaCron100RecordRequestsCallback() (gas: 1067760)
[FAIL: log != expected log] test_exactTickRequestsCanonicalBoundedCallback() (gas: 1066604)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_replayOfCapturedRecordYieldsIdenticalRequestKey() (gas: 1072104)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsCronIdentityAndExactDuplicate() (gas: 1071588)
[FAIL: panic: arithmetic underflow or overflow (0x11)] test_requestKeyBindsEveryLaneField() (gas: 1070889)
[FAIL: next call did not revert as expected] test_resumeRequiresConfiguredCallbackAndRemainingBudget() (gas: 1992867)
[FAIL: assertion failed: 1 != 0] test_supersededShapeNoLongerRequestsCallback() (gas: 1280583)
[FAIL: next call did not revert as expected] test_systemRequestRevertRollsBackBudget() (gas: 1085318)
[FAIL: assertion failed: 0 != 1] test_unsetAndExhaustedConfigurationsReturnWithoutCallback() (gas: 1072939)

