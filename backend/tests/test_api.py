import json
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
@pytest.mark.parametrize(
    ("endpoint", "raw_template"),
    [
        (
            "/api/v1/forecast/preview",
            b'{"schema_version":%s,"forecasts":[{"curator_id":"alice","q":["0.2","0.2","0.2","0.2","0.2"],"weight":"1"}]}',
        ),
        (
            "/api/v1/calibration/preview",
            b'{"schema_version":%s,"predictions":[{"curator_id":"alice","q":["0.2","0.2","0.2","0.2","0.2"]},{"curator_id":"bob","q":["0.2","0.2","0.2","0.2","0.2"]}],"observed":["1","0","0","0","0"],"reference":["0.2","0.2","0.2","0.2","0.2"],"prior_weights":["0.5","0.5"],"eta":"0.2","tau":"0.01","loss_cap":"2"}',
        ),
    ],
    ids=["forecast", "calibration"],
)
def test_nonstandard_json_constants_return_invalid_json(endpoint, raw_template, constant):
    from backend.ensemblelp.api import app

    response = TestClient(app).post(
        endpoint,
        content=raw_template % constant.encode("ascii"),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 400
    assert response.content.isascii()
    assert json.loads(response.content) == {"error": {
        "code": "INVALID_JSON",
        "message": "Malformed JSON request.",
        "fields": ["request"],
    }}


@pytest.mark.parametrize(
    ("endpoint", "raw_body", "expected_field"),
    [
        (
            "/api/v1/forecast/preview",
            b'{"schema_version":1,"forecasts":[{"curator_id":"alice","q":["0.2","0.2","0.2","0.2","0.2"],"weight":"1"}]}',
            "aggregate_q",
        ),
        (
            "/api/v1/calibration/preview",
            b'{"schema_version":1,"predictions":[{"curator_id":"alice","q":["0.2","0.2","0.2","0.2","0.2"]},{"curator_id":"bob","q":["0.2","0.2","0.2","0.2","0.2"]}],"observed":["1","0","0","0","0"],"reference":["0.2","0.2","0.2","0.2","0.2"],"prior_weights":["0.5","0.5"],"eta":"0.2","tau":"0.01","loss_cap":"2"}',
            "updated_weights",
        ),
    ],
    ids=["forecast", "calibration"],
)
def test_valid_raw_json_controls_remain_accepted(endpoint, raw_body, expected_field):
    from backend.ensemblelp.api import app

    response = TestClient(app).post(
        endpoint,
        content=raw_body,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 200
    assert expected_field in response.json()


def test_health_reports_synthetic_only_mode():
    from backend.ensemblelp.api import app

    response = TestClient(app).get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"service": "ensemblelp-local-api", "version": "0.1.0", "mode": "SYNTHETIC_ONLY", "chain_effects": False, "status": "ok"}


def test_hosted_health_reports_wallet_demo(monkeypatch):
    from backend.ensemblelp.api import app

    monkeypatch.setenv("ENSEMBLELP_STATIC_DIR", "/tmp/ensemblelp-static-unused")
    response = TestClient(app).get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"service": "ensemblelp-web", "version": "0.1.0", "mode": "WALLET_DEMO", "chain_effects": False, "status": "ok"}


def test_demo_returns_canonical_fixture_and_targets():
    from backend.ensemblelp.api import app

    response = TestClient(app).get("/api/v1/demo")
    assert response.status_code == 200
    demo = response.json()
    source = Path(__file__).resolve().parents[2] / "research/integrator/math-fixture.json"
    assert demo["fixture"] == __import__("json").loads(source.read_text())
    assert demo["initial_preview"]["aggregate_q"] == ["0.1", "0.15", "0.3", "0.225", "0.225"]
    assert demo["changed_preview"]["aggregate_q"] == ["0.1", "0.125", "0.35", "0.2", "0.225"]


def test_demo_calibration_recomputes_when_observation_fixture_changes(monkeypatch):
    from copy import deepcopy

    from fastapi.testclient import TestClient

    from backend.ensemblelp import api

    original = api.load_fixture()
    baseline = TestClient(api.app).get("/api/v1/demo").json()["calibration"]
    mutated = deepcopy(original)
    mutated["observed_outcome_for_math_example"] = ["0.1", "0.1", "0.4", "0.25", "0.15"]
    monkeypatch.setattr(api, "load_fixture", lambda: deepcopy(mutated))

    changed = TestClient(api.app).get("/api/v1/demo").json()["calibration"]

    assert changed["observed"] == mutated["observed_outcome_for_math_example"]
    assert changed["scores_relative_nats"] != baseline["scores_relative_nats"]
    assert changed["losses"] != baseline["losses"]
    assert changed["updated_weights"] != baseline["updated_weights"]


def test_demo_calibration_matches_the_fixture_values():
    from backend.ensemblelp.api import app

    data = TestClient(app).get("/api/v1/demo").json()
    fixture = data["fixture"]
    calibration = data["calibration"]
    expected = list(zip(calibration["scores_relative_nats"], fixture["scores_relative_nats"])) + list(zip(calibration["losses"], fixture["losses"]))
    assert all(abs(Decimal(actual) - Decimal(reference)) <= Decimal("1e-27") for actual, reference in expected)
    expected_weights = zip(calibration["updated_weights"], fixture["weights_after_round"])
    assert all(abs(Decimal(actual) - Decimal(reference)) <= Decimal("1e-17") for actual, reference in expected_weights)


def test_demo_declares_synthetic_observation_and_closed_integration_gates():
    from backend.ensemblelp.api import app

    demo = TestClient(app).get("/api/v1/demo").json()

    assert demo["observation_example"] == {
        "source": "SYNTHETIC",
        "kind": "MATHEMATICAL_EXAMPLE",
        "explanation": "Illustrative synthetic outcome for local mathematics only; not a protocol observation or tick-time receipt.",
        "observed": demo["fixture"]["observed_outcome_for_math_example"],
        "protocol_observation_status": "NOT_STARTED",
        "not_tick_time_receipt": True,
    }
    assert demo["capabilities"] == {
        "local": {
            "forecast_preview": True,
            "calibration_preview": True,
            "canonical_math_fixture": True,
        },
        "integration_gates": {
            "v4_adapter": "CLOSED",
            "wallet_signing": "CLOSED",
            "oracle_chainlink": "CLOSED",
            "reactive": "CLOSED",
            "economics": "CLOSED",
            "chain_effects": "CLOSED",
        },
    }


def test_demo_is_deterministic_and_disclaims_execution_and_economics():
    from backend.ensemblelp.api import app

    client = TestClient(app)
    one, two = client.get("/api/v1/demo"), client.get("/api/v1/demo")
    assert one.content == two.content
    for preview in (one.json()["initial_preview"], one.json()["changed_preview"]):
        assert preview["execution"]["allocation_status"] == "NOT_ATTEMPTED"
        assert preview["execution"]["economics_status"] == "UNAVAILABLE"
        assert preview["execution"]["actual_positions"] == []
    assert one.json()["capabilities"]["integration_gates"]["chain_effects"] == "CLOSED"
