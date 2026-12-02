# Synthetic fixture correction

`math-fixture-negative-sign-error.json` is a preserved, invalid intermediate mathematical artifact, not the canonical fixture and not a production test result. It applied `exp(+eta * loss)` even though the selected Hedge update is `exp(-eta * loss)`. With negative log-score-based losses, that incorrectly strengthened the lower-scoring curator's raw update factor.

The corrected update uses `loss = clip(-score, -D, D)` followed by `exp(-eta * loss)`, then explicit prior mixing and normalization. `tools/tests/test_math_fixture.py::MathematicalFixtureTests::test_regression_higher_score_gain_after_exponential_update` is the focused guard.

The original mathematical inputs were not market observations, commitments, prices, contract calls or measurements of Ethereum execution. The raw wrong intermediate remains available only to document the correction; do not cite these numbers as a mechanism result. See the canonical `math-fixture.json`, `tools/math_fixture.py`, and [../../MATH.md](../../MATH.md).
