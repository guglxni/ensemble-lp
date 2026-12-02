# HOOK-1 Implementation Receipt

## Scope and status

Implemented shared five-bin forecast constants, strict probability validation, domain-separated commitment hashing, and deterministic two-curator weighted aggregation. This receipt covers local unit and toolchain verification only. It does not claim hook/protocol integration, deployment, submission readiness, or external publication.

All changes are uncommitted. No Git, deployment, transaction, RPC, credential, or submission operation was performed.

## Modified paths

- `protocol/src/types/EnsembleTypes.sol`
- `protocol/src/libraries/ForecastValidation.sol`
- `protocol/test/unit/ForecastValidation.t.sol`
- `verification/HOOK-1-IMPLEMENTATION.md`

No coordinator-owned configuration, remapping, dependency, or existing test file was edited.

## Implemented semantics

- `K = 5`, ordered as far-below, below, center, above, far-above.
- `WAD = 1e18`, `Q_MIN_WAD = 1e12`.
- `FORECAST_DOMAIN = keccak256("ENSEMBLELP_OCCUPANCY_V1")`.
- Validation rejects any lane below `Q_MIN_WAD`, including zero, with `ProbabilityBelowMinimum(index, value)` and rejects any total other than exactly `WAD` with `InvalidProbabilitySum(actualSum)`. No normalization is performed.
- Commitment uses exactly `keccak256(abi.encode(FORECAST_DOMAIN, chainId, hook, poolId, epoch, openingReferenceTick, gridHash, rosterHash, curator, qWad, salt))` with explicit `chainId` and `hook` arguments.
- Aggregation validates both forecasts and requires `weightA + weightB == WAD`, rejecting zero, smaller, and larger totals with `InvalidWeightSum(actualSum)`.
- Aggregation computes checked `x_k` and `Z`, uses pinned `v4-core/src/libraries/FullMath.sol:mulDiv` for floors, computes remainders with `mulmod`, and distributes residual units by largest remainder with lower-index tie breaking. No floats or `unchecked` blocks are used.
- Solidity fixed arrays enforce five lanes at compile time. Wrong-length JSON remains an adapter concern and no fake wrong-length Solidity test was added.

## Strict vertical RED/GREEN evidence

Every behavioral test was added individually and run before its production behavior. Earlier test identities were preserved. For each row below, the exact commands were:

```bash
# RED
forge test --match-path test/unit/ForecastValidation.t.sol --match-test <TEST_IDENTITY> -vvv

# GREEN, after the minimal implementation for that behavior
forge test --match-path test/unit/ForecastValidation.t.sol --match-test <TEST_IDENTITY> -vvv && forge test --match-path test/unit/ForecastValidation.t.sol -vvv
```

All commands were run from `protocol/`.

| # | Test identity | Observed RED result | Observed GREEN result |
|---|---|---|---|
| 1 | `test_sharedForecastConstants` | Exit 1: `src/types/EnsembleTypes.sol` missing | Exit 0; focused pass, full unit file 1/1 |
| 2 | `test_validateAcceptsCanonicalForecast` | Exit 1: `src/libraries/ForecastValidation.sol` missing | Exit 0; focused pass, full unit file 2/2 |
| 3 | `test_validateRejectsLanesBelowMinimum` | Exit 1: `ProbabilityBelowMinimum` missing | Exit 0; focused pass, full unit file 3/3 |
| 4 | `test_validateRejectsInvalidProbabilitySums` | Exit 1: `InvalidProbabilitySum` missing | Exit 0; focused pass, full unit file 4/4 |
| 5 | `test_commitmentBindsChainId` | Exit 1: `commitment` missing | Exit 0; focused pass, full unit file 5/5 |
| 6 | `test_commitmentBindsHook` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 6/6 |
| 7 | `test_commitmentBindsPoolId` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 7/7 |
| 8 | `test_commitmentBindsEpoch` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 8/8 |
| 9 | `test_commitmentBindsOpeningReferenceTick` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 9/9 |
| 10 | `test_commitmentBindsGridHash` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 10/10 |
| 11 | `test_commitmentBindsRosterHash` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 11/11 |
| 12 | `test_commitmentBindsCurator` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 12/12 |
| 13 | `test_commitmentBindsForecast` | Exit 1: mutated and baseline digests were equal | Exit 0; focused pass, full unit file 13/13 |
| 14 | `test_commitmentMatchesKnownAnswer` | Exit 1: actual `0x3f0a2ca67d20d950633e968096ed845d872340c13a78f9b6a6876cb95d323e7f` did not match the independently generated digest because salt was not yet encoded | Exit 0; focused pass, full unit file 14/14 |
| 15 | `test_aggregateCanonicalFixtures` | Exit 1: `aggregate` missing | Exit 0; focused pass, full unit file 15/15 |
| 16 | `test_aggregateRejectsInvalidForecasts` | Exit 1: invalid forecast call did not revert | Exit 0; focused pass, full unit file 16/16 |
| 17 | `test_aggregateRejectsInvalidWeightSums` | Exit 1: `InvalidWeightSum` missing | Exit 0; focused pass, full unit file 17/17 |
| 18 | `test_aggregateSupportsUnequalValidWeights` | Exit 1: lane 1 returned `150000000000000000`, expected `125000000000000000` | Exit 0; focused pass, full unit file 18/18 |
| 19 | `test_aggregateUsesDeterministicLargestRemainder` | Exit 1: lane 0 returned `200000000000000000`, expected `200000000000000001`; floor-only result was one unit short | Exit 0; focused pass, full unit file 19/19 |

