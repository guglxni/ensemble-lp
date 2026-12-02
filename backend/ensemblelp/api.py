import json
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictInt, StrictStr, ValidationError

from .calibration import calculate_calibration
from .domain import RequestError, forecast_result, validate_forecasts
from .fixtures import load_fixture


class SafeJSONResponse(JSONResponse):
    def render(self, content: Any) -> bytes:
        return json.dumps(
            content,
            ensure_ascii=True,
            allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")


app = FastAPI(default_response_class=SafeJSONResponse)


class ForecastInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    curator_id: StrictStr
    q: list[StrictStr]
    weight: StrictStr


class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: StrictInt
    forecasts: list[ForecastInput]


class CalibrationPrediction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    curator_id: StrictStr
    q: list[StrictStr]


class CalibrationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: StrictInt
    predictions: list[CalibrationPrediction]
    observed: list[StrictStr]
    reference: list[StrictStr]
    prior_weights: list[StrictStr]
    eta: StrictStr
    tau: StrictStr
    loss_cap: StrictStr


def error_response(message: str, fields: dict[str, str], code: str) -> JSONResponse:
    return SafeJSONResponse(status_code=400, content={"error": {"code": code, "message": message, "fields": list(fields)}})


def _reject_json_constant(constant: str) -> Any:
    raise ValueError(f"Nonstandard JSON constant: {constant}")


async def _request_json(request: Request) -> Any:
    return json.loads(await request.body(), parse_constant=_reject_json_constant)


@app.get("/api/v1/health")
def health():
    return {"service": "ensemblelp-local-api", "version": "0.1.0", "mode": "SYNTHETIC_ONLY", "chain_effects": False, "status": "ok"}


@app.get("/api/v1/demo")
def demo():
    fixture = load_fixture()
    forecasts = [
        {"curator_id": "alice", "q": fixture["q_A_initial"], "weight": fixture["prior_weights"][0]},
        {"curator_id": "bob", "q": fixture["q_B"], "weight": fixture["prior_weights"][1]},
    ]
    changed = [dict(forecasts[0], q=fixture["q_A_deliberate_change"]), forecasts[1]]
    calibration_payload = {
        "schema_version": 1,
        "predictions": [{"curator_id": row["curator_id"], "q": row["q"]} for row in forecasts],
        "observed": fixture["observed_outcome_for_math_example"],
        "reference": fixture["uniform_reference"],
        "prior_weights": fixture["prior_weights"],
        "eta": fixture["eta"],
        "tau": fixture["tau"],
        "loss_cap": fixture["loss_cap_D"],
    }
    calibration = calculate_calibration(calibration_payload)
    return {
        "fixture": fixture,
        "initial_preview": forecast_result({"schema_version": 1, "forecasts": forecasts}, forecasts),
        "changed_preview": forecast_result({"schema_version": 1, "forecasts": changed}, changed),
        "calibration": calibration,
        "observation_example": {
            "source": "SYNTHETIC",
            "kind": "MATHEMATICAL_EXAMPLE",
            "explanation": "Illustrative synthetic outcome for local mathematics only; not a protocol observation or tick-time receipt.",
            "observed": fixture["observed_outcome_for_math_example"],
            "protocol_observation_status": "NOT_STARTED",
            "not_tick_time_receipt": True,
        },
        "capabilities": {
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
        },
    }


@app.post("/api/v1/forecast/preview")
async def forecast_preview(request: Request):
    try:
        payload = await _request_json(request)
        data = validate_forecasts(payload)
        return forecast_result(payload, data)
    except RequestError as exc:
        return error_response(exc.message, exc.fields, exc.code)
    except ValueError:
        return error_response("Malformed JSON request.", {"request": "must be valid JSON"}, "INVALID_JSON")


@app.post("/api/v1/calibration/preview")
async def calibration_preview(request: Request):
    try:
        payload = await _request_json(request)
        typed = CalibrationRequest.model_validate(payload)
        return calculate_calibration(typed.model_dump(mode="python"))
    except ValidationError as exc:
        fields = {".".join(str(part) for part in error["loc"]) or "request": error["type"] for error in exc.errors()}
        return error_response("Request validation failed.", fields, "INVALID_SCHEMA")
    except RequestError as exc:
        return error_response(exc.message, exc.fields, exc.code)
    except ValueError:
        return error_response("Malformed JSON request.", {"request": "must be valid JSON"}, "INVALID_JSON")
