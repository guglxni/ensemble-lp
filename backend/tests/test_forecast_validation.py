import pytest
from fastapi.testclient import TestClient


def _payload():
    return {"schema_version": 1, "forecasts": [
        {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"], "weight": "0.5"},
        {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"], "weight": "0.5"},
    ]}


def _assert_invalid(payload, code="INVALID_SCHEMA", fields=None):
    from backend.ensemblelp.api import app
    response = TestClient(app, raise_server_exceptions=False).post("/api/v1/forecast/preview", json=payload)
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == code and error["message"] and isinstance(error["fields"], list) and error["fields"]
    if fields is not None:
        assert error["fields"] == fields


def test_forecast_rejects_empty_curator_id():
    payload = _payload()
    payload["forecasts"][0]["curator_id"] = ""
    _assert_invalid(payload, "INVALID_SCHEMA", ["forecasts.0.curator_id"])


@pytest.mark.parametrize("curator_id", ["alice", "   "], ids=["ordinary", "whitespace-only"])
def test_forecast_duplicate_curator_ids_are_rejected(curator_id):
    payload = _payload()
    payload["forecasts"][0]["curator_id"] = curator_id
    payload["forecasts"][1]["curator_id"] = curator_id
    _assert_invalid(payload, "DUPLICATE_CURATOR", ["forecasts.1.curator_id"])


def test_forecast_rejects_wrong_bin_count_and_wrong_sum():
    payload = _payload()
    payload["forecasts"][0]["q"] = ["0.1", "0.2", "0.4", "0.2"]
    _assert_invalid(payload, "INVALID_FORECAST", ["forecasts.0.q"])
    payload = _payload()
    payload["forecasts"][0]["q"] = ["0.1", "0.2", "0.3", "0.2", "0.1"]
    _assert_invalid(payload, "INVALID_FORECAST", ["forecasts.0.q"])


def test_forecast_rejects_nonfinite_values_and_overprecision():
    payload = _payload()
    payload["forecasts"][0]["q"][0] = "NaN"
    _assert_invalid(payload, "INVALID_FORECAST", ["forecasts.0.q.0"])
    payload = _payload()
    payload["forecasts"][0]["q"][0] = "0.1000000000000000001"
    _assert_invalid(payload, "INVALID_FORECAST", ["forecasts.0.q.0"])


def test_forecast_rejects_weight_mismatch_and_roster_over_limit():
    payload = _payload()
    payload["forecasts"][0]["weight"] = "0.4"
    _assert_invalid(payload, "INVALID_WEIGHT", ["forecasts"])
    payload = _payload()
    payload["forecasts"] *= 5
    _assert_invalid(payload, "INVALID_SCHEMA", ["forecasts"])


def test_forecast_rejects_extreme_out_of_domain_weights_before_sum():
    payload = {"schema_version": 1, "forecasts": [
        {"curator_id": "a", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"], "weight": "9.9e999999999999999999"},
        {"curator_id": "b", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"], "weight": "9.9e999999999999999999"},
    ]}
    _assert_invalid(payload, "INVALID_WEIGHT", ["forecasts.0.weight"])


def test_forecast_accepts_single_member_boundary_weight_one():
    from backend.ensemblelp.api import app
    payload = {"schema_version": 1, "forecasts": [
        {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"], "weight": "1"},
    ]}

    response = TestClient(app).post("/api/v1/forecast/preview", json=payload)

    assert response.status_code == 200
    assert response.json()["aggregate_q_wad"] == ["100000000000000000", "200000000000000000", "400000000000000000", "200000000000000000", "100000000000000000"]


def test_forecast_rejects_huge_probability_entry_before_sum():
    payload = _payload()
    payload["forecasts"][0]["q"][0] = "9.9e999999999999999999"
    _assert_invalid(payload, "INVALID_FORECAST", ["forecasts.0.q.0"])


def test_forecast_rejects_unknown_fields_with_structured_error():
    payload = _payload()
    payload["unexpected"] = "forbidden"
    _assert_invalid(payload)
