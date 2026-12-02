"""Independent synthetic reference for EnsembleLP's proposed mathematics.

This is documentation/reference arithmetic, not production on-chain code,
not a forecaster, not a liquidity model, and not market-result evidence.
"""
import json
from decimal import Decimal, ROUND_FLOOR, localcontext
from fractions import Fraction
from pathlib import Path

D = Decimal
Q_FLOOR = D("0.000001")
WAD = 10**18
FIXTURE_PRECISION = 28


def _scalar(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name}: boolean is not a probability")
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except Exception as exc:
        raise ValueError(f"{name}: invalid decimal") from exc
    if not result.is_finite():
        raise ValueError(f"{name}: not finite")
    return result


def _vector(values, name, allow_zero=False, probability=False, bins=None):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError(f"{name}: expected a compatible nonempty vector")
    if bins is not None and len(values) != bins:
        raise ValueError(f"{name}: expected exactly {bins} bins")
    result = [_scalar(value, name) for value in values]
    if any((value < 0 if allow_zero else value <= 0) for value in result):
        raise ValueError(f"{name}: invalid probability domain")
    if sum(result) != 1:
        raise ValueError(f"{name}: vector must sum to one")
    if probability and any(value < Q_FLOOR for value in result):
        raise ValueError(f"{name}: probability below {Q_FLOOR}")
    return result


def aggregate(forecasts, prior_weights):
    weights = _vector(prior_weights, "prior_weights", allow_zero=True)
    if any(weight == 0 for weight in weights):
        raise ValueError("prior_weights: all roster weights must be positive")
    if len(forecasts) != len(weights) or not forecasts:
        raise ValueError("forecast/weight cardinality mismatch")
    vectors = [_vector(q, "q", probability=True, bins=5) for q in forecasts]
    return [sum(q[k] * w for q, w in zip(vectors, weights)) / sum(weights) for k in range(5)]


def relative_log_score(q, observed, reference=None):
    prediction = _vector(q, "prediction", probability=True, bins=5)
    outcome = _vector(observed, "observed", allow_zero=True, bins=5)
    bins = 5
    if len(outcome) != bins:
        raise ValueError("observation bin mismatch")
    if reference is None:
        reference = [D(1) / D(bins)] * bins
    reference = _vector(reference, "reference", probability=True, bins=5)
    if len(reference) != bins:
        raise ValueError("reference bin mismatch")
    return sum(y * (p / r).ln() for p, y, r in zip(prediction, outcome, reference))


def bounded_exponential_weights(scores, old_weights, eta, tau, loss_cap):
    weights = _vector(old_weights, "old_weights", allow_zero=True)
    if any(weight == 0 for weight in weights):
        raise ValueError("old_weights: roster weights must be positive")
    if not scores or len(scores) != len(weights) or len(scores) > 8:
        raise ValueError("scores/weights cardinality mismatch or cap of eight exceeded")
    values = [_scalar(s, "score") for s in scores]
    eta = _scalar(eta, "eta")
    tau = _scalar(tau, "tau")
    loss_cap = _scalar(loss_cap, "loss_cap")
    if eta <= 0 or not 0 <= tau <= 1 or loss_cap < 0:
        raise ValueError("eta must be positive, tau in [0,1], loss_cap nonnegative")
    unnormalised = []
    for score, old in zip(values, weights):
        loss = min(loss_cap, max(-loss_cap, -score))
        # Hedging is DECREASING in loss, not increasing. This sign is tested.
        unnormalised.append((1 - tau) * old * (-eta * loss).exp() + tau * old)
    normalizer = sum(unnormalised)
    if normalizer <= 0:
        raise ValueError("no positive normalizer")
    # Ordered cumulative boundaries partition exactly one WAD. This is not
    # silently treating a rounded transcendental Decimal sum as exactly one.
    result = []
    prefix = D(0)
    previous_boundary = 0
    for index, candidate in enumerate(unnormalised):
        prefix += candidate
        if index + 1 == len(unnormalised):
            boundary = WAD
        else:
            assert prefix <= normalizer
            boundary = int((prefix / normalizer * WAD).to_integral_value(rounding=ROUND_FLOOR))
        rounded_weight = D(boundary - previous_boundary) / D(WAD)
        if rounded_weight == 0:
            raise ValueError("rounded roster weight vanished; epoch requires failure")
        result.append(rounded_weight)
        previous_boundary = boundary
    assert sum(result) == 1
    return result


