# HOOK-1 Independent Quality and Security Review

## Verdict: APPROVED

No CRITICAL or IMPORTANT quality/security issue was found. This approval is bound to the seven file hashes in `verification/HOOK-1-REVIEW-MANIFEST.json` and covers only local HOOK-1 five-bin validation, exact commitment hashing, and deterministic two-curator aggregation. It is not production, protocol-integration, economic, deployment, or submission approval.

## Frozen-state and execution evidence

- Programmatically recomputed all seven manifest SHA-256 hashes before execution and again after deleting the temporary probe. Every hash matched; there were zero mismatches.
- Observed Forge/Cast `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; the probe compiled with Solc `0.8.26` under the frozen configuration.
- `forge fmt --check`: passed.
- Final integrated `forge test --offline -vvv`: **21 passed, 0 failed, 0 skipped**, comprising all 19 named `ForecastValidationTest` tests and both `ToolchainTest` tests. Test discovery was nonzero.
- Temporary public-entrypoint probe: **3 passed, 0 failed, 0 skipped**. Its property test was then rerun with **4,096 fuzz cases**, also passing.
- `forge inspect ForecastValidation abi` exposed only `validate`, `commitment`, and `aggregate`, all `pure`, plus the three declared errors. No state-mutating or external-call entrypoint was exposed.
- The probe file and `protocol/test/review/` directory were removed. No production, test, configuration, dependency, or manifest file was changed. No network, Git, RPC, deployment, credential, publication, or submission operation was performed.

## Findings

### CRITICAL

None.

### IMPORTANT

None.

### MINOR: overflow diagnostics are generic, but rejection is safe and specification-compliant

For mathematical sums above `uint256`, checked addition reverts with panic `0x11` before `InvalidProbabilitySum` or `InvalidWeightSum` can be constructed. Reproducible examples are:

- `validate([type(uint256).max, type(uint256).max, Q_MIN_WAD, Q_MIN_WAD, Q_MIN_WAD])`;
- `aggregate(validA, validB, type(uint256).max, 1)`.

This is a diagnostic limitation only. The inputs still fail closed, no wrapped sum is returned or accepted, the functions are pure, and the binding specification does not require a custom error for an unrepresentable sum. It does not block approval. If uniform off-chain diagnostics are desired later, specify and test an explicit overflow-safe error path rather than encoding a wrapped `actualSum`.

## Correctness and security analysis

- `validate` checks all five lanes for `Q_MIN_WAD`, accumulates with checked arithmetic, and requires exact `WAD`; it never normalizes input.
- For valid forecasts and weights, `weightA + weightB == WAD` implies `z == WAD^2`. Every checked product and sum is bounded by `WAD^2`, so valid aggregation cannot overflow and `z` cannot be zero.
- `FullMath.mulDiv(x[i], WAD, z)` therefore computes `floor(x[i] / WAD)`. The corresponding `mulmod` remainder has the same ordering as `x[i] % WAD`. The independent reduced-reference fuzz oracle used these reduced expressions without `FullMath` or `mulmod` and matched the public entrypoint exactly.
- The residual is at most `K - 1 = 4`. The residual loop is consequently bounded, `selected` prevents duplicate awards, and `best == K || ...` short-circuits before any `remainders[best]` access. Strict `>` scanning preserves lower-index tie breaking.
- Flooring cannot take a lane below `Q_MIN_WAD`: the exact weighted lane value is at least that minimum, and residual allocation only adds mass. Exact zero/one-sided weights return the corresponding forecast unchanged.
- All loops have fixed bounds; there is no attacker-controlled unbounded iteration, external call, state access, or denial-of-service vector beyond normal transaction gas metering.
- `commitment` uses the specified `keccak256(abi.encode(...))` order and static ABI types, including explicit chain/hook binding and signed `int24`. The independent known-answer test anchors the exact encoding and salt binding; no dynamic-type encoding ambiguity is present.
- The pinned `FullMath.sol` context is MIT-licensed and its denominator/result guards are effective here. The broader mixed v4-core license boundary remains accurately limited to a local non-production harness; no production-use grant is inferred.
- No secrets, credentials, debug backdoors, scope creep, or unexpected compiler/library behavior were found in the review surface.

## Independent adversarial and benign execution

Expected directed outputs were generated beforehand with Python integer arithmetic, independently of Solidity and `FullMath`, and all calls went through the actual public library entrypoints.

### Benign positive control

- `qA = [70000000000000000, 130000000000000000, 310000000000000000, 240000000000000000, 250000000000000000]`
- `qB = [180000000000000000, 90000000000000000, 220000000000000000, 270000000000000000, 240000000000000000]`
- `weightA = 333333333333333333`, `weightB = 666666666666666667`
- Expected and actual: `[143333333333333334, 103333333333333333, 250000000000000000, 260000000000000000, 243333333333333333]`.
- The result also passed public `validate`.

### New adversarial residual-order case

- `qA = [492088323423360326, 34562388202187412, 10839188229690270, 21245114940070419, 441264985204691573]`
- `qB = [143470053134130880, 286418813159908921, 276389119872428989, 230918301271075638, 62803712562455572]`
- `weightA = 347366246674245107`, `weightB = 652633753325754893`
- Independent remainders: `[842996144765820722, 510958376688093537, 947820072634802067, 716782574697786567, 981442831213497107]`.
- Four residual units must be awarded in lane order `4, 2, 0, 3`, exercising non-monotonic distinct remainders and all but one `selected` slot.
- Expected and actual: `[264568273206568010, 198932392121551529, 184146036813088485, 158084913507044722, 194268384351747254]`.
- The result also passed public `validate`.

### Property check

The temporary fuzz test constructed exact valid forecasts with sorted random cuts, assigned every lane an initial `Q_MIN_WAD`, and sampled weights across the full `0..WAD` domain without assumption-based rejection. It compared public `aggregate` byte-for-byte by lane against the reduced integer reference and called public `validate` on both inputs and output. All **4,096** executed cases passed.

## Test-quality assessment and optional hardening

The permanent suite has meaningful negative controls, exact specified custom errors, an independent commitment known answer, unequal-weight and deterministic-remainder fixtures, and nonzero toolchain deployment evidence. No vacuous or zero-test acceptance was observed. The toolchain tests are correctly labeled as harness evidence, not hook integration.

Optional hardening only: promote the reduced-reference property test into the permanent suite when a later task is authorized to change tests. Its absence is not a current correctness or security blocker because the directed tests, arithmetic bounds, and independent 4,096-case execution passed on the frozen bytes.
