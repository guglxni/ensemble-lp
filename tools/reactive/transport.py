"""Bounded read-only MCP subprocess and independent JSON-RPC transports."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Iterable

from .canonical import (
    MAX_JSON_BYTES,
    CanonicalError,
    dumps,
    loads,
    require_list,
    require_object,
    validate_https_url,
)
from .evidence import EvidenceStore


DEFAULT_MCP_ENDPOINT = "https://mcp.rnk.dev/mcp"
RETRY_CODES = {"SERVER_BUSY", "RPC_LIMIT_REACHED", "HTTP_429", "HTTP_503"}


class TransportError(RuntimeError):
    def __init__(self, code: str, evidence: Iterable[dict[str, Any]] = ()):
        super().__init__(code)
        self.code = code
        self.evidence = list(evidence)


class Fixture:
    """Explicit synthetic transport responses; never represented as live proof."""

    mode = "synthetic"

    def __init__(self, mcp: dict[str, Any], rpc: list[dict[str, Any]]):
        self.mcp = mcp
        self.rpc = rpc

    @classmethod
    def from_file(cls, path: str | os.PathLike[str]) -> "Fixture":
        raw = Path(path).read_bytes()
        value = require_object(
            loads(raw),
            "fixture",
            required=("schema_version",),
            optional=("mcp", "rpc"),
        )
        if value["schema_version"] != 1:
            raise CanonicalError("unsupported fixture schema version")
        mcp = value.get("mcp", {})
        if not isinstance(mcp, dict):
            raise CanonicalError("fixture mcp must be an object")
        rpc = require_list(value.get("rpc", []), "fixture rpc", maximum=1000)
        normalized = []
        for record in rpc:
            item = require_object(
                record,
                "fixture rpc record",
                required=("url", "method", "params", "response"),
            )
            normalized.append({
                "url": validate_https_url(item["url"], live=False),
                "method": _validate_method(item["method"]),
                "params": require_list(item["params"], "fixture RPC params", maximum=20),
                "response": item["response"],
            })
        return cls(mcp, normalized)

    def mcp_response(self, tool: str, arguments: dict[str, Any]) -> bytes:
        if tool not in self.mcp:
            raise TransportError("FIXTURE_MISSING_MCP_RESPONSE")
        return dumps(self.mcp[tool])

    def rpc_response(self, url: str, method: str, params: list[Any]) -> bytes:
        for record in self.rpc:
            if record["url"] == url and record["method"] == method and record["params"] == params:
                return dumps(record["response"])
        raise TransportError("FIXTURE_MISSING_RPC_RESPONSE")


def _validate_method(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith("eth_") or len(value) > 64:
        raise CanonicalError("only bounded eth_* read methods are accepted")
    if value not in {
        "eth_chainId",
        "eth_getTransactionReceipt",
        "eth_getBlockByNumber",
        "eth_blockNumber",
    }:
        raise CanonicalError("JSON-RPC method is not allowed by the read-only monitor")
    return value


def _safe_environment() -> dict[str, str]:
    allowed = ("PATH", "HOME", "LANG", "LC_ALL", "NPM_CONFIG_CACHE")
    return {key: os.environ[key] for key in allowed if key in os.environ}


def _retry_code(value: Any) -> str | None:
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"code", "errorCode", "verdict"} and isinstance(item, str):
                normalized = item.upper().replace(" ", "_")
                if normalized in RETRY_CODES:
                    return normalized
            found = _retry_code(item)
            if found:
                return found
    elif isinstance(value, list):
        for item in value:
            found = _retry_code(item)
            if found:
                return found
    return None


def _process_retry_code(stdout: bytes, stderr: bytes) -> str | None:
    text = (stdout + b"\n" + stderr).decode("utf-8", errors="replace").upper()
    for code in ("SERVER_BUSY", "RPC_LIMIT_REACHED"):
        if code in text:
            return code
    if "HTTP 429" in text or "STATUS 429" in text:
        return "HTTP_429"
    if "HTTP 503" in text or "STATUS 503" in text:
        return "HTTP_503"
    return None


def _validate_attempt_metadata(
    value: Any,
    name: str,
    fields: tuple[str, ...],
    *,
    synthetic: bool,
    expected_attempt: int | None,
) -> dict[str, Any]:
    metadata = require_object(value, name, required=fields)
    attempt = metadata["attempt"]
    if type(attempt) is not int or not 1 <= attempt <= 3:
        raise TransportError(f"{name.upper()}_METADATA")
    if expected_attempt is not None and attempt != expected_attempt:
        raise TransportError(f"{name.upper()}_ATTEMPT_ORDER")
    if type(metadata["synthetic"]) is not bool or metadata["synthetic"] is not synthetic:
        raise TransportError(f"{name.upper()}_SYNTHETIC_MISMATCH")
    error_code = metadata["error_code"]
    if error_code is not None and (not isinstance(error_code, str) or not error_code or len(error_code) > 128):
        raise TransportError(f"{name.upper()}_METADATA")
    return metadata


def validate_mcp_metadata(
    value: Any, *, synthetic: bool, expected_attempt: int | None = None,
) -> dict[str, Any]:
    metadata = _validate_attempt_metadata(
        value,
        "MCP",
        ("attempt", "synthetic", "exit_status", "stderr", "error_code"),
        synthetic=synthetic,
        expected_attempt=expected_attempt,
    )
    exit_status = metadata["exit_status"]
    if exit_status is not None and type(exit_status) is not int:
        raise TransportError("MCP_METADATA")
    if not isinstance(metadata["stderr"], str) or len(metadata["stderr"]) > MAX_JSON_BYTES:
        raise TransportError("MCP_METADATA")
    if exit_status is None and metadata["error_code"] is None:
        raise TransportError("MCP_METADATA")
    return metadata


def validate_mcp_attempt(
    stdout: bytes,
    metadata_value: Any,
    *,
    synthetic: bool,
    expected_attempt: int,
    attempts: int,
) -> tuple[dict[str, Any] | None, str | None]:
    """Validate one recorded MCP attempt for both live transport and replay."""
    metadata = validate_mcp_metadata(
        metadata_value, synthetic=synthetic, expected_attempt=expected_attempt,
    )
    if not isinstance(stdout, bytes):
        raise TransportError("MCP_MALFORMED_JSON")
    if len(stdout) > MAX_JSON_BYTES:
        raise TransportError("MCP_RESPONSE_TOO_LARGE")
    if metadata["error_code"] is not None:
        raise TransportError(metadata["error_code"])
    stderr = metadata["stderr"].encode("utf-8")
    if metadata["exit_status"] != 0:
        retry = _process_retry_code(stdout, stderr)
        if retry in RETRY_CODES and expected_attempt < attempts:
            return None, retry
        raise TransportError("MCP_EXIT_STATUS")
    try:
        response = loads(stdout)
    except CanonicalError as exc:
        raise TransportError("MCP_MALFORMED_JSON") from exc
    if not isinstance(response, dict):
        raise TransportError("MCP_MALFORMED_JSON")
    retry = _retry_code(response) or _process_retry_code(stdout, stderr)
    if retry:
        if expected_attempt < attempts:
            return None, retry
        raise TransportError(retry)
    return response, None


def validate_rpc_metadata(
    value: Any, *, synthetic: bool, expected_attempt: int | None = None,
) -> dict[str, Any]:
    metadata = _validate_attempt_metadata(
        value,
        "RPC",
        ("attempt", "synthetic", "http_status", "error_code"),
        synthetic=synthetic,
        expected_attempt=expected_attempt,
    )
    status = metadata["http_status"]
    if type(status) is not int or not 100 <= status <= 599:
        raise TransportError("RPC_METADATA")
    return metadata


def validate_rpc_response(value: Any) -> tuple[Any, str | None]:
    """Validate a complete JSON-RPC 2.0 response and its retry state."""
    try:
        response = require_object(
            value,
            "JSON-RPC response",
            required=("jsonrpc", "id"),
            optional=("result", "error"),
        )
    except CanonicalError as exc:
        raise TransportError("RPC_MALFORMED_JSON") from exc
    if response["jsonrpc"] != "2.0" or type(response["id"]) is not int or response["id"] != 1:
        raise TransportError("RPC_ID_MISMATCH")
    if ("result" in response) == ("error" in response):
        raise TransportError("RPC_MALFORMED_JSON")
    if "error" in response:
        try:
            error = require_object(
                response["error"], "JSON-RPC error",
                required=("code", "message"), optional=("data",),
            )
        except CanonicalError as exc:
            raise TransportError("RPC_MALFORMED_JSON") from exc
        if type(error["code"]) is not int or not isinstance(error["message"], str):
            raise TransportError("RPC_MALFORMED_JSON")
        message = error["message"].upper()
        retry = "RPC_LIMIT_REACHED" if "LIMIT" in message or "BUSY" in message else None
        return None, retry or "RPC_ERROR"
    return response["result"], None


def validate_rpc_attempt(
    raw: bytes,
    metadata_value: Any,
    *,
    synthetic: bool,
    expected_attempt: int,
    attempts: int,
) -> tuple[Any, str | None]:
    """Validate one recorded RPC attempt, including non-JSON HTTP retries."""
    metadata = validate_rpc_metadata(
        metadata_value, synthetic=synthetic, expected_attempt=expected_attempt,
    )
    if not isinstance(raw, bytes):
        raise TransportError("RPC_MALFORMED_JSON")
    if len(raw) > MAX_JSON_BYTES:
        raise TransportError("RPC_RESPONSE_TOO_LARGE")
    error_code = metadata["error_code"]
    status = metadata["http_status"]
    if error_code is not None:
        if error_code in {"SERVER_BUSY", "RPC_LIMIT_REACHED"}:
            # JSON-RPC busy/limit responses carry error_code=null in metadata;
            # the validated JSON-RPC envelope drives their retry outcome.
            raise TransportError("RPC_METADATA")
        if error_code in {"HTTP_429", "HTTP_503"} and status != int(error_code[5:]):
            raise TransportError("RPC_METADATA")
        if error_code == "RPC_HTTP_STATUS" and 200 <= status < 300:
            raise TransportError("RPC_METADATA")
        if error_code in RETRY_CODES and expected_attempt < attempts:
            return None, error_code
        raise TransportError(error_code)
    if not 200 <= status < 300:
        raise TransportError("RPC_HTTP_STATUS")
    try:
        response = loads(raw)
    except CanonicalError as exc:
        raise TransportError("RPC_MALFORMED_JSON") from exc
    result, outcome = validate_rpc_response(response)
    if outcome == "RPC_LIMIT_REACHED" and expected_attempt < attempts:
        return None, outcome
    if outcome is not None:
        raise TransportError(outcome)
    return result, None


class MCPClient:
    def __init__(
        self,
        store: EvidenceStore,
        *,
        endpoint: str = DEFAULT_MCP_ENDPOINT,
        fixture: Fixture | None = None,
        command_prefix: list[str] | tuple[str, ...] = ("npx", "--yes", "mcporter", "call"),
        timeout: float = 20.0,
        attempts: int = 3,
        sleeper: Callable[[float], None] = time.sleep,
    ):
        self.store = store
        self.endpoint = validate_https_url(endpoint)
        self.fixture = fixture
        self.command_prefix = tuple(command_prefix)
        if not self.command_prefix or any(not isinstance(part, str) or not part for part in self.command_prefix):
            raise CanonicalError("MCP command prefix must be a nonempty argument array")
        if not 0 < timeout <= 120 or not 1 <= attempts <= 3:
            raise CanonicalError("MCP timeout/attempt bounds are invalid")
        self.timeout = timeout
        self.attempts = attempts
        self.sleeper = sleeper

    def _expression(self, tool: str, arguments: dict[str, Any]) -> str:
        dumps(arguments)
        if not isinstance(tool, str) or not tool.replace("_", "a").isalnum() or len(tool) > 64:
            raise CanonicalError("invalid MCP tool name")
        fields = []
        for key in sorted(arguments):
            if not key.isidentifier():
                raise CanonicalError("invalid MCP argument name")
            fields.append(f"{key}: {json.dumps(arguments[key], ensure_ascii=False, allow_nan=False)}")
        return f"{self.endpoint}.{tool}({', '.join(fields)})"

    def call(self, tool: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        expression = self._expression(tool, arguments)
        request = {
            "endpoint": self.endpoint,
            "tool": tool,
            "arguments": arguments,
            "invocation": expression,
        }
        evidence: list[dict[str, Any]] = []
        for attempt in range(1, self.attempts + 1):
            if self.fixture is not None:
                try:
                    stdout = self.fixture.mcp_response(tool, arguments)
                    stderr = b""
                    exit_status = 0
                    error_code = None
                except TransportError as exc:
                    stdout = b""
                    stderr = b""
                    exit_status = None
                    error_code = exc.code
                metadata = {
                    "attempt": attempt,
                    "synthetic": True,
                    "exit_status": exit_status,
                    "stderr": "",
                    "error_code": error_code,
                }
                evidence.append(self.store.record("mcp-diagnostic", request, stdout, metadata))
            else:
                argv = [*self.command_prefix, expression, "--output", "json"]
                process = subprocess.Popen(
                    argv,
                    shell=False,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=_safe_environment(),
                    start_new_session=True,
                )
                timed_out = False
                try:
                    stdout, stderr = process.communicate(timeout=self.timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    stdout, stderr = process.communicate()
                except BaseException:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    raise
                exit_status = process.returncode
                error_code = "MCP_TIMEOUT" if timed_out else None
                metadata = {
                    "attempt": attempt,
                    "synthetic": False,
                    "exit_status": exit_status,
                    "stderr": stderr.decode("utf-8", errors="replace"),
                    "error_code": error_code,
                }
                evidence.append(self.store.record("mcp-diagnostic", request, stdout, metadata))
            try:
                response, retry = validate_mcp_attempt(
                    stdout,
                    metadata,
                    synthetic=self.fixture is not None,
                    expected_attempt=attempt,
                    attempts=self.attempts,
                )
            except TransportError as exc:
                raise TransportError(exc.code, evidence) from exc
            if retry:
                self.sleeper(0.25 * (2 ** (attempt - 1)))
                continue
            return response, evidence
        raise AssertionError("unreachable MCP retry state")


class JsonRPCClient:
    def __init__(
        self,
        store: EvidenceStore,
        *,
        fixture: Fixture | None = None,
        timeout: float = 15.0,
        attempts: int = 3,
        sleeper: Callable[[float], None] = time.sleep,
        opener: Callable[..., Any] = urllib.request.urlopen,
    ):
        self.store = store
        self.fixture = fixture
        if not 0 < timeout <= 120 or not 1 <= attempts <= 3:
            raise CanonicalError("RPC timeout/attempt bounds are invalid")
        self.timeout = timeout
        self.attempts = attempts
        self.sleeper = sleeper
        self.opener = opener

    def call(self, url: str, method: str, params: list[Any]) -> tuple[Any, list[dict[str, Any]]]:
        sanitized_url = validate_https_url(url)
        method = _validate_method(method)
        params = require_list(params, "RPC params", maximum=20)
        body = dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
        request = {"url": sanitized_url, "body": loads(body)}
        evidence: list[dict[str, Any]] = []
        for attempt in range(1, self.attempts + 1):
            synthetic = self.fixture is not None
            status = 200
            error_code = None
            try:
                if self.fixture is not None:
                    raw = self.fixture.rpc_response(sanitized_url, method, params)
                else:
                    http_request = urllib.request.Request(
                        sanitized_url,
                        data=body,
                        method="POST",
                        headers={
                            "Content-Type": "application/json",
                            "Accept": "application/json",
                            "User-Agent": "ensemblelp-reactive-readonly/1",
                        },
                    )
                    try:
                        with self.opener(http_request, timeout=self.timeout) as response:
                            status = getattr(response, "status", 200)
                            raw = response.read(MAX_JSON_BYTES + 1)
                    except urllib.error.HTTPError as exc:
                        status = exc.code
                        raw = exc.read(MAX_JSON_BYTES + 1)
                        if status in (429, 503):
                            error_code = f"HTTP_{status}"
                        else:
                            error_code = "RPC_HTTP_STATUS"
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                raw = b""
                error_code = "RPC_TIMEOUT" if isinstance(exc, TimeoutError) else "RPC_TRANSPORT"
            except TransportError as exc:
                raw = b""
                error_code = exc.code
            metadata = {
                "attempt": attempt,
                "synthetic": synthetic,
                "http_status": status,
                "error_code": error_code,
            }
            evidence.append(self.store.record("json-rpc-independent", request, raw, metadata))
            try:
                result, retry = validate_rpc_attempt(
                    raw,
                    metadata,
                    synthetic=synthetic,
                    expected_attempt=attempt,
                    attempts=self.attempts,
                )
            except TransportError as exc:
                raise TransportError(exc.code, evidence) from exc
            if retry:
                self.sleeper(0.25 * (2 ** (attempt - 1)))
                continue
            return result, evidence
        raise AssertionError("unreachable RPC retry state")
