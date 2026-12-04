# GREEN results after the callback gas change (2026-12-03, final value 2,550,000)

Hashes (sha256):
a27510783f196be18a5a0740962d843212a4572bda088ad9656be7accd258047  protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol
b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab  protocol/src/reactive/EnsembleReactiveAdapter.sol
c55c6f76c714a37664b7b14783f06b98364500df63045efaa57de39885456a23  protocol/test/reactive/EnsembleEpochReactive.t.sol
156a3a6ee387c96fe35a31f3d9aa358151a8ec2915257f3f57dc24a7db46741a  protocol/test/reactive/ReactiveKeeperIntegration.t.sol
f3587aee9dffb569673f31a3c624aa83719768e91884f3c6ff7ce7e599e5a5af  tools/testnet_live/reactive_lane.py
b6f04b0594056d3481508397c7c94df1b90906e18d606f68109be833485288ec  tools/testnet_live/report.py
048552c770ed578d826cbe82ff95073e39c33f504cdbd38f26f06e76678b988c  tools/reactive/monitor.py
b01962ce4ad4414090cabf994dadab520e91a8d2e12ebb8e2c89817c9140fcff  tools/reactive/tests/test_live_mcp_compat.py
26e0111be69befed3578ab306b4f1c8a72fd1ee20dca682d05ea113f29b9bb3f  .github/workflows/ci.yml

## Forge (cwd protocol/)
- forge fmt --check: exit 0
- forge test --offline --match-path test/reactive/*: 61 passed, 0 failed, 0 skipped (RED runs: 59/2 failed for 2,500,000 -> then 2,550,000 constants; see RED-evidence.md)
- forge build --sizes --skip test --skip script: EnsembleEpochReactive 3,665 B runtime, EnsembleReactiveAdapter 4,208 B (limit 24,576)
- full suite in the CI batches of four files (verification/reactive-gas-fix/ci_forge.sh, same loop as .github/workflows/ci.yml plus --offline): 10 batches over 39 test files: 19+17+16+11+41+49+56+38+86+16 = 349 passed, 0 failed, 0 skipped
- check_rc_source (explicit kinds) on the final sources: reactive OK_SOURCE, callback OK_SOURCE (verification/reactive-mcp/lasna-testnet-03/)

## Python
- tools/tests: Ran 77 tests in 1.199s OK
- tools/testnet_live (discover -t . -p test_*.py, the CI step): Ran 66 tests in 0.096s OK
- tools/reactive/tests (the CI step; outside the sandbox; also green with a scrubbed environment, writable HOME only and no Foundry on PATH): Ran 161 tests in 14.456s OK
