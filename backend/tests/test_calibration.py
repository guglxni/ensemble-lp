from decimal import Decimal, localcontext

import pytest
from fastapi.testclient import TestClient


def test_calibration_returns_equal_weights_when_all_extreme_log_factors_are_negative_infinity():
    from backend.ensemblelp.api import app

    equal = ["0.05", "0.2375", "0.2375", "0.2375", "0.2375"]
    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": equal},
            {"curator_id": "bob", "q": equal},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.8", "0.05", "0.05", "0.05", "0.05"],
        "prior_weights": ["0.5", "0.5"],
        "eta": "1e100", "tau": "0", "loss_cap": "2",
    }
    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    result = response.json()
    assert result["updated_weights_wad"] == ["500000000000000000", "500000000000000000"]
    assert sum(map(int, result["updated_weights_wad"])) == 10**18


def test_calibration_nonuniform_prior_redistributes_stake_without_losing_units():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
            {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"]},
        ],
        "observed": ["0.05", "0.15", "0.4", "0.25", "0.15"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.7", "0.3"],
        "eta": "0.2", "tau": "0.01", "loss_cap": "2",
    }
    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    result = response.json()
    assert Decimal(result["updated_weights"][0]) > Decimal("0.7")
    assert Decimal(result["updated_weights"][1]) < Decimal("0.3")
    assert sum(map(int, result["updated_weights_wad"])) == 10**18
    assert [item["curator_id"] for item in result["forecasts"]] == ["alice", "bob"]


def test_calibration_scores_against_supplied_nonuniform_reference_and_conserves_wad():
    from backend.ensemblelp.api import app
    from tools.math_fixture import relative_log_score

    reference = ["0.1", "0.2", "0.3", "0.2", "0.2"]
    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
            {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"]},
        ],
        "observed": ["0.05", "0.15", "0.4", "0.25", "0.15"],
        "reference": reference,
        "prior_weights": ["0.5", "0.5"],
        "eta": "0.2", "tau": "0.01", "loss_cap": "2",
    }
    with localcontext() as context:
        context.prec = 60
        expected_scores = [
            relative_log_score(row["q"], payload["observed"], reference)
            for row in payload["predictions"]
        ]

    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    result = response.json()
    assert result["reference"] == reference
    assert [Decimal(value) for value in result["scores_relative_nats"]] == expected_scores
    assert result["scores_relative_nats"] != [
        "0.1386294361119890618834464243",
        "0.00109881990687677999876062336",
    ]
    assert sum(map(int, result["updated_weights_wad"])) == 10**18


def _wad_rounding_payload():
    return {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": ["0.10", "0.10", "0.20", "0.25", "0.35"]},
            {"curator_id": "bob", "q": ["0.10", "0.20", "0.40", "0.20", "0.10"]},
        ],
        "observed": ["0.05", "0.15", "0.40", "0.25", "0.15"],
        "reference": ["0.2"] * 5,
        "prior_weights": ["0.000000000000000001", "0.999999999999999999"],
        "eta": "1",
        "tau": "0",
        "loss_cap": "2",
    }


def test_calibration_rounding_failure_matches_reference_fail_closed_policy():
    from backend.ensemblelp.api import app
    from tools.math_fixture import bounded_exponential_weights, relative_log_score

    payload = _wad_rounding_payload()
    scores = [
        relative_log_score(row["q"], payload["observed"], payload["reference"])
        for row in payload["predictions"]
    ]
    with pytest.raises(ValueError, match="^rounded roster weight vanished; epoch requires failure$"):
        bounded_exponential_weights(
            scores,
            [Decimal(value) for value in payload["prior_weights"]],
            Decimal(payload["eta"]),
            Decimal(payload["tau"]),
            Decimal(payload["loss_cap"]),
        )

    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "CALIBRATION_ROUNDING_FAILURE",
            "message": "rounded roster weight vanished; epoch requires failure",
            "fields": ["request"],
        }
    }


def test_calibration_preserves_smallest_representable_positive_weight():
    from backend.ensemblelp.api import app
    from tools.math_fixture import bounded_exponential_weights, relative_log_score

    payload = _wad_rounding_payload()
    payload["predictions"][1]["q"] = payload["predictions"][0]["q"]
    scores = [
        relative_log_score(row["q"], payload["observed"], payload["reference"])
        for row in payload["predictions"]
    ]
    expected = [Decimal(value) for value in payload["prior_weights"]]
    assert bounded_exponential_weights(
        scores,
        expected,
        Decimal(payload["eta"]),
        Decimal(payload["tau"]),
        Decimal(payload["loss_cap"]),
    ) == expected

    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    assert response.json()["updated_weights_wad"] == ["1", "999999999999999999"]
