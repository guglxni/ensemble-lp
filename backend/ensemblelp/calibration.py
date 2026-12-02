from __future__ import annotations

from decimal import MAX_EMAX, MIN_EMIN, Decimal, localcontext
from typing import Any

from .domain import RequestError, parse_decimal, render_decimal, validate_vector


def _log_add(left: Decimal | None, right: Decimal | None) -> Decimal:
    if left is None:
        return right
    if right is None:
        return left
    ceiling = max(left, right)
    if ceiling.is_infinite():
        return ceiling
    return ceiling + ((left - ceiling).exp() + (right - ceiling).exp()).ln()


def calculate_calibration(payload: Any) -> dict:
    allowed_fields = {"schema_version", "predictions", "observed", "reference", "prior_weights", "eta", "tau", "loss_cap"}
    if not isinstance(payload, dict):
        raise RequestError("Calibration request must be an object.", {"request": "must be a JSON object"}, code="INVALID_SCHEMA")
    extras = sorted(set(payload) - allowed_fields)
    missing = sorted(allowed_fields - set(payload))
    if extras or missing:
        fields = {key: "extra fields are forbidden" for key in extras}
        fields.update({key: "field is required" for key in missing})
        raise RequestError("Calibration request fields do not match schema.", fields, code="INVALID_SCHEMA")
    if type(payload["schema_version"]) is not int or payload["schema_version"] != 1:
        raise RequestError("Unsupported schema_version.", {"schema_version": "must equal 1"}, code="INVALID_SCHEMA")
    predictions = payload["predictions"]
    if not isinstance(predictions, list) or not 2 <= len(predictions) <= 8:
        raise RequestError("Predictions must contain 2..8 roster members.", {"predictions": "must contain 2..8 entries"}, code="INVALID_SCHEMA")

    ids: set[str] = set()
    parsed: list[list[Decimal]] = []
    for index, item in enumerate(predictions):
        path = f"predictions.{index}"
        if isinstance(item, dict):
            extras = set(item) - {"curator_id", "q"}
            missing = {"curator_id", "q"} - set(item)
            if extras or missing:
                fields = {f"{path}.{key}": "extra fields are forbidden" for key in extras}
                fields.update({f"{path}.{key}": "field is required" for key in missing})
                raise RequestError("Prediction fields do not match schema.", fields, code="INVALID_SCHEMA")
        if not isinstance(item, dict) or not isinstance(item.get("curator_id"), str) or item["curator_id"] == "":
            raise RequestError("Each prediction needs a nonempty curator_id.", {f"{path}.curator_id": "must be nonempty"}, code="INVALID_SCHEMA")
        if item["curator_id"] in ids:
            raise RequestError("Duplicate curator_id.", {f"{path}.curator_id": "must be unique"}, code="DUPLICATE_CURATOR")
        ids.add(item["curator_id"])
        parsed.append(validate_vector(item["q"], f"{path}.q", code="INVALID_FORECAST"))

    priors = payload["prior_weights"]
    if not isinstance(priors, list) or len(predictions) != len(priors):
        raise RequestError("Prediction and prior weight roster sizes must match.", {"prior_weights": "cardinality must match predictions"}, code="INVALID_WEIGHT")
    weights = [parse_decimal(value, f"prior_weights.{index}", code="INVALID_WEIGHT") for index, value in enumerate(priors)]
    for index, weight in enumerate(weights):
        if weight <= 0 or weight > 1:
            raise RequestError("Prior weights must be in (0, 1].", {f"prior_weights.{index}": "must be in (0, 1]"}, code="INVALID_WEIGHT")
    if sum(weights, Decimal(0)) != 1:
        raise RequestError("Prior weights must be positive and sum exactly to one.", {"prior_weights": "must be positive and sum exactly to 1"}, code="INVALID_WEIGHT")
    observed = validate_vector(payload["observed"], "observed", zeros=True, code="INVALID_OBSERVATION")
    reference = validate_vector(payload["reference"], "reference", positive=True, code="INVALID_OBSERVATION")
    eta = parse_decimal(payload["eta"], "eta", code="INVALID_SCHEMA")
    tau = parse_decimal(payload["tau"], "tau", code="INVALID_SCHEMA")
    cap = parse_decimal(payload["loss_cap"], "loss_cap", code="INVALID_SCHEMA")
    if eta <= 0:
        raise RequestError("eta must be positive.", {"eta": "must be > 0"}, code="INVALID_SCHEMA")
    if not 0 <= tau <= 1:
        raise RequestError("tau must be in [0,1].", {"tau": "must be between 0 and 1"}, code="INVALID_SCHEMA")
    if cap < 0:
        raise RequestError("loss_cap must be nonnegative.", {"loss_cap": "must be >= 0"}, code="INVALID_SCHEMA")

    with localcontext() as context:
        context.prec = 60
        scores, losses = [], []
        for probabilities in parsed:
            score = sum((y * (p / r).ln() for y, p, r in zip(observed, probabilities, reference) if y != 0), Decimal(0))
            scores.append(score)
            if score > cap:
                losses.append(-cap)
            elif -score > cap:
                losses.append(cap)
            else:
                losses.append(-score)

    with localcontext() as context:
        context.prec = 120
        context.Emax = MAX_EMAX
        context.Emin = MIN_EMIN
        log_one_minus_tau = None if tau == 1 else (Decimal(1) - tau).ln()
        log_tau = None if tau == 0 else tau.ln()
        log_factors = []
        for weight, loss in zip(weights, losses):
            # At this exponent boundary, exp(-eta * loss) is already at its limit.
            saturated = loss != 0 and eta.adjusted() + abs(loss).adjusted() >= context.Emax - context.prec
            if saturated:
                if loss < 0 and tau != 1:
                    log_factor = Decimal("Infinity")
                elif loss > 0:
                    log_factor = log_tau if tau != 0 else Decimal("-Infinity")
                else:
                    log_factor = Decimal(0)
            else:
                product = eta * loss
                x = Decimal("-Infinity") if product == Decimal("Infinity") else Decimal("Infinity") if product == Decimal("-Infinity") else -product
                log_factor = _log_add(None if log_one_minus_tau is None else log_one_minus_tau + x, log_tau)
            log_factors.append(weight.ln() + log_factor)

        max_log = max(log_factors)
        if max_log == Decimal("Infinity"):
            dominant_loss = min(loss for loss, value in zip(losses, log_factors) if value == max_log)
            factors = [
                weight if value == max_log and loss == dominant_loss else Decimal(0)
                for weight, loss, value in zip(weights, losses, log_factors)
            ]
        elif max_log == Decimal("-Infinity"):
            # At tau=0, all positive losses vanish; retain only the least-loss prior mass.
            best_loss = min(losses)
            factors = [weight if loss == best_loss else Decimal(0) for weight, loss in zip(weights, losses)]
        else:
            factors = [(value - max_log).exp() for value in log_factors]
        total = sum(factors, Decimal(0))
        normalized = [value / total for value in factors]

        # Preserve the established cumulative-WAD contract for calibration.
        wad: list[int] = []
        cumulative = Decimal(0)
        allocated = 0
        for value in normalized[:-1]:
            cumulative += value
            boundary = int(cumulative * Decimal(10**18))
            wad.append(boundary - allocated)
            allocated = boundary
        wad.append(10**18 - allocated)
        for value in wad:
            if value == 0:
                raise RequestError(
                    "rounded roster weight vanished; epoch requires failure",
                    {"request": "positive roster weight rounds to zero WAD"},
                    code="CALIBRATION_ROUNDING_FAILURE",
                )
        rounded = [Decimal(value) / Decimal(10**18) for value in wad]

    return {
        "scores_relative_nats": [render_decimal(value) for value in scores],
        "losses": [render_decimal(value) for value in losses],
        "updated_weights": [render_decimal(value) for value in rounded],
        "updated_weights_wad": [str(value) for value in wad],
        "observed": [render_decimal(value) for value in observed],
        "reference": [render_decimal(value) for value in reference],
        "evidence": {"source": "SYNTHETIC", "algorithm": "relative-log-hedge-v1"},
        "forecasts": [{"curator_id": item["curator_id"], "q": item["q"]} for item in predictions],
    }
