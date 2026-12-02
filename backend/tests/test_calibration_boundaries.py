from decimal import Decimal

import pytest
from fastapi.testclient import TestClient


def _assert_rounding_failure(response):
    # K01 intentional contract change: these cases previously expected donor-repaired
    # HTTP 200 weights. The new public fail-closed regression was RED before this update.
    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "CALIBRATION_ROUNDING_FAILURE",
            "message": "rounded roster weight vanished; epoch requires failure",
            "fields": ["request"],
        }
    }


@pytest.mark.parametrize("loss_cap", ["1e999999999", "9e999999999999999999"])
def test_public_calibration_accepts_extreme_finite_loss_cap(loss_cap):
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": ["0.2"] * 5},
            {"curator_id": "bob", "q": ["0.2"] * 5},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2"] * 5,
        "prior_weights": ["0.5", "0.5"],
        "eta": "0.2",
        "tau": "0.01",
        "loss_cap": loss_cap,
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    result = response.json()
    assert result["updated_weights_wad"] == ["500000000000000000", "500000000000000000"]
    assert sum(map(int, result["updated_weights_wad"])) == 10**18


@pytest.mark.parametrize(
    ("probability", "loss_cap"),
    [("0.4", "0.25"), ("0.4", "2"), ("0.1", "0.25"), ("0.1", "2")],
)
def test_ordinary_loss_caps_preserve_score_and_clamped_loss_signs(probability, loss_cap):
    from backend.ensemblelp.api import app

    remainder = str((Decimal(1) - Decimal(probability)) / 4)
    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": [probability] + [remainder] * 4},
            {"curator_id": "bob", "q": [probability] + [remainder] * 4},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2"] * 5,
        "prior_weights": ["0.5", "0.5"],
        "eta": "0.2",
        "tau": "0.01",
        "loss_cap": loss_cap,
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    result = response.json()
    score = Decimal(result["scores_relative_nats"][0])
    loss = Decimal(result["losses"][0])
    cap = Decimal(loss_cap)
    assert score > 0 if probability == "0.4" else score < 0
    if abs(score) > cap:
        assert loss.copy_abs() == cap
    else:
        assert loss.copy_abs() == score.copy_abs()
    assert (loss < 0) is (score > 0)


def test_calibration_handles_extreme_finite_eta_without_decimal_overflow():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
            {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"]},
        ],
        "observed": ["0.05", "0.15", "0.4", "0.25", "0.15"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.5", "0.5"],
        "eta": "1e999999999", "tau": "0.01", "loss_cap": "2",
    }
    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    _assert_rounding_failure(response)


def test_extreme_finite_eta_selects_lower_loss_through_public_api():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "less_loss", "q": ["0.1", "0.225", "0.225", "0.225", "0.225"]},
            {"curator_id": "more_loss", "q": ["0.05", "0.2375", "0.2375", "0.2375", "0.2375"]},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.5", "0.5"],
        "eta": "9.9e999999999999999999", "tau": "0", "loss_cap": "2",
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    _assert_rounding_failure(response)


def test_extreme_finite_eta_preserves_nonuniform_priors_for_equal_losses():
    from backend.ensemblelp.api import app

    q = ["0.1", "0.225", "0.225", "0.225", "0.225"]
    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": q},
            {"curator_id": "bob", "q": q},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.3", "0.7"],
        "eta": "9.9e999999999999999999", "tau": "0", "loss_cap": "2",
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    assert response.json()["updated_weights_wad"] == ["300000000000000000", "700000000000000000"]


def test_extreme_finite_eta_preserves_priors_when_tau_floor_dominates():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "less_loss", "q": ["0.1", "0.225", "0.225", "0.225", "0.225"]},
            {"curator_id": "more_loss", "q": ["0.05", "0.2375", "0.2375", "0.2375", "0.2375"]},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.3", "0.7"],
        "eta": "9.9e999999999999999999", "tau": "0.25", "loss_cap": "2",
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    assert response.json()["updated_weights_wad"] == ["300000000000000000", "700000000000000000"]


def test_extreme_finite_eta_rewards_more_negative_loss_even_with_tau():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "less_negative", "q": ["0.3", "0.175", "0.175", "0.175", "0.175"]},
            {"curator_id": "more_negative", "q": ["0.4", "0.15", "0.15", "0.15", "0.15"]},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.5", "0.5"],
        "eta": "9.9e999999999999999999", "tau": "0.25", "loss_cap": "2",
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    _assert_rounding_failure(response)


def test_extreme_finite_eta_selects_most_negative_loss_when_tau_is_zero():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "less_negative", "q": ["0.3", "0.175", "0.175", "0.175", "0.175"]},
            {"curator_id": "more_negative", "q": ["0.4", "0.15", "0.15", "0.15", "0.15"]},
        ],
        "observed": ["1", "0", "0", "0", "0"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.5", "0.5"],
        "eta": "9.9e999999999999999999", "tau": "0", "loss_cap": "2",
    }
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)

    _assert_rounding_failure(response)