Harness corrections before valid RED/GREEN evidence: an incorrect relative import was fixed before cycle 1; invalid file-level NatSpec was replaced with ordinary comments during cycle 1 GREEN; library entrypoints were made `public` so Foundry `expectRevert` observes exact custom errors at an external call boundary in cycle 3; and the reserved identifier `after` was renamed before cycle 15 RED. These were harness/compile corrections, not behavioral passes.

## Independent known-answer commitment

Generated outside Solidity with Foundry `cast 1.5.0-stable`, using `cast abi-encode` for the independent ABI encoding and `cast keccak` for the digest. The exact command was:

```bash
DOMAIN=$(cast keccak "ENSEMBLELP_OCCUPANCY_V1") && ENCODED=$(cast abi-encode "f(bytes32,uint256,address,bytes32,uint256,int24,bytes32,bytes32,address,uint256[5],bytes32)" "$DOMAIN" 31337 0x0000000000000000000000000000000000001001 0x0000000000000000000000000000000000000000000000000000000000001111 42 -123456 0x0000000000000000000000000000000000000000000000000000000000002222 0x0000000000000000000000000000000000000000000000000000000000003333 0x0000000000000000000000000000000000002002 "[100000000000000000,200000000000000000,400000000000000000,200000000000000000,100000000000000000]" 0x0000000000000000000000000000000000000000000000000000000000004444) && DIGEST=$(cast keccak "$ENCODED") && printf 'DOMAIN=%s\nENCODED=%s\nDIGEST=%s\n' "$DOMAIN" "$ENCODED" "$DIGEST"
```

Observed output:

```text
DOMAIN=0xf6f0213bc2a5943c3ce57ff94195fc4ab688115bd1631e1390a5d9e93c9f3188
DIGEST=0xa05a49c5e75b8f9d3976b1fff096488edd9813921d68fdf6e5bf8506efd541fc
```

`test_commitmentMatchesKnownAnswer` asserts this exact digest and also verifies that mutating salt changes the commitment. Separate tests cover chain ID, hook, pool ID, epoch, opening reference tick, grid hash, roster hash, curator, and forecast mutations.

## Final test identities

The final source was parsed programmatically: 19 unique test identities, matching the 19 executed tests.

1. `test_sharedForecastConstants`
2. `test_validateAcceptsCanonicalForecast`
3. `test_validateRejectsLanesBelowMinimum`
4. `test_validateRejectsInvalidProbabilitySums`
5. `test_commitmentBindsChainId`
6. `test_commitmentBindsHook`
7. `test_commitmentBindsPoolId`
8. `test_commitmentBindsEpoch`
9. `test_commitmentBindsOpeningReferenceTick`
10. `test_commitmentBindsGridHash`
11. `test_commitmentBindsRosterHash`
12. `test_commitmentBindsCurator`
13. `test_commitmentBindsForecast`
14. `test_commitmentMatchesKnownAnswer`
15. `test_aggregateCanonicalFixtures`
16. `test_aggregateRejectsInvalidForecasts`
17. `test_aggregateRejectsInvalidWeightSums`
18. `test_aggregateSupportsUnequalValidWeights`
19. `test_aggregateUsesDeterministicLargestRemainder`

## Final verification commands and results

Run from `protocol/` with `forge 1.5.0-stable` and Solc `0.8.26`:

```bash
forge fmt --check src/types/EnsembleTypes.sol src/libraries/ForecastValidation.sol test/unit/ForecastValidation.t.sol
```

Exit 0; formatting clean.

```bash
forge lint src/libraries/ForecastValidation.sol
```

Exit 0; compiler successful and no lint diagnostics. The narrow `asm-keccak256` suppression on `commitment` documents the mandatory `keccak256(abi.encode(...))` specification.

```bash
forge build --sizes --force
```

Exit 0; 68 files compiled successfully. `ForecastValidation`: runtime 1,629 bytes, initcode 1,659 bytes, runtime margin 22,947 bytes, initcode margin 47,493 bytes. A forced build was used after a lint-scoped invocation produced a cached size table that omitted the new library; the forced table includes it.

```bash
forge test --match-path test/unit/ForecastValidation.t.sol -vvv
```

Exit 0; 19 passed, 0 failed, 0 skipped.

```bash
forge test --match-path 'test/Toolchain.t.sol' -vvv
```

Exit 0; 2 passed, 0 failed, 0 skipped, including deployment of the pinned `PoolManager`.

```bash
forge test
```

Exit 0; 2 suites, 21 passed, 0 failed, 0 skipped.

## Final source SHA-256

```text
1daf5f4e5f58c062ad0294ca2359b6939d32867091244f17d52ac4da2945ee4c  protocol/src/types/EnsembleTypes.sol
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
```
