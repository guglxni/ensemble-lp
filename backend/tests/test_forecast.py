import hashlib
import json
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient


def render_wad(value):
    text = format(Decimal(value) / Decimal(10**18), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _payload():
    return {"schema_version": 1, "forecasts": [
        {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"], "weight": "0.5"},
        {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"], "weight": "0.5"},
    ]}


def test_forecast_preview_returns_weighted_aggregate_and_local_digest():
    from backend.ensemblelp.api import app

    payload = _payload()
    response = TestClient(app).post("/api/v1/forecast/preview", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert result["bins"] == ["far-below", "below", "center", "above", "far-above"]
    assert result["aggregate_q"] == ["0.1", "0.15", "0.3", "0.225", "0.225"]
    assert all(isinstance(value, str) for value in result["aggregate_q"])
    assert sum(int(value) for value in result["aggregate_q_wad"]) == 10**18
    assert result["evidence"]["preview_digest"] == hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")).hexdigest()
    assert result["evidence"]["not_chain_commitment"] is True
    assert result["execution"]["transaction_hash"] is None
    assert result["notice"] == "Computed synthetic target; not a transaction, position, observation or economic result."


def test_repeating_aggregate_q_is_exactly_the_canonical_wad_rendering():
    from backend.ensemblelp.api import app

    payload = {"schema_version": 1, "forecasts": [
        {"curator_id": "alice", "q": ["0.3", "0.1", "0.2", "0.2", "0.2"], "weight": "0.333333333333333333"},
        {"curator_id": "bob", "q": ["0.1", "0.3", "0.2", "0.2", "0.2"], "weight": "0.666666666666666667"},
    ]}
    response = TestClient(app).post("/api/v1/forecast/preview", json=payload)

    assert response.status_code == 200
    result = response.json()
    assert result["aggregate_q_wad"] == ["166666666666666667", "233333333333333333", "200000000000000000", "200000000000000000", "200000000000000000"]
    assert result["aggregate_q"] == ["0.166666666666666667", "0.233333333333333333", "0.2", "0.2", "0.2"]
    assert result["aggregate_q"] == [render_wad(value) for value in result["aggregate_q_wad"]]
    assert sum(map(int, result["aggregate_q_wad"])) == 10**18


def test_positive_forecast_lane_too_small_for_wad_fails_closed():
    import pytest

    from backend.ensemblelp.domain import RequestError, make_preview

    forecasts = [{"curator_id": "alice", "q": [
        "0.0000000000000000004", "0.2499999999999999999", "0.25", "0.25",
        "0.2499999999999999997",
    ], "weight": "1"}]

    with pytest.raises(RequestError) as error:
        make_preview(forecasts)

    assert error.value.code == "INVALID_FORECAST"
    assert error.value.message == "A positive aggregate lane cannot be represented at WAD precision."
    assert list(error.value.fields) == ["aggregate_q.0"]


def test_error_envelope_classifies_duplicate_curator_exactly():
    from backend.ensemblelp.api import app

    payload = _payload()
    payload["forecasts"][1]["curator_id"] = "alice"
    response = TestClient(app).post("/api/v1/forecast/preview", json=payload)

    assert response.status_code == 400
    assert response.json() == {"error": {
        "code": "DUPLICATE_CURATOR",
        "message": "Duplicate curator_id.",
        "fields": ["forecasts.1.curator_id"],
    }}


def test_error_envelope_classifies_malformed_json_exactly():
    from backend.ensemblelp.api import app

    response = TestClient(app).post("/api/v1/forecast/preview", content="{")

    assert response.status_code == 400
    assert response.json() == {"error": {
        "code": "INVALID_JSON",
        "message": "Malformed JSON request.",
        "fields": ["request"],
    }}


@pytest.mark.parametrize("raw_body", [b"{", b'{"schema_version":1,"forecasts":[],"curator_id":"\xff"}'])
def test_malformed_raw_json_and_utf8_return_safe_json_error(raw_body):
    from backend.ensemblelp.api import app

    response = TestClient(app).post(
        "/api/v1/forecast/preview",
        content=raw_body,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 400
    assert response.content.isascii()
    assert json.loads(response.content) == {"error": {
        "code": "INVALID_JSON",
        "message": "Malformed JSON request.",
        "fields": ["request"],
    }}


def test_error_envelope_classifies_wrong_q_exactly():
    from backend.ensemblelp.api import app

    payload = _payload()
    payload["forecasts"][0]["q"] = ["0.1", "0.2", "0.4", "0.2"]
    response = TestClient(app).post("/api/v1/forecast/preview", json=payload)

    assert response.status_code == 400
    assert response.json() == {"error": {
        "code": "INVALID_FORECAST",
        "message": "A probability vector must contain exactly five decimal strings.",
        "fields": ["forecasts.0.q"],
    }}


def test_error_envelope_classifies_bad_weight_exactly():
    from backend.ensemblelp.api import app

    payload = _payload()
    payload["forecasts"][0]["weight"] = "0.4"
    response = TestClient(app).post("/api/v1/forecast/preview", json=payload)

    assert response.status_code == 400
    assert response.json() == {"error": {
        "code": "INVALID_WEIGHT",
        "message": "Weights must sum exactly to one.",
        "fields": ["forecasts"],
    }}


@pytest.mark.parametrize(
    "curator_id,ensure_ascii",
    [("\ud800", True), ("café", False), ("😀\n\t\x00", True)],
    ids=["lone-surrogate", "utf8-nonascii", "surrogate-pair-and-controls"],
)
def test_forecast_json_strings_have_ascii_safe_digest_and_response(curator_id, ensure_ascii):
    from backend.ensemblelp.api import app

    payload = _payload()
    payload["forecasts"][0]["curator_id"] = curator_id
    request_text = json.dumps(payload, ensure_ascii=ensure_ascii, separators=(",", ":"))
    request_bytes = request_text.encode("ascii" if ensure_ascii else "utf-8")
    if ensure_ascii:
        assert request_bytes.isascii()

    response = TestClient(app).post(
        "/api/v1/forecast/preview",
        content=request_bytes,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 200
    assert response.content.isascii()
    result = json.loads(response.content)
    assert result["forecasts"][0]["curator_id"] == curator_id
    expected_digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    ).hexdigest()
    assert result["evidence"]["preview_digest"] == expected_digest
    escaped_id = json.dumps(curator_id, ensure_ascii=True)[1:-1].encode("ascii")
    assert escaped_id in response.content


@pytest.mark.parametrize("curator_id", ["   ", "\t", "\n\t"], ids=["spaces", "tab", "newline-tab"])
def test_forecast_preserves_whitespace_only_curator_ids_from_raw_json(curator_id):
    from backend.ensemblelp.api import app

    payload = _payload()
    payload["forecasts"][0]["curator_id"] = curator_id
    request_bytes = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode("ascii")

    response = TestClient(app).post(
        "/api/v1/forecast/preview",
        content=request_bytes,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 200
    assert response.content.isascii()
    result = json.loads(response.content)
    assert result["forecasts"][0]["curator_id"] == curator_id
    expected_digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    ).hexdigest()
    assert result["evidence"]["preview_digest"] == expected_digest


def test_error_response_escapes_surrogate_from_raw_ascii_json_key():
    from backend.ensemblelp.api import app

    raw_request = b'{"schema_version":1,"forecasts":[],"\\ud800":true}'

    response = TestClient(app).post(
        "/api/v1/forecast/preview",
        content=raw_request,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 400
    assert response.content.isascii()
    result = json.loads(response.content)
    assert result["error"]["code"] == "INVALID_SCHEMA"
    assert "\ud800" in result["error"]["fields"]
    assert b"\\ud800" in response.content


def test_calibration_preview_round_trips_lone_surrogate_from_ascii_json():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "\ud800", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
            {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"]},
        ],
        "observed": ["0.05", "0.15", "0.4", "0.25", "0.15"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.5", "0.5"],
        "eta": "0.2",
        "tau": "0.01",
        "loss_cap": "2",
    }
    raw_request = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode("ascii")

    response = TestClient(app).post(
        "/api/v1/calibration/preview",
        content=raw_request,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 200
    assert response.content.isascii()
    result = json.loads(response.content)
    assert result["forecasts"][0]["curator_id"] == "\ud800"
    assert json.dumps("\ud800", ensure_ascii=True)[1:-1].encode("ascii") in response.content


def test_calibration_observation_error_envelope_is_exact():
    from backend.ensemblelp.api import app

    payload = {"schema_version": 1, "predictions": [
        {"curator_id": "alice", "q": ["0.1", "0.2", "0.4", "0.2", "0.1"]},
        {"curator_id": "bob", "q": ["0.1", "0.1", "0.2", "0.25", "0.35"]},
    ], "observed": ["0", "0", "0", "0", "0"],
       "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"], "prior_weights": ["0.5", "0.5"],
       "eta": "0.2", "tau": "0.01", "loss_cap": "2"}
    response = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert response.status_code == 400
    assert response.json() == {"error": {
        "code": "INVALID_OBSERVATION",
        "message": "Probability vector must sum exactly to one.",
        "fields": ["observed"],
    }}
