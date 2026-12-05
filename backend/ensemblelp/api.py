import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, StrictInt, StrictStr, ValidationError

from .calibration import calculate_calibration
from .docs_pages import document_html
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


@app.get("/docs/{doc_path:path}", response_model=None)
def published_document(doc_path: str) -> HTMLResponse:
    """Footer documents. Same host, so a private GitHub blob URL is not required."""
    page = document_html(doc_path)
    if page is None:
        return HTMLResponse("<!doctype html><title>Not found</title><p>Document not published.</p>", status_code=404)
    return page


@app.get("/api/v1/health")
def health():
    # The hosted container serves the wallet epoch. Chain writes stay in the browser.
    if os.environ.get("ENSEMBLELP_STATIC_DIR"):
        return {"service": "ensemblelp-web", "version": "0.1.0", "mode": "WALLET_DEMO", "chain_effects": False, "status": "ok"}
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


STATIC_DIR_ENV = "ENSEMBLELP_STATIC_DIR"
# Public testnet RPCs the wallet page reads. Keep this list aligned with frontend/src/live/chains.ts.
_RPC_ORIGINS = (
    "https://ethereum-sepolia-rpc.publicnode.com",
    "https://sepolia.drpc.org",
    "https://rpc-gel-sepolia.inkonchain.com",
    "https://sepolia-rollup.arbitrum.io",
    "https://iris-api-sandbox.circle.com",
    "https://testnet.across.to",
    "https://1rpc.io",
    "https://sepolia.base.org",
    "https://base-sepolia-rpc.publicnode.com",
    "https://base-sepolia.drpc.org",
    "https://sepolia.unichain.org",
    "https://unichain-sepolia-rpc.publicnode.com",
    "https://unichain-sepolia.drpc.org",
)
_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "connect-src 'self' " + " ".join(_RPC_ORIGINS) + "; frame-ancestors 'none'"
    ),
}


def mount_frontend(target: FastAPI, directory: str | os.PathLike[str]) -> None:
    """Serve the built frontend from `/` so `/api` is same-origin (no CORS needed).

    Must be called after all API routes are registered; routes win over the catch-all mount.
    """
    root = Path(directory)
    if not (root / "index.html").is_file():
        raise RuntimeError(f"{STATIC_DIR_ENV} must point to a built frontend containing index.html: {root}")

    @target.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        for name, value in _SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if request.url.path in ("/", "/index.html", "/release.json"):
            response.headers["Cache-Control"] = "no-cache"
        return response

    target.mount("/", StaticFiles(directory=root, html=True), name="frontend")


if os.environ.get(STATIC_DIR_ENV):
    mount_frontend(app, os.environ[STATIC_DIR_ENV])
