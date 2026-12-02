import json

import pytest
from fastapi.testclient import TestClient


def _payload():
    return {"schema_version": 1, "predictions": [
        {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
        {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"]},
    ], "observed": ["0.05", "0.15", "0.4", "0.25", "0.15"],
       "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"], "prior_weights": ["0.5", "0.5"],
       "eta": "0.2", "tau": "0.01", "loss_cap": "2"}


def _invalid(payload, code="INVALID_SCHEMA", fields=None):
    from backend.ensemblelp.api import app
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/calibration/preview", json=payload)
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == code and error["message"] and isinstance(error["fields"], list) and error["fields"]
    if fields is not None:
        assert error["fields"] == fields


@pytest.mark.parametrize("curator_id", ["   ", "\t", "\n\t"], ids=["spaces", "tab", "newline-tab"])
def test_calibration_preserves_whitespace_only_curator_ids_from_raw_json(curator_id):
    from backend.ensemblelp.api import app

    payload = _payload()
    payload["predictions"][0]["curator_id"] = curator_id
    raw_request = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode("ascii")

    response = TestClient(app).post(
        "/api/v1/calibration/preview",
        content=raw_request,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 200
    assert response.content.isascii()
    result = json.loads(response.content)
    assert result["forecasts"][0]["curator_id"] == curator_id
    ids = [item["curator_id"] for item in result["forecasts"]]
    assert len(ids) == len(set(ids))


def test_calibration_rejects_empty_curator_id():
    payload = _payload()
    payload["predictions"][0]["curator_id"] = ""
    _invalid(payload, "INVALID_SCHEMA", ["predictions.0.curator_id"])


def test_calibration_rejects_bad_observed_or_reference_vectors():
    payload = _payload()
    payload["observed"] = ["0", "0", "0", "0", "0"]
    _invalid(payload, "INVALID_OBSERVATION", ["observed"])
    payload = _payload()
    payload["reference"][0] = "0"
    _invalid(payload, "INVALID_OBSERVATION", ["reference.0"])


def test_calibration_rejects_weight_mismatch_and_invalid_parameters():
    payload = _payload()
    payload["prior_weights"] = ["0.4", "0.5"]
    _invalid(payload, "INVALID_WEIGHT", ["prior_weights"])
    for key, value in [("eta", "0"), ("tau", "1.1"), ("loss_cap", "-1")]:
        payload = _payload()
        payload[key] = value
        _invalid(payload, "INVALID_SCHEMA", [key])


def test_calibration_rejects_extreme_out_of_domain_prior_weights_before_sum():
    payload = {"schema_version": 1, "predictions": [
        {"curator_id": "a", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
        {"curator_id": "b", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
    ], "observed": ["0.2"] * 5, "reference": ["0.2"] * 5,
       "prior_weights": ["9.9e999999999999999999", "9.9e999999999999999999"],
       "eta": "0.2", "tau": "0.01", "loss_cap": "2"}
    _invalid(payload, "INVALID_WEIGHT", ["prior_weights.0"])


def test_calibration_accepts_boundary_observation_one_and_preserves_equal_scores():
    from backend.ensemblelp.api import app
    payload = _payload()
    payload["observed"] = ["1", "0", "0", "0", "0"]
    payload["predictions"] = [
        {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
        {"curator_id": "bob", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
    ]

    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 200
    assert response.json()["updated_weights_wad"] == ["500000000000000000", "500000000000000000"]


def test_calibration_rejects_huge_observed_entry_before_sum():
    payload = _payload()
    payload["observed"][0] = "9.9e999999999999999999"
    _invalid(payload, "INVALID_OBSERVATION", ["observed.0"])


def test_calibration_rejects_roster_mismatch_duplicate_and_wrong_bins():
    payload = _payload()
    payload["prior_weights"] = ["1"]
    _invalid(payload, "INVALID_WEIGHT", ["prior_weights"]) 
    payload = _payload()
    payload["predictions"][1]["curator_id"] = "alice"
    _invalid(payload, "DUPLICATE_CURATOR", ["predictions.1.curator_id"])
    payload = _payload()
    payload["predictions"][0]["curator_id"] = "   "
    payload["predictions"][1]["curator_id"] = "   "
    _invalid(payload, "DUPLICATE_CURATOR", ["predictions.1.curator_id"])
    payload = _payload()
    payload["predictions"][0]["q"] = ["0.1", "0.2", "0.4", "0.3"]
    _invalid(payload, "INVALID_FORECAST", ["predictions.0.q"])


def test_calibration_rejects_nonfinite_or_overprecision_decimal_parameters():
    payload = _payload()
    payload["eta"] = "NaN"
    _invalid(payload)
    payload = _payload()
    payload["eta"] = "0.2000000000000000001"
    _invalid(payload)


def test_calibration_rejects_unexpected_top_level_and_prediction_fields():
    payload = _payload()
    payload["unexpected"] = "field"
    _invalid(payload, "INVALID_SCHEMA", ["unexpected"])
    payload = _payload()
    payload["predictions"][0]["label"] = "unexpected"
    _invalid(payload, "INVALID_SCHEMA", ["predictions.0.label"])


def test_calibration_root_array_schema_error_uses_nonempty_request_path():
    from backend.ensemblelp.api import app

    response = TestClient(app).post("/api/v1/calibration/preview", json=[])

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "INVALID_SCHEMA",
            "message": "Request validation failed.",
            "fields": ["request"],
        }
    }


def test_calibration_root_scalar_schema_error_uses_nonempty_request_path():
    from backend.ensemblelp.api import app

    response = TestClient(app).post("/api/v1/calibration/preview", json="bad")

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "INVALID_SCHEMA",
            "message": "Request validation failed.",
            "fields": ["request"],
        }
    }
