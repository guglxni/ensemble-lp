import hashlib
import subprocess
import sys
import unittest
from decimal import Decimal, getcontext
from pathlib import Path

from tools.math_fixture import (
    WAD,
    aggregate,
    apportion_wad,
    bounded_exponential_weights,
    build_fixture,
    relative_log_score,
)


class MathematicalFixtureTests(unittest.TestCase):
    def setUp(self):
        getcontext().prec = 50

    def test_regression_aggregation_is_weighted_not_a_sum(self):
        a = list(map(Decimal, ["0.10", "0.20", "0.40", "0.20", "0.10"]))
        b = list(map(Decimal, ["0.10", "0.10", "0.20", "0.25", "0.35"]))
        result = aggregate([a, b], [Decimal("0.5"), Decimal("0.5")])
        self.assertEqual(result, list(map(Decimal, ["0.10", "0.15", "0.30", "0.225", "0.225"])))
        self.assertEqual(sum(result), Decimal(1))

    def test_regression_higher_score_gain_after_exponential_update(self):
        weights = bounded_exponential_weights(
            [Decimal("0.5"), Decimal("0.1")],
            [Decimal("0.5"), Decimal("0.5")],
            Decimal("0.2"), Decimal("0.01"), Decimal("2"),
        )
        expected_first = (
            Decimal("0.99") * Decimal("0.5") * Decimal("0.1").exp() + Decimal("0.005")
        )
        expected_second = (
            Decimal("0.99") * Decimal("0.5") * Decimal("0.02").exp() + Decimal("0.005")
        )
        normalizer = expected_first + expected_second
        self.assertAlmostEqual(weights[0], expected_first / normalizer)
        self.assertGreater(weights[0], weights[1])
        self.assertEqual(sum(weights), Decimal(1))

    def test_brier_is_not_masquerading_as_the_selected_log_score(self):
        # Five bins, exactly one terminal event: log score for q_z is ln(q_z).
        # This is separate from this project's default occupancy expectation.
        q = [Decimal("0.20"), Decimal("0.20"), Decimal("0.20"), Decimal("0.20"), Decimal("0.20")]
        y = [Decimal(1), Decimal(0), Decimal(0), Decimal(0), Decimal(0)]
        actual = sum((q_i - y_i) ** 2 for q_i, y_i in zip(q, y))
        self.assertEqual(actual, Decimal("0.8"))
        self.assertNotEqual(actual, -q[0].ln())

    def test_largest_remainder_correction_has_integer_wad_mass(self):
        # Subject to future Solidity/reference differential testing; this is
        # an explicit exact-arithmetic edge control rather than a gas benchmark.
        units = apportion_wad([Decimal(1) / Decimal(3)] * 3)
        self.assertEqual(units, [333333333333333334, 333333333333333333, 333333333333333333])
        self.assertEqual(sum(units), WAD)

    def test_apportion_wad_breaks_equal_remainders_by_input_order(self):
        self.assertEqual(apportion_wad([Decimal("0.5"), Decimal("0.5")]), [WAD // 2, WAD // 2])
        self.assertEqual(apportion_wad([Decimal(1) / Decimal(3)] * 3)[0], 333333333333333334)

    def test_apportion_wad_is_scale_invariant_for_raw_quantities(self):
        self.assertEqual(apportion_wad([Decimal(1), Decimal(2), Decimal(3)]),
                         apportion_wad([Decimal(10), Decimal(20), Decimal(30)]))

    def test_apportion_wad_rejects_empty_zero_negative_and_malformed_inputs(self):
        for values in ([], [Decimal(0), Decimal(0)], [Decimal(-1), Decimal(2)], [True] * 5, [Decimal("NaN")] * 5):
            with self.subTest(values=values), self.assertRaises(ValueError):
                apportion_wad(values)

    def test_equal_scores_preserve_nonuniform_prior_under_multiplicative_hedge(self):
        prior = [Decimal("0.9"), Decimal("0.1")]
        equal_score_weights = bounded_exponential_weights(
            [Decimal(0), Decimal(0)], prior,
            Decimal("0.2"), Decimal("0.1"), Decimal("2"),
        )
        full_hedge_weights = bounded_exponential_weights(
            [Decimal("0.7"), Decimal("-0.4")], prior,
            Decimal("0.2"), Decimal(1), Decimal("2"),
        )
        self.assertEqual(equal_score_weights, prior)
        self.assertEqual(full_hedge_weights, prior)

    def test_apportion_wad_uses_exact_largest_remainder_independent_of_decimal_context(self):
        value = Decimal("1.0000000000000000000000000000000000000001")
        original_precision = getcontext().prec
        try:
            results = []
            for precision in (28, 6, 80):
                getcontext().prec = precision
                results.append(apportion_wad([Decimal(1), Decimal(1), value]))
        finally:
            getcontext().prec = original_precision
        expected = [333333333333333333, 333333333333333333, 333333333333333334]
        self.assertEqual(results, [expected, expected, expected])
        self.assertEqual(sum(expected), WAD)

    def test_bounded_weights_reject_rounding_that_erases_a_positive_roster_member(self):
        with self.assertRaisesRegex(ValueError, "rounded roster weight vanished"):
            bounded_exponential_weights(
                [Decimal("0"), Decimal("0")],
                [Decimal("1e-30"), Decimal("0.999999999999999999999999999999")],
                Decimal("0.2"), Decimal("0.1"), Decimal("2"),
            )

        one_wad_prior = [Decimal("1e-18"), Decimal("0.999999999999999999")]
        representable = bounded_exponential_weights(
            [Decimal("0"), Decimal("0")], one_wad_prior,
            Decimal("0.2"), Decimal("0.1"), Decimal("2"),
        )
        self.assertEqual(sum(representable), Decimal(1))
        self.assertGreater(representable[0], Decimal(0))
        self.assertEqual(representable, one_wad_prior)

    def test_bounded_weights_reject_zero_roster_weights_and_nonfinite_values(self):
        for weights in ([Decimal(0), Decimal(1)], [Decimal("Infinity"), Decimal(0)]):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                bounded_exponential_weights([Decimal("0.1"), Decimal("0.2")], weights,
                                            Decimal("0.2"), Decimal("0.01"), Decimal("2"))
        with self.assertRaises(ValueError):
            bounded_exponential_weights([Decimal("NaN")], [Decimal(1)],
                                        Decimal("0.2"), Decimal("0.01"), Decimal("2"))

    def test_aggregation_and_scoring_reject_boolean_probabilities(self):
        with self.assertRaises(ValueError):
            aggregate([[True, Decimal("0.2"), Decimal("0.3"), Decimal("0.3"), Decimal("0.2")]], [Decimal(1)])
        with self.assertRaises(ValueError):
            relative_log_score([Decimal("0.2")] * 5, [True, Decimal("0.2"), Decimal("0.2"), Decimal("0.2"), Decimal("0.2")])

    def test_public_math_uses_fixed_five_bin_probability_contract(self):
        with self.assertRaises(ValueError):
            aggregate([[Decimal("0.5"), Decimal("0.5")]], [Decimal(1)])

    def test_q_vectors_reject_wrong_five_bin_cardinality(self):
        with self.assertRaises(ValueError):
            relative_log_score([Decimal("0.5"), Decimal("0.5")], [Decimal(1), Decimal(0)])

    def test_probability_helpers_reject_subfloor_five_bin_forecasts(self):
        q = list(map(Decimal, ["0.0000001", "0.249999975", "0.249999975", "0.249999975", "0.249999975"]))
        outcome = [Decimal("0.2")] * 5
        with self.assertRaises(ValueError):
            aggregate([q], [Decimal(1)])
        with self.assertRaises(ValueError):
            relative_log_score(q, outcome)

    def test_non_default_reference_enforces_five_bin_probability_floor(self):
        q = [Decimal("0.2")] * 5
        observed = [Decimal("0.2")] * 5
        reference = list(map(Decimal, ["1e-7", "0.249999975", "0.249999975", "0.249999975", "0.249999975"]))
        self.assertEqual(relative_log_score(q, observed), Decimal(0))
        with self.assertRaises(ValueError):
            relative_log_score(q, observed, reference)

    def test_complete_and_invalid_schemas(self):
        self.assertRaises(ValueError, bounded_exponential_weights, [], [], Decimal(".2"), Decimal("0"), Decimal("2"))
        with self.assertRaises(ValueError):
            relative_log_score([Decimal(0), Decimal(1)], [Decimal(1), Decimal(0)])
        f = build_fixture()
        self.assertEqual(sum(f["ensemble_changed"]), sum(f["ensemble_initial"]))
        self.assertEqual(sum(f["prior_weights"]), Decimal(1))
        self.assertEqual(sum(f["weights_after_round"]), Decimal(1))
        self.assertGreater(f["scores_relative_nats"][0], f["scores_relative_nats"][1])
        self.assertGreater(f["weights_after_round"][0], f["prior_weights"][0])
        self.assertGreater(f["weights_after_round"][0], f["weights_after_round"][1])

    def test_fixture_cli_bytes_are_canonical_under_ambient_decimal_precisions(self):
        root = Path(__file__).resolve().parents[2]
        canonical = (root / "research/integrator/math-fixture.json").read_bytes()
        canonical_hash = hashlib.sha256(canonical).hexdigest()
        self.assertEqual(canonical_hash, "3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93")
        code = (
            "import runpy; import sys; "
            "from decimal import getcontext; "
            "getcontext().prec = int(sys.argv[1]); "
            "runpy.run_path('tools/math_fixture.py', run_name='__main__')"
        )
        for precision in (6, 28, 50):
            with self.subTest(ambient_precision=precision):
                result = subprocess.run(
                    [sys.executable, "-c", code, str(precision)],
                    cwd=root,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
                self.assertEqual(hashlib.sha256(result.stdout).hexdigest(), canonical_hash)
                self.assertEqual(result.stdout, canonical)
                self.assertEqual(result.stderr, b"")


if __name__ == "__main__":
    unittest.main()
