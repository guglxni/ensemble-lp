# HOOK-1 Independent Specification Review

## Verdict: PASS

No binding-specification gap was found in the hash-bound HOOK-1 unit. Approval is limited to the shared forecast types, commitment hashing, strict validation, and pair aggregation reviewed here. It is not approval for protocol integration, security, production use, deployment, or submission.

## Frozen-state verification

Independently recomputed SHA-256 for every file in `verification/HOOK-1-REVIEW-MANIFEST.json` before execution and again after removing all temporary probes. All seven hashes matched the manifest both times:

- `protocol/src/types/EnsembleTypes.sol`
- `protocol/src/libraries/ForecastValidation.sol`
- `protocol/test/unit/ForecastValidation.t.sol`
- `protocol/test/Toolchain.t.sol`
- `protocol/foundry.toml`
- `protocol/remappings.txt`
- `protocol/dependencies.lock.json`

Observed toolchain: Forge/Cast `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; build used Solc `0.8.26`. `forge fmt --check` passed. `forge build --sizes --force` compiled 68 files and reported `ForecastValidation` runtime size 1,629 bytes. The pinned v4-core `FullMath.sol` dependency context was inspected. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Specification results

- Constants are exact: `K = 5`, `WAD = 1e18`, `Q_MIN_WAD = 1e12`, and `FORECAST_DOMAIN = keccak256("ENSEMBLELP_OCCUPANCY_V1")`.
- `validate` checks every fixed five-lane vector for the per-lane minimum and exact `WAD` sum. It never normalizes input. Representable invalid sums revert with the exact custom errors exercised by the tests.
- `commitment` uses the required argument order and `keccak256(abi.encode(...))`, including explicit `chainId` and `hook`, signed `int24` tick, fixed `uint256[5]`, and salt. No commitment-time forecast rejection is required by the binding specification.
- Independent Cast ABI encoding and hashing produced domain `0xf6f0213bc2a5943c3ce57ff94195fc4ab688115bd1631e1390a5d9e93c9f3188` and required commitment `0xa05a49c5e75b8f9d3976b1fff096488edd9813921d68fdf6e5bf8506efd541fc`.
- `aggregate` validates both forecasts, requires `weightA + weightB == WAD`, computes the specified `x_k` and `Z`, uses pinned `FullMath.mulDiv` for floors and `mulmod` for remainders, and emits exactly `WAD` total mass.
- For valid inputs, `Z = WAD^2`; the checked products and additions cannot overflow. The residual is bounded by `K - 1 = 4`. Selection uses strict remainder comparison while scanning upward, so equal remainders select the lower bin index. The `selected` guard is consistent with the residual bound.
- Flooring cannot reduce a lane below `Q_MIN_WAD`: the exact weighted lane value is at least the minimum, and residual allocation only increases floors.
- Canonical before/after fixtures and unequal-weight behavior match the required outputs. Zero/one-sided weights are supported when the weight sum is exactly `WAD`.

## Independent adversarial execution

A temporary `protocol/test/review/HOOK1Adversarial.t.sol` invoked the actual public library entrypoints. Its final run was **7 passed, 0 failed, 0 skipped**. Expected aggregation values were generated independently with Python integer arithmetic before execution.

1. **Benign positive control:** canonical equal-weight aggregation returned `[0.10, 0.15, 0.30, 0.225, 0.225]` in WAD units and passed `validate`.
2. **One-sided weights:** `(WAD, 0)` returned `qA` exactly; `(0, WAD)` returned `qB` exactly.
3. **Multiple residual units / largest-remainder order:** with base `B = 200000000000000000`, `qA = [B+1, B+2, B-1, B-2, B]`, `qB = [B,B,B,B,B]`, and weights `(333333333333333333, 666666666666666667)`, two residual units remained. Actual output was `[B, B+1, B, B-1, B]`, matching the independent reference and awarding lanes 2 then 1.
4. **Maximum residual / equal-remainder ties:** with `qA = [B-1,B-1,B-1,B-1,B+4]`, `qB = [B,B,B,B,B]`, and weights `(WAD/5, 4WAD/5)`, all five remainders were equal and four residual units remained. Actual output was `[B,B,B,B,B]`, confirming awards to lower-index lanes 0 through 3.
5. **Minimum-output boundary:** forecasts sharing an exact `Q_MIN_WAD` lane aggregated with one-third/two-thirds weights preserved that lane at exactly `Q_MIN_WAD`; the complete output passed `validate`.
6. **Oversized weight sum:** valid forecasts with `weightA = type(uint256).max` and `weightB = 1` reverted with checked-arithmetic panic `0x11`; no aggregation was returned.
7. **Oversized probability sum:** all lanes met `Q_MIN_WAD`, but two `type(uint256).max` lanes caused checked-arithmetic panic `0x11`; no invalid forecast was accepted or normalized.

The temporary probe and its review directory were removed. The final integrated run after cleanup executed both suites: **21 passed, 0 failed, 0 skipped**. Programmatic source parsing found all 19 named `ForecastValidation` test identities exactly once; the two toolchain tests also executed. Test discovery was nonzero.

## Optional quality suggestion (not a specification finding)

Extreme invalid inputs whose mathematical sums exceed `uint256` currently reject through Solidity checked-arithmetic panic `0x11`, rather than `InvalidProbabilitySum` / `InvalidWeightSum`. The binding specification requires rejection and does not mandate a custom error for this unrepresentable-sum case, so this does not block PASS. If uniform diagnostics are desired later, add explicit overflow-safe rejection with a dedicated overflow error or a deliberately specified payload; do not encode a wrapped value as `actualSum`.