def apportion_wad(values):
    """Apportion nonnegative raw quantities as floor(x_k * WAD / sum(x))."""
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("values: expected a compatible nonempty vector")
    quantities = [_scalar(value, "values") for value in values]
    if any(value < 0 for value in quantities):
        raise ValueError("values: quantities must be nonnegative with positive total")
    exact_quantities = [Fraction(value) for value in quantities]
    total = sum(exact_quantities, Fraction(0))
    if total <= 0:
        raise ValueError("values: quantities must be nonnegative with positive total")
    shares = [quantity * WAD / total for quantity in exact_quantities]
    units_and_remainders = [divmod(share.numerator, share.denominator) for share in shares]
    units = [whole for whole, _ in units_and_remainders]
    remainder = WAD - sum(units)
    order = sorted(
        range(len(shares)),
        key=lambda k: (-Fraction(units_and_remainders[k][1], shares[k].denominator), k),
    )
    for k in order[:remainder]:
        units[k] += 1
    if sum(units) != WAD:
        raise ValueError("values: apportionment did not partition WAD")
    return units


def _build_fixture():
    common = {"schema_version": 1, "kind": "synthetic mathematical fixture; not a market observation or executed transaction"}
    source = {
        "bins": ["far-below", "below", "center", "above", "far-above"],
        "q_A_initial": list(map(D, ["0.10", "0.20", "0.40", "0.20", "0.10"])),
        "q_A_deliberate_change": list(map(D, ["0.10", "0.15", "0.50", "0.15", "0.10"])),
        "q_B": list(map(D, ["0.10", "0.10", "0.20", "0.25", "0.35"])),
        "prior_weights": [D("0.50"), D("0.50")],
        "observed_outcome_for_math_example": list(map(D, ["0.05", "0.15", "0.40", "0.25", "0.15"])),
        "eta": D("0.2"), "tau": D("0.01"), "loss_cap_D": D("2"),
    }
    data = {**common, **source}
    data["uniform_reference"] = [D(1) / D(5)] * 5
    data["ensemble_initial"] = aggregate([source["q_A_initial"], source["q_B"]], source["prior_weights"])
    data["ensemble_changed"] = aggregate([source["q_A_deliberate_change"], source["q_B"]], source["prior_weights"])
    data["scores_relative_nats"] = [relative_log_score(q, source["observed_outcome_for_math_example"], data["uniform_reference"]) for q in [source["q_A_initial"], source["q_B"]]]
    data["losses"] = [min(source["loss_cap_D"], max(-source["loss_cap_D"], -score)) for score in data["scores_relative_nats"]]
    data["weights_after_round"] = bounded_exponential_weights(data["scores_relative_nats"], source["prior_weights"], source["eta"], source["tau"], source["loss_cap_D"])
    assert all(sum(q) == 1 for q in [source["q_A_initial"], source["q_A_deliberate_change"], source["q_B"], source["observed_outcome_for_math_example"], data["ensemble_initial"], data["ensemble_changed"]])
    assert sum(data["weights_after_round"]) == 1
    return data


def build_fixture():
    with localcontext() as context:
        context.prec = FIXTURE_PRECISION
        return _build_fixture()


def main():
    with localcontext() as context:
        context.prec = FIXTURE_PRECISION
        data = {k: ([str(x) for x in v] if isinstance(v, list) and v and isinstance(v[0], D) else str(v) if isinstance(v, D) else v) for k, v in build_fixture().items()}
        data["fixed_point_status"] = "illustrative Decimal calculations; Solidity encoding and exact rounding are future test gates"
        text = json.dumps(data, indent=2) + "\n"
    target = Path("research/integrator/math-fixture.json")
    print(text, end="")
    if target.is_file():
        previous = json.loads(target.read_text())
        old = previous["weights_after_round"]
        if old != data["weights_after_round"]:
            print("NOTE: canonical fixture now uses the corrected Hedge sign", file=__import__("sys").stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
