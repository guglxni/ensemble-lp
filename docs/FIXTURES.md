---
document: ensemble-lp-fixtures
version: 0.1.0
state: synthetic shared reference data; not actual market or code execution evidence
---

# Shared fixtures, units and historical error artifacts

## Canonical fixture class

The authoritative data file is [`../research/integrator/math-fixture.json`](../research/integrator/math-fixture.json). Its Decimal helper prints the fixture; consult that file for exact serialized values. Probability/weight vectors are stored as decimal strings; intended Solidity inputs are integer WAD. A frontend must label units explicitly and convert to percent only for display.

Shared ordering:

```text
index:               0              1         2         3            4
label:          far-below         below     center     above     far-above
```

Alice initial `[0.10,0.20,0.40,0.20,0.10]`, Alice changed `[0.10,0.15,0.50,0.15,0.10]`, Bob `[0.10,0.10,0.20,0.25,0.35]`; each vector sums to 1 under the reference representation. The synthetic UI example starts with two curators at equal weights `[0.5,0.5]`.

| Derived group | Formula | Exact expected array |
|---|---|---|
| initial aggregate | `.5*A_initial+.5*B` | `[0.10,0.15,0.30,0.225,0.225]` |
| changed aggregate | `.5*A_changed+.5*B` | `[0.10,0.125,0.35,0.20,0.225]` |
| A deliberate change | Synthetic input edit only; not historical reweighting | Moves 5 percentage points from each adjacent bin into center |
| B source identity / weight | Unchanged in this synthetic comparison | Same vector `[0.10,0.10,0.20,0.25,0.35]`, prior weight `0.50` |

The retrieved specification and standards define the cohort-lock and after-application measurement boundaries. Use [ARCHITECTURE.md](../ARCHITECTURE.md) for exact receipt semantics; this fixture does not create its own timing formula.

## Separate score/update fixture

Inputs for relative-log-score component:

```text
A = A_initial (NOT A_changed for this independent example)
B = original B
q0 = [0.20,0.20,0.20,0.20,0.20]
y = [0.05,0.15,0.40,0.25,0.15]
eta = 0.2
tau = 0.01
D = 2
```

The score and weight values are synthetic reference outputs, not LP returns; their formulas and parameters are defined authoritatively in [MATH.md](../MATH.md).

The A-changed comparison and A-initial score example are separate vectors; actual observation, measurement window and eligibility follow [ARCHITECTURE.md](../ARCHITECTURE.md). Occupancy scores and LP economics are separate records.

For historical examples used to detect incorrect sign, [`../research/integrator/math-fixture-negative-sign-error.json`](../research/integrator/math-fixture-negative-sign-error.json) is **invalid and explicitly excluded**. [`../research/integrator/math-fixture-negative-sign-error.md`](../research/integrator/math-fixture-negative-sign-error.md) and [FIXTURE-NOTE.md](../research/integrator/FIXTURE-NOTE.md) explain that the early sign used `exp(+eta*loss)`, which is contrary to the desired loss-decreasing normal Hedge update direction. I preserve it for regression provenance rather than rewrite historic state or pass it as corrected math.

## Earliest incomplete standard snapshot (excluded)

The initial ERC-4626 `ethereum/EIPs` attempt is preserved as a failed/moved-source diagnostic. The authoritative reference now comes from `ethereum/ERCs`, path `ERCS/erc-4626.md`, exact verified 40-character commit `10eca3cea34986aeeac0af98ad061ab8928dc15d`, retained at [`erc-4626-canonical.md`](../research/integrator/erc-4626-canonical.md) with [`ercs-metadata.json`](../research/integrator/ercs-metadata.json).[320]

No `asset()` /totalAssets labels should designate two-token originalInventory image wrong. D0 uses explicit dual actualToken/position plus actual fees. A separate future one-underlying wrapper needs source-level standard-compliance tests before claim.

## Other units and unavailable states

Use [MATH.md](../MATH.md) as the authoritative source for probability, score, time, tick, position, token amount, mark and benchmark definitions; do not infer formulas from display labels. In this fixture, `q` represents time-occupancy probability, the score is not a percent or LP return, token amounts are integer smallest-units, and passive benchmarks are not withdrawable assets. Missing or unverified values stay unavailable rather than being coerced to zero.

## Local probes in other research aren't canonical fixture claims

Unichain Sepolia chain ID 1301 and a zero-`PoolId` StateView read were observed in delegated research. That probe is not a real product pool readout or an EnsembleLP integration. No EnsembleLP hook, publisher wallet, project account or feed was selected or modified; the returned default state does not identify an existing product pool or substantiate the forecast hypothesis.

## Command

The actual currently available (documentation helper only) commands are:

```sh
python -m unittest tools.tests.test_math_fixture -v
python -m tools.math_fixture
```

The second emits numeric reference JSON to stdout. Do not claim it writes the canonical file automatically. A future fixture change requires intentional reviewed file write and test diff; don't redirect ad-hoc outputs over current correction artifacts. Preserve invalid intermediate, correct through proper separately named file/schema, and rerun all producers/consumers that assume same vector or weight.

No result here should be called an engine backtest, live LP deployment, simulation of future returns, projection-precision guaranteed Solidity, audited share contract or sponsor-accepted scoring. Each proof belongs only to actual named commands and explicit next code bounds.

The generated Sources block remains untouched; visible [320] carries the old malformed URL. Parent renderer must regenerate it from the corrected master identity before delivery.

[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aec0af98ad061ab8928dc15d/ERCS/erc-4626.md
    > "Tokenized Vaults with a single underlying EIP-20 token."

## Sources

[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
