# GREEN results after the filter change (2026-12-03)

Working directory protocol/. Source hashes (sha256):
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol
995412ae5faa65b379ecd18d2cec4fd537394c461d636e9d3570fd6e2778f3b1  protocol/test/reactive/EnsembleEpochReactive.t.sol
bd62b877a5746f17be6f5e041abc331aa6dc79615078fcf8482291551a58b1c9  protocol/test/reactive/ReactiveKeeperFuzz.t.sol

## forge test --offline --match-path test/reactive/* (exit 0)
command: "cd /Users/aaryanguglani/Projects/ensemble-lp/protocol && forge fmt --check; echo fmt=$?; forge test --offline --match-path 'test/reactive/*' 2>&1 | grep -E \"FAIL|Suite result|tests passed|REACTIVE_\" | head -20"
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
