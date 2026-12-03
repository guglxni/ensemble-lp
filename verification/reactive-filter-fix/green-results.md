# GREEN results after the filter change (2026-12-03)

Working directory protocol/ (Forge). Hashes at the final run (sha256):
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol
2b5a2215b7911c73b467162c55e3a7e556cbd7dc984883d2b3c88307ab650635  protocol/test/reactive/EnsembleEpochReactive.t.sol
bd62b877a5746f17be6f5e041abc331aa6dc79615078fcf8482291551a58b1c9  protocol/test/reactive/ReactiveKeeperFuzz.t.sol
6c7f764e086380861e998e89b56a7541f5bcdb78c3fbea957e7ec1eaaa7357f1  tools/reactive/monitor.py
c92dab5f1ef37d24b0f0ad042f359faf87cc465b3248aafcf90af679fd9039bb  tools/reactive/tests/test_live_mcp_compat.py

## forge test --offline --match-path test/reactive/* (exit 0)
command (as run): "cd /Users/aaryanguglani/Projects/ensemble-lp/protocol && forge fmt --check; echo fmt=$?; forge test --offline --match-path 'test/reactive/*' 2>&1 | grep -E \"FAIL|Suite result|tests passed|REACTIVE_\" | head -20"
Suite result: ok. 13 passed; 0 failed; 0 skipped; finished in 23.66ms (120.97ms CPU time)
Suite result: ok. 20 passed; 0 failed; 0 skipped; finished in 23.57ms (3.28ms CPU time)
Suite result: ok. 21 passed; 0 failed; 0 skipped; finished in 23.69ms (8.79ms CPU time)
Suite result: ok. 5 passed; 0 failed; 0 skipped; finished in 44.87ms (187.03ms CPU time)
Ran 4 test suites in 45.71ms (115.80ms CPU time): 59 tests passed, 0 failed, 0 skipped (59 total tests)

## forge build --sizes --skip test --skip script (EIP-170 limit 24,576 B)
| Contract                      | Runtime Size (B) | Initcode Size (B) | Runtime Margin (B) | Initcode Margin (B) |
| EnsembleEpochReactive         | 3,665            | 4,581             | 20,911             | 44,571              |
| EnsembleReactiveAdapter       | 4,208            | 4,823             | 20,368             | 44,329              |

## forge test --offline (full, exit 0)
Ran 42 test suites in 297.51ms (2.28s CPU time): 347 tests passed, 0 failed, 0 skipped (347 total tests)

forge fmt --check: exit 0

Re-run after the labelled-vector refactor of EnsembleEpochReactive.t.sol: `forge test --offline --match-path 'test/reactive/*'` -> 59 passed, 0 failed, 0 skipped; `forge fmt --check` exit 0. The full 347-test run and the sizes build were taken before that test-only refactor; the contract source hash is unchanged since.

Python: `python3 -m unittest discover -s tools/reactive/tests` -> 152 OK (138 existing + 14 new live-MCP/cron-policy tests, run outside the sandbox); `python3 -m unittest discover -s tools/tests` -> 77 OK.
