# GREEN results after the callback gas change (2026-12-03)

Hashes (sha256):
1be1f338865a7ae4e371123912053fb788d38413713b3f8f1dfacd5e9d9bef67  protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol
b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab  protocol/src/reactive/EnsembleReactiveAdapter.sol
c69ec05b99a0a9350d52441f659227ddb41b40d208e1b59dce4778179e3feba4  protocol/test/reactive/EnsembleEpochReactive.t.sol
156a3a6ee387c96fe35a31f3d9aa358151a8ec2915257f3f57dc24a7db46741a  protocol/test/reactive/ReactiveKeeperIntegration.t.sol
b38a2d2e331273ea4430df8bc86777ba993dc52c25c9abfd495446549bba21d5  tools/testnet_live/reactive_lane.py
bbf498fd5c7ece981b3a29c8ec54afbb47a1f4fc0f37d07e41576736dcb07507  tools/reactive/monitor.py
d674761b941845be364e2a48facde64e077ad98466624404563454ab1754418d  tools/reactive/tests/test_live_mcp_compat.py
26e0111be69befed3578ab306b4f1c8a72fd1ee20dca682d05ea113f29b9bb3f  .github/workflows/ci.yml

## Forge (cwd protocol/)
- forge fmt --check: exit 0
- forge test --offline --match-path test/reactive/*: 61 passed, 0 failed, 0 skipped (RED run: 59 passed, 2 failed, see RED-evidence.md)
- forge build --sizes --skip test --skip script: EnsembleEpochReactive 3,665 B runtime, EnsembleReactiveAdapter 4,208 B (limit 24,576)
- full suite in the CI batches of four files (script verification/reactive-gas-fix/ci_forge.sh, same loop as .github/workflows/ci.yml, plus --offline): 10 batches over 39 test files: 19+17+16+11+41+49+56+38+86+16 = 349 passed, 0 failed, 0 skipped

## Python
- tools/tests:
    Ran 77 tests in 1.023s
    
    OK
- tools/testnet_live (discover -t . -p test_*.py, the new CI step):
    Ran 45 tests in 0.032s
    
    OK
- tools/reactive/tests (the new CI step; also run with a scrubbed environment, writable HOME only, no Foundry on PATH and the default sandbox network limits: 157 passed before this change; 160 now):
    Ran 160 tests in 12.527s
    
    OK
