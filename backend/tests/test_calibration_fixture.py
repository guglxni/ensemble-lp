from decimal import Decimal

from fastapi.testclient import TestClient


def test_calibration_scores_match_fixture_and_update_by_relative_log_hedge():
    from backend.ensemblelp.api import app

    payload = {
        "schema_version": 1,
        "predictions": [
            {"curator_id": "alice", "q": ["0.10", "0.20", "0.40", "0.20", "0.10"]},
            {"curator_id": "bob", "q": ["0.10", "0.10", "0.20", "0.25", "0.35"]},
        ],
        "observed": ["0.05", "0.15", "0.40", "0.25", "0.15"],
        "reference": ["0.2", "0.2", "0.2", "0.2", "0.2"],
        "prior_weights": ["0.50", "0.50"],
        "eta": "0.2", "tau": "0.01", "loss_cap": "2",
    }
    result = TestClient(app).post("/api/v1/calibration/preview", json=payload)

    assert result.status_code == 200
    body = result.json()
    assert abs(Decimal(body["scores_relative_nats"][0]) - Decimal("0.1386294361119890618834464243")) < Decimal("1e-27")
    assert abs(Decimal(body["scores_relative_nats"][1]) - Decimal("0.00109881990687677999876062336")) < Decimal("1e-27")
    assert body["losses"][0] == "-0.138629436111989061883446424291635313615100026872051050824136"
    assert body["updated_weights"] == ["0.506808287356193235", "0.493191712643806765"]
    assert sum(map(int, body["updated_weights_wad"])) == 10**18
    assert body["evidence"]["algorithm"] == "relative-log-hedge-v1"
