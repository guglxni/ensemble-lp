from __future__ import annotations

import hashlib
import json
import re
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from typing import Any

BINS = ["far-below", "below", "center", "above", "far-above"]
WAD = 10**18
DECIMAL_PATTERN = re.compile(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$")


class RequestError(Exception):
    def __init__(self, message: str, fields: dict[str, str], code: str = "INVALID_SCHEMA"):
        self.message = message
        self.fields = fields
        self.code = code


def render_decimal(value: Decimal) -> str:
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def apportion_wad(values: list[Decimal | Fraction]) -> list[int]:
    exact_values = [Fraction(value) * WAD for value in values]
    floors = [value.numerator // value.denominator for value in exact_values]
    remaining = WAD - sum(floors)
    order = sorted(range(len(values)), key=lambda i: (exact_values[i] - floors[i], -i), reverse=True)
    for index in order[:remaining]:
        floors[index] += 1
    return floors


def aggregate(forecasts: list[dict]) -> list[Fraction]:
    return [
        sum((Fraction(Decimal(row["q"][i])) * Fraction(Decimal(row["weight"])) for row in forecasts), Fraction(0))
        for i in range(5)
    ]


def make_preview(forecasts: list[dict]) -> dict:
    q = aggregate(forecasts)
    wad = apportion_wad(q)
    for index, value in enumerate(q):
        if value > 0 and wad[index] == 0:
            raise RequestError(
                "A positive aggregate lane cannot be represented at WAD precision.",
                {f"aggregate_q.{index}": "positive lane rounds to zero WAD"},
                code="INVALID_FORECAST",
            )
    rendered_q = [render_decimal(Decimal(value) / Decimal(WAD)) for value in wad]
    return {
        "schema_version": 1, "status": "COMPUTED_SYNTHETIC_TARGET", "bins": BINS,
        "aggregate_q": rendered_q,
        "aggregate_q_wad": [str(value) for value in wad], "forecasts": forecasts,
        "execution": {"allocation_status": "NOT_ATTEMPTED", "transaction_hash": None, "observation_status": "NOT_STARTED", "economics_status": "UNAVAILABLE", "actual_positions": [], "actual_liquidity": []},
        "evidence": {"source": "SYNTHETIC", "algorithm": "weighted-occupancy-v1", "digest_algorithm": "SHA-256", "preview_digest": "", "not_chain_commitment": True, "fixture_id": None},
        "notice": "Computed synthetic target; not a transaction, position, observation or economic result.",
    }


def parse_decimal(value: Any, path: str, *, code: str = "INVALID_SCHEMA") -> Decimal:
    if not isinstance(value, str) or not DECIMAL_PATTERN.fullmatch(value):
        raise RequestError("Expected a finite decimal string.", {path: "must be a plain finite decimal string"}, code=code)
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise RequestError("Expected a finite decimal string.", {path: "must be a plain finite decimal string"}, code=code)
    if not number.is_finite():
        raise RequestError("Expected a finite decimal string.", {path: "must be finite"}, code=code)
    fractional_digits = max(0, -number.as_tuple().exponent)
    if fractional_digits > 18:
        raise RequestError("Decimal precision exceeds 18 fractional digits.", {path: "maximum 18 fractional digits"}, code=code)
    return number


def validate_vector(values: Any, path: str, *, zeros: bool = False, positive: bool = False, code: str = "INVALID_FORECAST") -> list[Decimal]:
    if not isinstance(values, list) or len(values) != 5:
        raise RequestError("A probability vector must contain exactly five decimal strings.", {path: "must contain exactly five decimal strings"}, code=code)
    parsed = [parse_decimal(value, f"{path}.{i}", code=code) for i, value in enumerate(values)]
    for index, value in enumerate(parsed):
        if value > Decimal(1) or value < 0 or (positive and value <= 0) or (not zeros and not positive and value < Decimal("0.000001")):
            raise RequestError("Probability vector contains an out-of-domain value.", {f"{path}.{index}": "out of range"}, code=code)
    if sum(parsed, Decimal(0)) != Decimal(1):
        raise RequestError("Probability vector must sum exactly to one.", {path: "must sum exactly to 1"}, code=code)
    return parsed


def validate_forecasts(payload: Any) -> list[dict]:
    allowed = {"schema_version", "forecasts"}
    if not isinstance(payload, dict) or set(payload) != allowed or type(payload.get("schema_version")) is not int or payload.get("schema_version") != 1:
        extra = set(payload) - allowed if isinstance(payload, dict) else set()
        fields = {key: "extra fields are forbidden" for key in extra} or {"schema_version": "must equal 1 and request fields must match schema"}
        raise RequestError("Unsupported or malformed forecast request.", fields, code="INVALID_SCHEMA")
    rows = payload.get("forecasts")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 8:
        raise RequestError("Forecast roster must contain 1..8 entries.", {"forecasts": "must contain 1..8 entries"}, code="INVALID_SCHEMA")
    ids: set[str] = set()
    parsed: list[dict] = []
    for index, row in enumerate(rows):
        path = f"forecasts.{index}"
        if not isinstance(row, dict) or set(row) != {"curator_id", "q", "weight"}:
            raise RequestError("Forecast entry fields must match schema.", {path: "must contain curator_id, q, and weight only"}, code="INVALID_SCHEMA")
        curator_id = row.get("curator_id")
        if not isinstance(curator_id, str) or curator_id == "":
            raise RequestError("curator_id must be a nonempty string.", {f"{path}.curator_id": "must be nonempty"})
        if curator_id in ids:
            raise RequestError("Duplicate curator_id.", {f"{path}.curator_id": "must be unique"}, code="DUPLICATE_CURATOR")
        ids.add(curator_id)
        q = row.get("q")
        validate_vector(q, f"{path}.q")
        weight = parse_decimal(row.get("weight"), f"{path}.weight", code="INVALID_WEIGHT")
        if weight <= 0:
            raise RequestError("Weights must be positive.", {f"{path}.weight": "must be > 0"}, code="INVALID_WEIGHT")
        if weight > 1:
            raise RequestError("Weights must be in (0, 1].", {f"{path}.weight": "must be <= 1"}, code="INVALID_WEIGHT")
        parsed.append({"curator_id": curator_id, "q": q, "weight": row["weight"]})
    if sum((Decimal(row["weight"]) for row in parsed), Decimal(0)) != 1:
        raise RequestError("Weights must sum exactly to one.", {"forecasts": "weights must sum exactly to 1"}, code="INVALID_WEIGHT")
    return parsed


def forecast_result(payload: dict, rows: list[dict]) -> dict:
    result = make_preview(rows)
    result["evidence"]["preview_digest"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    ).hexdigest()
    return result
