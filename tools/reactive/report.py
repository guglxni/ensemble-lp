"""Canonical aggregate reports and cross-chain event-relation checks."""

from __future__ import annotations

import os
import re
import stat
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

from .canonical import (
    MAX_JSON_BYTES,
    CanonicalError,
    dumps,
    loads,
    parse_chain_int,
    require_list,
    require_object,
    sha256,
    validate_address,
    validate_hash32,
    validate_https_url,
)
from .monitor import (
    KEEPER_FUNCTION_SIGNATURE,
    MAX_SAFE_CHAIN_ID,
    Monitor,
    event_policy_finding,
    expected_topics,
    finding,
    normalize_expected_filter,
    normalize_source_evidence,
    source_evidence_findings,
    validate_request_key,
)
from .transport import (
    TransportError,
    validate_mcp_attempt,
    validate_mcp_metadata,
    validate_rpc_attempt,
    validate_rpc_metadata,
)


_COMPONENT_KINDS = {
    "network", "subscriptions", "health", "trace-origin", "trace-reactive", "decode-callback", "destination",
}
_EXPECTED_TRANSPORT = {
    "network": "mcp-diagnostic",
    "subscriptions": "mcp-diagnostic",
    "health": "mcp-diagnostic",
    "trace-origin": "mcp-diagnostic",
    "trace-reactive": "mcp-diagnostic",
    "decode-callback": "mcp-diagnostic",
    "destination": "json-rpc-independent",
}
_EXPECTED_TOOL = {
    "network": "get_network_info",
    "subscriptions": "list_subscriptions",
    "health": "get_rc_health",
    "trace-origin": "trace_origin_event",
    "trace-reactive": "trace_reactive_tx",
    "decode-callback": "decode_callback",
}
_VERDICTS = {"OK", "WARN", "FAIL", "UNAVAILABLE"}
_RANK = {"OK": 0, "WARN": 1, "UNAVAILABLE": 2, "FAIL": 3}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_FULL_DATA = {
    "network": {
        "network", "chain_id", "system_contract", "head", "sequencer_ingesting",
        "diagnostic_verdict", "lanes", "required_lanes",
    },
    "subscriptions": {
        "rc", "deployer", "deployer_check", "diagnostic_verdict", "expected_filter", "subscriptions", "deployer_subscriptions",
    },
    "health": {
        "rc", "diagnostic_verdict", "debt", "reserves", "balance", "active_subscription_count", "can_pay",
        "can_react", "payment_failure_count", "react_revert_count",
    },
    "trace-reactive": {
        "reactive_transaction_hash", "origin", "callbacks", "react_succeeded", "diagnostic_verdict", "expected_filter",
    },
    "trace-origin": {
        "origin_chain_id", "transaction_hash", "log_index", "rc", "reactive_transaction_hashes",
        "callbacks", "source_block_hash", "source_block_number", "source_timestamp", "source_finalized", "diagnostic_verdict",
        "expected_filter", "origin_event", "source_evidence",
    },
    "decode-callback": {
        "reactive_transaction_hash", "payload", "destination_chain_id", "recipient", "gas_limit", "rc",
        "function_signature", "diagnostic_verdict", "first_address_slot_valid", "gas_valid",
        "recipient_has_code", "callback_sender_matches_rc", "destination_debt", "destination_debt_clear",
        "decoded_destination_chain_id", "decoded_recipient", "decoded_rc", "decoded_gas_limit",
        "expected_filter", "origin_event",
    },
    "destination": {
        "chain_id", "transaction_hash", "rpc_url", "receipt_status", "block_number", "block_hash",
        "block_timestamp", "canonical_block_hash", "latest_block_number", "latest_block_hash", "finalized_block_number",
        "finalized_block_hash", "finalized", "confirmations",
    },
}
_PARTIAL_DATA = {
    "network": set(),
    "subscriptions": {"rc", "deployer"},
    "health": {"rc"},
    "trace-reactive": {"reactive_transaction_hash"},
    "trace-origin": {"origin_chain_id", "transaction_hash", "log_index", "rc"},
    "decode-callback": {
        "reactive_transaction_hash", "payload", "destination_chain_id", "recipient", "gas_limit", "rc",
        "function_signature",
    },
    "destination": _FULL_DATA["destination"],
}


def _sha(value: Any, name: str) -> str:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise CanonicalError(f"{name} must be a lowercase SHA-256 digest")
    return value


def _relative_file(value: Any) -> str:
    if not isinstance(value, str):
        raise CanonicalError("evidence file must be relative text")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or not value:
        raise CanonicalError("evidence file escapes its run directory")
    return value


def _validate_evidence(value: Any) -> list[dict[str, Any]]:
    records = require_list(value, "component evidence", maximum=10000)
    for record in records:
        require_object(
            record,
            "evidence reference",
            required=(
                "id", "transport", "request_file", "request_sha256", "response_file",
                "response_sha256", "metadata_file", "metadata_sha256",
            ),
        )
        if not isinstance(record["id"], str) or not record["id"]:
            raise CanonicalError("evidence id must be nonempty text")
        if record["transport"] not in {"mcp-diagnostic", "json-rpc-independent"}:
            raise CanonicalError("evidence transport must preserve diagnostic/RPC separation")
        _relative_file(record["request_file"])
        _relative_file(record["response_file"])
        _relative_file(record["metadata_file"])
        _sha(record["request_sha256"], "request hash")
        _sha(record["response_sha256"], "response hash")
        _sha(record["metadata_sha256"], "metadata hash")
    return records


def _validate_findings(value: Any) -> list[dict[str, Any]]:
    records = require_list(value, "component findings", maximum=10000)
    for record in records:
        require_object(record, "finding", required=("code", "verdict", "message"))
        if not isinstance(record["code"], str) or not isinstance(record["message"], str):
            raise CanonicalError("finding code/message must be text")
        if record["verdict"] not in _VERDICTS:
            raise CanonicalError("finding verdict is invalid")
    return records


def _validate_callback(value: Any) -> None:
    require_object(
        value,
        "normalized callback",
        required=("destination_chain_id", "transaction_hash", "recipient", "proxy", "sender", "status", "request_key"),
    )
    parse_chain_int(value["destination_chain_id"], "callback chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
    for key in ("transaction_hash",):
        if value[key] is not None:
            validate_hash32(value[key], key)
    if value["request_key"] is not None:
        validate_request_key(value["request_key"])
    for key in ("recipient", "proxy", "sender"):
        if value[key] is not None:
            validate_address(value[key], key)
    if not isinstance(value["status"], str):
        raise CanonicalError("callback status must be text")


def _validate_expected_filter(value: Any) -> None:
    if value is not None:
        normalize_expected_filter(value)


def _validate_origin_event(value: Any) -> None:
    if value is None:
        return
    origin = require_object(value, "normalized origin event", required=("chain_id", "contract", "topics"))
    if origin["chain_id"] is not None:
        parse_chain_int(origin["chain_id"], "origin event chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
    if origin["contract"] is not None:
        validate_address(origin["contract"], "origin event contract")
    if origin["topics"] is not None:
        topics = require_list(origin["topics"], "origin event topics", maximum=4)
        if not topics:
            raise CanonicalError("origin event topics must contain topic0")
        for topic in topics:
            validate_hash32(topic, "origin event topic")


def _validate_data(kind: str, data: dict[str, Any]) -> None:
    full = _FULL_DATA[kind]
    partial = _PARTIAL_DATA[kind]
    if set(data) == full:
        pass
    elif kind != "destination" and set(data) <= partial:
        return
    else:
        raise CanonicalError(f"{kind} data has an exact-schema mismatch")
    if kind == "network":
        if data["network"] != "lasna":
            raise CanonicalError("network report must be Lasna")
        parse_chain_int(data["chain_id"], "network chain", maximum=MAX_SAFE_CHAIN_ID)
        validate_address(data["system_contract"], "system contract")
        if not isinstance(data["sequencer_ingesting"], (bool, type(None))):
            raise CanonicalError("sequencer state must be boolean or null")
        if data["head"] is not None:
            parse_chain_int(data["head"], "network head")
        if not isinstance(data["diagnostic_verdict"], str):
            raise CanonicalError("network diagnostic verdict must be text")
        for lane in require_list(data["lanes"], "network lanes"):
            require_object(lane, "network lane", required=("chain_id", "name", "callback_proxy"))
            parse_chain_int(lane["chain_id"], "lane chain", maximum=MAX_SAFE_CHAIN_ID)
            if not isinstance(lane["name"], str):
                raise CanonicalError("lane name must be text")
            if lane["callback_proxy"] is not None:
                validate_address(lane["callback_proxy"], "lane proxy")
        for lane in require_list(data["required_lanes"], "required lanes"):
            require_object(lane, "required lane", required=("chain_id", "expected_callback_proxy", "callback_proxy"))
            parse_chain_int(lane["chain_id"], "required lane chain", maximum=MAX_SAFE_CHAIN_ID)
            validate_address(lane["expected_callback_proxy"], "expected lane proxy")
            if lane["callback_proxy"] is not None:
                validate_address(lane["callback_proxy"], "observed lane proxy")
    elif kind == "subscriptions":
        validate_address(data["rc"], "RC")
        if not isinstance(data["diagnostic_verdict"], str):
            raise CanonicalError("subscriptions diagnostic verdict must be text")
        if data["deployer"] is not None:
            validate_address(data["deployer"], "deployer")
        if data["deployer_check"] not in {"checked", "not-configured", "not-reported-by-mcp"}:
            raise CanonicalError("deployer check state is invalid")
        expected = data["expected_filter"]
        _validate_expected_filter(expected)
        for record in require_list(data["subscriptions"], "subscriptions") + require_list(data["deployer_subscriptions"], "deployer subscriptions"):
            require_object(record, "normalized subscription", required=("origin_chain_id", "origin_contract", "topics", "active"))
            parse_chain_int(record["origin_chain_id"], "subscription chain", maximum=MAX_SAFE_CHAIN_ID)
            validate_address(record["origin_contract"], "origin contract")
            if not isinstance(record["active"], bool) or len(require_list(record["topics"], "topics", maximum=4)) != 4:
                raise CanonicalError("subscription active/topics schema mismatch")
            for topic in record["topics"]:
                if topic != "any":
                    validate_hash32(topic, "subscription topic")
    elif kind == "health":
        validate_address(data["rc"], "RC")
        if not isinstance(data["diagnostic_verdict"], str):
            raise CanonicalError("health diagnostic verdict must be text")
        for key in ("debt", "reserves", "balance", "active_subscription_count", "payment_failure_count", "react_revert_count"):
            if data[key] is not None:
                parse_chain_int(data[key], key)
        for key in ("can_pay", "can_react"):
            if not isinstance(data[key], (bool, type(None))):
                raise CanonicalError("health capabilities must be boolean or null")
    elif kind == "trace-reactive":
        validate_hash32(data["reactive_transaction_hash"], "Reactive transaction")
        if not isinstance(data["diagnostic_verdict"], str):
            raise CanonicalError("Reactive trace diagnostic verdict must be text")
        if data["origin"] is not None:
            origin = require_object(
                data["origin"], "normalized origin",
                required=("chain_id", "transaction_hash", "log_index", "block_hash", "contract", "topics", "source_evidence"),
            )
            parse_chain_int(origin["chain_id"], "origin chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
            validate_hash32(origin["transaction_hash"], "origin transaction")
            parse_chain_int(origin["log_index"], "origin log index", maximum=MAX_SAFE_CHAIN_ID)
            if origin["block_hash"] is not None:
                validate_hash32(origin["block_hash"], "origin block")
            normalize_source_evidence(origin["source_evidence"])
            if origin["contract"] is not None:
                validate_address(origin["contract"], "origin event contract")
            if origin["topics"] is not None:
                topics = require_list(origin["topics"], "origin event topics", maximum=4)
                if not topics:
                    raise CanonicalError("origin event topics must contain topic0")
                for topic in topics:
                    validate_hash32(topic, "origin event topic")
        _validate_expected_filter(data["expected_filter"])
        for callback in require_list(data["callbacks"], "callbacks"):
            _validate_callback(callback)
        if not isinstance(data["react_succeeded"], (bool, type(None))):
            raise CanonicalError("react success must be boolean or null")
    elif kind == "trace-origin":
        parse_chain_int(data["origin_chain_id"], "origin chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
        if not isinstance(data["diagnostic_verdict"], str):
            raise CanonicalError("origin trace diagnostic verdict must be text")
        validate_hash32(data["transaction_hash"], "origin transaction")
        parse_chain_int(data["log_index"], "origin log index", maximum=MAX_SAFE_CHAIN_ID)
        if data["rc"] is not None:
            validate_address(data["rc"], "RC")
        for tx in require_list(data["reactive_transaction_hashes"], "Reactive transactions"):
            validate_hash32(tx, "Reactive transaction")
        for callback in require_list(data["callbacks"], "callbacks"):
            _validate_callback(callback)
        for key in ("source_block_hash",):
            if data[key] is not None:
                validate_hash32(data[key], key)
        if data["source_block_number"] is not None:
            parse_chain_int(data["source_block_number"], "source block number")
        if data["source_timestamp"] is not None:
            parse_chain_int(data["source_timestamp"], "source timestamp", maximum=MAX_SAFE_CHAIN_ID)
        if not isinstance(data["source_finalized"], (bool, type(None))):
            raise CanonicalError("source finality must be boolean or null")
        normalize_source_evidence(data["source_evidence"])
        _validate_expected_filter(data["expected_filter"])
        _validate_origin_event(data["origin_event"])
    elif kind == "decode-callback":
        if data["reactive_transaction_hash"] is not None:
            validate_hash32(data["reactive_transaction_hash"], "Reactive transaction")
        if data["payload"] is not None and (
            not isinstance(data["payload"], str)
            or len(data["payload"]) > 200000
            or re.fullmatch(r"0x[0-9a-fA-F]*", data["payload"]) is None
        ):
            raise CanonicalError("decode payload is invalid")
        if (data["reactive_transaction_hash"] is None) == (data["payload"] is None):
            raise CanonicalError("decode component requires exactly one input source")
        parse_chain_int(data["destination_chain_id"], "decode destination chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
        validate_address(data["recipient"], "decode recipient")
        validate_address(data["rc"], "decode RC")
        parse_chain_int(data["gas_limit"], "decode gas limit", maximum=MAX_SAFE_CHAIN_ID)
        if data["function_signature"] != KEEPER_FUNCTION_SIGNATURE:
            raise CanonicalError(f"decode function signature must be {KEEPER_FUNCTION_SIGNATURE}")
        if not isinstance(data["diagnostic_verdict"], str):
            raise CanonicalError("decode diagnostic verdict must be text")
        for key in (
            "first_address_slot_valid", "gas_valid", "recipient_has_code", "callback_sender_matches_rc",
            "destination_debt_clear",
        ):
            if not isinstance(data[key], (bool, type(None))):
                raise CanonicalError(f"{key} must be boolean or null")
        for key in ("destination_debt", "decoded_destination_chain_id", "decoded_gas_limit"):
            if data[key] is not None:
                parse_chain_int(data[key], key, maximum=MAX_SAFE_CHAIN_ID)
        for key in ("decoded_recipient", "decoded_rc"):
            if data[key] is not None:
                validate_address(data[key], key)
        _validate_expected_filter(data["expected_filter"])
        _validate_origin_event(data["origin_event"])
    elif kind == "destination":
        parse_chain_int(data["chain_id"], "destination chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
        validate_hash32(data["transaction_hash"], "destination transaction")
        validate_https_url(data["rpc_url"])
        for key in ("block_hash", "canonical_block_hash", "latest_block_hash", "finalized_block_hash"):
            if data[key] is not None:
                validate_hash32(data[key], key)
        for key in ("receipt_status", "block_number", "block_timestamp", "latest_block_number", "finalized_block_number", "confirmations"):
            if data[key] is not None:
                parse_chain_int(data[key], key)
        if not isinstance(data["finalized"], (bool, type(None))):
            raise CanonicalError("destination finality must be boolean or null")


def validate_component(value: Any) -> dict[str, Any]:
    require_object(
        value,
        "monitor component",
        required=("schema_version", "kind", "mode", "verdict", "summary", "findings", "data", "evidence"),
    )
    if value["schema_version"] != 1 or value["kind"] not in _COMPONENT_KINDS:
        raise CanonicalError("unsupported monitor component schema")
    if value["mode"] not in {"live", "synthetic"} or value["verdict"] not in _VERDICTS:
        raise CanonicalError("monitor component mode/verdict is invalid")
    if not isinstance(value["summary"], str) or not isinstance(value["data"], dict):
        raise CanonicalError("monitor component summary/data schema mismatch")
    _validate_findings(value["findings"])
    evidence = _validate_evidence(value["evidence"])
    if not evidence:
        raise CanonicalError("component evidence must be nonempty")
    expected_transport = _EXPECTED_TRANSPORT[value["kind"]]
    if any(record["transport"] != expected_transport for record in evidence):
        raise CanonicalError("component evidence transport/kind mismatch")
    _validate_data(value["kind"], value["data"])
    derived_verdict = max(
        (item["verdict"] for item in value["findings"]),
        key=_RANK.__getitem__,
        default="OK",
    )
    if value["verdict"] != derived_verdict:
        raise CanonicalError("component verdict must equal its worst nested finding")
    dumps(value)
    return value


def _directory_flags() -> int:
    return os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)


def _open_directory_at(parent_fd: int, name: str) -> int:
    if name in {"", ".", "..", "/"}:
        raise CanonicalError("unsafe component directory")
    try:
        descriptor = os.open(name, _directory_flags(), dir_fd=parent_fd)
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            os.close(descriptor)
            raise CanonicalError("component parent is not a directory")
        return descriptor
    except OSError as exc:
        raise CanonicalError("component parent is missing, symlinked, or unsafe") from exc


def _open_directory_path(path: Path) -> int:
    """Open an absolute normalized path from the filesystem root without links."""
    if not path.is_absolute():
        raise CanonicalError("component trusted root must be absolute")
    try:
        descriptor = os.open("/", _directory_flags())
    except OSError as exc:
        raise CanonicalError("cannot open component trusted root") from exc
    for part in path.parts[1:]:
        try:
            next_descriptor = _open_directory_at(descriptor, part)
        except CanonicalError:
            os.close(descriptor)
            raise
        os.close(descriptor)
        descriptor = next_descriptor
    return descriptor


def _read_bounded_file_at(parent_fd: int, name: str, label: str) -> bytes:
    if name in {"", ".", "..", "/"}:
        raise CanonicalError(f"{label} has an unsafe filename")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    descriptor = None
    try:
        descriptor = os.open(name, flags, dir_fd=parent_fd)
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            raise CanonicalError(f"{label} is not a regular file")
        if info.st_size > MAX_JSON_BYTES:
            raise CanonicalError(f"{label} exceeds size bound")
        chunks = []
        size = 0
        while True:
            chunk = os.read(descriptor, 65536)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_JSON_BYTES:
                raise CanonicalError(f"{label} exceeds size bound")
            chunks.append(chunk)
        return b"".join(chunks)
    except OSError as exc:
        raise CanonicalError(f"{label} is missing, symlinked, or unsafe") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)


class _ComponentBundle:
    """Descriptor-contained view of one validated component run directory."""

    def __init__(self, source: Path):
        self.base_fd = _open_directory_path(source.parent)

    def close(self) -> None:
        os.close(self.base_fd)

    def read(self, name: str, label: str) -> bytes:
        return _read_bounded_file_at(self.base_fd, name, label)

    def read_relative(self, relative: PurePosixPath, label: str) -> bytes:
        parent_fd = self.base_fd
        owned = False
        try:
            for part in relative.parts[:-1]:
                next_fd = _open_directory_at(parent_fd, part)
                if owned:
                    os.close(parent_fd)
                parent_fd = next_fd
                owned = True
            return _read_bounded_file_at(parent_fd, relative.name, label)
        finally:
            if owned:
                os.close(parent_fd)


class _ReplayMCP:
    def __init__(self, records: list[dict[str, Any]], synthetic: bool):
        self.records = records
        self.synthetic = synthetic

    def call(self, tool: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        if not 1 <= len(self.records) <= 3:
            raise CanonicalError("component content replay requires one to three MCP attempts")
        references = []
        for index, record in enumerate(self.records):
            attempt = index + 1
            request = record["request"]
            if request["tool"] != tool or request["arguments"] != arguments:
                raise CanonicalError("component content does not match raw MCP request")
            response, retry = validate_mcp_attempt(
                record["response_bytes"],
                record["metadata"],
                synthetic=self.synthetic,
                expected_attempt=attempt,
                attempts=3,
            )
            references.append(record["reference"])
            if retry:
                if index == len(self.records) - 1:
                    raise CanonicalError("component content replay ends before MCP retry success")
                continue
            if index != len(self.records) - 1:
                raise CanonicalError("component content has attempts after terminal MCP success")
            return response, references
        raise CanonicalError("component content replay requires a successful MCP response")


class _ReplayRPC:
    def __init__(self, records: list[dict[str, Any]], synthetic: bool):
        self.records = records
        self.synthetic = synthetic
        self.index = 0

    def call(self, url: str, method: str, params: list[Any]) -> tuple[Any, list[dict[str, Any]]]:
        references = []
        for attempt in range(1, 4):
            if self.index >= len(self.records):
                raise CanonicalError("component content replay has insufficient RPC evidence")
            record = self.records[self.index]
            self.index += 1
            request = record["request"]
            body = request["body"]
            if request["url"] != url or body["method"] != method or body["params"] != params:
                raise CanonicalError("component content does not match raw RPC request")
            result, retry = validate_rpc_attempt(
                record["response_bytes"],
                record["metadata"],
                synthetic=self.synthetic,
                expected_attempt=attempt,
                attempts=3,
            )
            references.append(record["reference"])
            if retry:
                continue
            return result, references
        raise CanonicalError("component content replay requires terminal RPC success")


def _replay_component(
    component: dict[str, Any],
    records: list[dict[str, Any]],
    *,
    expected_origin_filter: dict[str, Any] | None = None,
    expected_callback_proxy: str | None = None,
) -> None:
    """Recompute successful outputs from authenticated raw request/response bytes."""
    kind = component["kind"]
    data = component["data"]
    synthetic = component["mode"] == "synthetic"
    mcp = _ReplayMCP(records, synthetic)
    rpc = _ReplayRPC(records, synthetic)
    monitor = Monitor(mcp, rpc, mode=component["mode"])
    if kind == "network":
        required = {
            lane["chain_id"]: expected_callback_proxy or lane["expected_callback_proxy"]
            for lane in data["required_lanes"]
        }
        replayed = monitor.network(required)
    elif kind == "subscriptions":
        arguments = records[0]["request"]["arguments"]
        replayed = monitor.subscriptions(
            arguments["rc"], deployer=arguments.get("deployer"),
            expected=expected_origin_filter if expected_origin_filter is not None else data["expected_filter"],
        )
    elif kind == "health":
        replayed = monitor.health(records[0]["request"]["arguments"]["rc"])
    elif kind == "trace-origin":
        arguments = records[0]["request"]["arguments"]
        replayed = monitor.trace_origin(
            arguments["originChainId"], arguments["txHash"], arguments["logIndex"], rc=arguments.get("rc"),
            expected=expected_origin_filter if expected_origin_filter is not None else data["expected_filter"],
        )
    elif kind == "trace-reactive":
        replayed = monitor.trace_reactive(
            records[0]["request"]["arguments"]["txHash"],
            expected=expected_origin_filter if expected_origin_filter is not None else data["expected_filter"],
        )
    elif kind == "decode-callback":
        arguments = records[0]["request"]["arguments"]
        replayed = monitor.decode_callback(
            reactive_tx_hash=arguments.get("reactiveTxHash"),
            payload=arguments.get("payload"),
            destination_chain_id=arguments["destinationChainId"],
            recipient=arguments["recipient"],
            gas_limit=arguments["gasLimit"],
            rc=arguments["rc"],
            function_signature=arguments.get("functionSignature"),
            expected=expected_origin_filter if expected_origin_filter is not None else data["expected_filter"],
        )
    elif kind == "destination":
        replayed = monitor.destination(data["chain_id"], data["rpc_url"], data["transaction_hash"])
        if rpc.index != len(records):
            raise CanonicalError("component content has unreferenced raw RPC responses")
    else:
        raise AssertionError("unknown replay component")
    if dumps(replayed) != dumps(component):
        raise CanonicalError("component content/findings do not match authenticated raw evidence")


def _load_component_from_bundle(
    bundle: _ComponentBundle,
    *,
    expected_origin_chain_id: int | str | None = None,
    expected_origin_contract: str | None = None,
    expected_topic0: str | None = None,
    expected_topic1: str | None = None,
    expected_topic2: str | None = None,
    expected_topic3: str | None = None,
    expected_callback_proxy: str | None = None,
) -> tuple[dict[str, Any], str]:
    raw = bundle.read("result.json", "component result")
    component = validate_component(loads(raw))
    manifest_bytes = bundle.read("manifest.json", "adjacent output manifest")
    manifest = require_object(
        loads(manifest_bytes),
        "output manifest",
        required=("schema_version", "kind", "result_file", "result_sha256", "summary_file", "summary_sha256"),
    )
    if (
        manifest["schema_version"] != 1
        or manifest["kind"] != "reactive-monitor-output-manifest"
        or manifest["result_file"] != "result.json"
        or manifest["summary_file"] != "summary.txt"
    ):
        raise CanonicalError("adjacent output manifest schema is invalid")
    if _sha(manifest["result_sha256"], "manifest result hash") != sha256(raw):
        raise CanonicalError("adjacent output manifest result hash mismatch")
    summary_bytes = bundle.read("summary.txt", "adjacent output summary")
    if _sha(manifest["summary_sha256"], "manifest summary hash") != sha256(summary_bytes):
        raise CanonicalError("adjacent output manifest summary hash mismatch")

    records: list[dict[str, Any]] = []
    rpc_methods: set[str] = set()
    for reference in component["evidence"]:
        record: dict[str, Any] = {"reference": reference}
        for artifact in ("request", "response", "metadata"):
            relative = PurePosixPath(reference[f"{artifact}_file"])
            evidence_bytes = bundle.read_relative(relative, f"evidence {artifact}")
            if sha256(evidence_bytes) != reference[f"{artifact}_sha256"]:
                raise CanonicalError("evidence hash mismatch")
            record[f"{artifact}_bytes"] = evidence_bytes
        record["request"] = loads(record["request_bytes"])
        record["metadata"] = loads(record["metadata_bytes"])
        if not isinstance(record["metadata"], dict):
            raise CanonicalError("evidence metadata must be an object")
        expected_synthetic = component["mode"] == "synthetic"
        if component["kind"] == "destination":
            validate_rpc_metadata(record["metadata"], synthetic=expected_synthetic)
        else:
            validate_mcp_metadata(record["metadata"], synthetic=expected_synthetic)
        if component["kind"] == "destination":
            request = require_object(record["request"], "RPC evidence request", required=("url", "body"))
            request["url"] = validate_https_url(request["url"])
            body = require_object(
                request["body"], "RPC evidence body", required=("jsonrpc", "id", "method", "params")
            )
            if body["jsonrpc"] != "2.0" or body["id"] != 1:
                raise CanonicalError("RPC evidence request envelope is invalid")
            if body["method"] not in {
                "eth_chainId", "eth_getTransactionReceipt", "eth_getBlockByNumber", "eth_blockNumber",
            }:
                raise CanonicalError("RPC evidence method is not allowed")
            require_list(body["params"], "RPC evidence params", maximum=20)
            rpc_methods.add(body["method"])
        else:
            request = require_object(
                record["request"],
                "MCP evidence request",
                required=("endpoint", "tool", "arguments", "invocation"),
            )
            validate_https_url(request["endpoint"])
            if request["tool"] != _EXPECTED_TOOL[component["kind"]]:
                raise CanonicalError("component evidence tool/kind mismatch")
            if not isinstance(request["arguments"], dict) or not isinstance(request["invocation"], str):
                raise CanonicalError("MCP evidence request arguments/invocation are invalid")
        records.append(record)
    if component["verdict"] in {"OK", "WARN"}:
        if component["kind"] == "destination" and not {
            "eth_chainId", "eth_getTransactionReceipt", "eth_getBlockByNumber",
        } <= rpc_methods:
            raise CanonicalError("successful destination content lacks required raw RPC evidence")
        expected_origin_filter = None
        origin_values = {
            "origin_chain_id": expected_origin_chain_id,
            "origin_contract": expected_origin_contract,
            **{f"topic{index}": topic for index, topic in enumerate((
                expected_topic0, expected_topic1, expected_topic2, expected_topic3,
            ))},
        }
        if all(value is not None for value in origin_values.values()):
            expected_origin_filter = normalize_expected_filter(origin_values)
        _replay_component(
            component,
            records,
            expected_origin_filter=expected_origin_filter,
            expected_callback_proxy=expected_callback_proxy,
        )
    return component, sha256(raw)


def load_component(
    path: str | Path,
    *,
    expected_origin_chain_id: int | str | None = None,
    expected_origin_contract: str | None = None,
    expected_topic0: str | None = None,
    expected_topic1: str | None = None,
    expected_topic2: str | None = None,
    expected_topic3: str | None = None,
    expected_callback_proxy: str | None = None,
) -> tuple[dict[str, Any], str]:
    # abspath normalizes dot segments without resolving (and hiding) symlinks.
    source = Path(os.path.abspath(os.fspath(path)))
    if source.name != "result.json":
        raise CanonicalError("component input must be an unsymlinked result.json")
    bundle = _ComponentBundle(source)
    try:
        return _load_component_from_bundle(
            bundle,
            expected_origin_chain_id=expected_origin_chain_id,
            expected_origin_contract=expected_origin_contract,
            expected_topic0=expected_topic0,
            expected_topic1=expected_topic1,
            expected_topic2=expected_topic2,
            expected_topic3=expected_topic3,
            expected_callback_proxy=expected_callback_proxy,
        )
    finally:
        bundle.close()


def _status(findings: list[dict[str, str]], codes: set[str]) -> str:
    selected = [item["verdict"] for item in findings if item["code"] in codes]
    return max(selected, key=_RANK.__getitem__, default="OK")


def _research(identifier: str, status: str, message: str, **extra: Any) -> dict[str, Any]:
    return {"id": identifier, "status": status, "message": message, **extra}


def build_report(
    components: list[dict[str, Any]],
    source_hashes: list[str],
    *,
    max_callback_delay_blocks: int = 100,
    max_callback_delay_seconds: int | str | None = None,
    expected_callback_recipient: str | None = None,
    expected_request_key: str | None = None,
    expected_origin_chain_id: int | str | None = None,
    expected_origin_contract: str | None = None,
    expected_topic0: str | None = None,
    expected_topic1: str | None = None,
    expected_topic2: str | None = None,
    expected_topic3: str | None = None,
    expected_callback_proxy: str | None = None,
) -> dict[str, Any]:
    components = require_list(components, "report components", maximum=100)
    source_hashes = require_list(source_hashes, "report source hashes", maximum=100)
    if len(components) != len(source_hashes):
        raise CanonicalError("each report component requires exactly one source hash")
    max_callback_delay_blocks = parse_chain_int(
        max_callback_delay_blocks, "maximum callback delay", minimum=0, maximum=MAX_SAFE_CHAIN_ID
    )
    if max_callback_delay_seconds is not None:
        max_callback_delay_seconds = parse_chain_int(
            max_callback_delay_seconds, "maximum callback delay seconds",
            minimum=0, maximum=MAX_SAFE_CHAIN_ID,
        )
    if expected_callback_recipient is not None:
        expected_callback_recipient = validate_address(expected_callback_recipient, "expected callback recipient")
    if expected_request_key is not None:
        expected_request_key = validate_request_key(expected_request_key)
    if expected_origin_chain_id is not None:
        expected_origin_chain_id = parse_chain_int(
            expected_origin_chain_id, "expected origin chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID,
        )
    if expected_origin_contract is not None:
        expected_origin_contract = validate_address(expected_origin_contract, "expected origin contract")
    if expected_topic0 is not None:
        expected_topic0 = validate_hash32(expected_topic0, "expected topic0")
    for topic in (expected_topic1, expected_topic2, expected_topic3):
        if topic is not None and topic != "any":
            validate_hash32(topic, "expected indexed topic")
    normalized_origin_policy = None
    if all(value is not None for value in (
        expected_origin_chain_id, expected_origin_contract,
        expected_topic0, expected_topic1, expected_topic2, expected_topic3,
    )):
        normalized_origin_policy = normalize_expected_filter({
            "origin_chain_id": expected_origin_chain_id,
            "origin_contract": expected_origin_contract,
            "topic0": expected_topic0,
            "topic1": expected_topic1,
            "topic2": expected_topic2,
            "topic3": expected_topic3,
        })
        expected_origin_chain_id = normalized_origin_policy["origin_chain_id"]
        expected_origin_contract = normalized_origin_policy["origin_contract"]
        expected_topic0 = normalized_origin_policy["topic0"]
        expected_topic1 = normalized_origin_policy["topic1"]
        expected_topic2 = normalized_origin_policy["topic2"]
        expected_topic3 = normalized_origin_policy["topic3"]
    if expected_callback_proxy is not None:
        expected_callback_proxy = validate_address(expected_callback_proxy, "expected callback proxy")
    for value in components:
        validate_component(value)
    for value in source_hashes:
        _sha(value, "component source hash")

    findings: list[dict[str, str]] = []
    if any(value["mode"] == "live" for value in components):
        findings.append(finding(
            "LIVE_PROVENANCE_UNAVAILABLE", "UNAVAILABLE",
            "offline replay is internal-consistency evidence only; trusted live collection and deployment authentication are unavailable",
        ))
    if components and normalized_origin_policy is None:
        findings.append(finding(
            "ORIGIN_FILTER_EXPECTATION_MISSING", "UNAVAILABLE",
            "reviewed origin chain, contract, and exactly four topic policy fields are required",
        ))
    if components and expected_callback_proxy is None:
        findings.append(finding(
            "CALLBACK_PROXY_EXPECTATION_MISSING", "UNAVAILABLE",
            "reviewed destination callback proxy policy is required",
        ))
    by_kind: dict[str, list[dict[str, Any]]] = {kind: [] for kind in _COMPONENT_KINDS}
    for value in components:
        by_kind[value["kind"]].append(value)
    for kind, values in by_kind.items():
        if len(values) > 1:
            findings.append(finding("DUPLICATE_COMPONENT_INPUT", "WARN", f"multiple {kind} inputs were supplied; relations use the first"))

    origin_policy_complete = normalized_origin_policy is not None
    origin_policy_mismatch = False
    if origin_policy_complete and by_kind["subscriptions"]:
        subscription_data = by_kind["subscriptions"][0]["data"]
        expected_filter = subscription_data.get("expected_filter")
        if expected_filter != normalized_origin_policy:
            origin_policy_mismatch = True
        active_matches = [
            record for record in subscription_data.get("subscriptions", [])
            if record.get("active") is True
            and record.get("origin_chain_id") == expected_origin_chain_id
            and record.get("origin_contract") == expected_origin_contract
            and record.get("topics") == expected_topics(normalized_origin_policy)
        ]
        if not active_matches:
            origin_policy_mismatch = True
    if (
        origin_policy_complete
        and by_kind["trace-origin"]
        and by_kind["trace-origin"][0]["data"].get("origin_chain_id") != expected_origin_chain_id
    ):
        origin_policy_mismatch = True
    if origin_policy_mismatch:
        findings.append(finding(
            "ORIGIN_FILTER_POLICY_MISMATCH", "FAIL",
            "origin chain, contract, four topics, or active subscription differs from reviewed policy",
        ))

    if normalized_origin_policy is not None:
        for kind in ("trace-origin", "trace-reactive", "decode-callback"):
            for value in by_kind[kind]:
                data = value["data"]
                if set(data) != _FULL_DATA[kind]:
                    continue
                if data["expected_filter"] != normalized_origin_policy:
                    findings.append(finding(
                        "ORIGIN_FILTER_POLICY_MISMATCH", "FAIL",
                        f"{kind} event policy differs from the complete reviewed filter",
                    ))
                event = data["origin"] if kind == "trace-reactive" else data["origin_event"]
                event = event or {}
                policy_finding = event_policy_finding(
                    normalized_origin_policy, event.get("chain_id"), event.get("contract"), event.get("topics"),
                )
                if policy_finding is not None:
                    findings.append(policy_finding)

    if expected_callback_proxy is not None and by_kind["network"]:
        destination_chain = (
            by_kind["destination"][0]["data"].get("chain_id") if by_kind["destination"] else None
        )
        required_lanes = by_kind["network"][0]["data"].get("required_lanes", [])
        matching_lanes = [
            lane for lane in required_lanes
            if lane.get("expected_callback_proxy") == expected_callback_proxy
            and lane.get("callback_proxy") == expected_callback_proxy
            and (destination_chain is None or lane.get("chain_id") == destination_chain)
        ]
        if not matching_lanes:
            findings.append(finding(
                "DESTINATION_LANE_POLICY_MISMATCH", "FAIL",
                "validated destination lane/proxy differs from reviewed callback-proxy policy",
            ))

    if not by_kind["subscriptions"] and not by_kind["health"]:
        findings.append(finding("RC_NOT_CONFIGURED", "UNAVAILABLE", "no deployed RC address/health evidence is configured"))
    else:
        for kind in ("network", "subscriptions", "health"):
            if not by_kind[kind]:
                findings.append(finding("COMPONENT_MISSING", "UNAVAILABLE", f"required {kind} component is missing"))
    if components and not by_kind["decode-callback"]:
        findings.append(finding("COMPONENT_MISSING", "UNAVAILABLE", "required decode-callback component is missing"))

    rc_observations: list[tuple[str, str]] = []
    for kind in ("subscriptions", "health", "decode-callback"):
        if by_kind[kind] and by_kind[kind][0]["data"].get("rc") is not None:
            rc_observations.append((kind, by_kind[kind][0]["data"]["rc"]))
    if by_kind["trace-origin"] and by_kind["trace-origin"][0]["data"].get("rc") is not None:
        rc_observations.append(("trace-origin", by_kind["trace-origin"][0]["data"]["rc"]))
    for trace_kind in ("trace-origin", "trace-reactive"):
        if by_kind[trace_kind] and set(by_kind[trace_kind][0]["data"]) == _FULL_DATA[trace_kind]:
            for callback in by_kind[trace_kind][0]["data"]["callbacks"]:
                if callback["sender"] is not None:
                    rc_observations.append((f"{trace_kind} callback", callback["sender"]))
    rc_values = {value for _label, value in rc_observations}
    if len(rc_values) > 1:
        findings.append(finding("RC_IDENTITY_MISMATCH", "FAIL", "RC identity differs across subscriptions, health, origin, decode, or callback evidence"))
    expected_rc = next(
        (value for label, value in rc_observations if not label.endswith("callback")),
        None,
    )

    origin = by_kind["trace-origin"][0] if by_kind["trace-origin"] else None
    reactive = by_kind["trace-reactive"][0] if by_kind["trace-reactive"] else None
    destination = by_kind["destination"][0] if by_kind["destination"] else None
    decode = by_kind["decode-callback"][0] if by_kind["decode-callback"] else None
    relation_present = origin is not None and reactive is not None and destination is not None
    relation_ready = relation_present and all(
        set(value["data"]) == _FULL_DATA[value["kind"]] for value in (origin, reactive, destination)
    )
    unique_callbacks: list[dict[str, Any]] = []
    delay_blocks: int | None = None
    delay_seconds: int | None = None

    if not relation_present:
        findings.append(finding("EVENT_RELATION_INPUT_MISSING", "UNAVAILABLE", "origin, Reactive and destination evidence are required for event relations"))
    elif not relation_ready:
        findings.append(finding("EVENT_RELATION_INPUT_UNAVAILABLE", "UNAVAILABLE", "partial trace or destination evidence cannot support event relations"))
    else:
        origin_data = origin["data"]
        reactive_data = reactive["data"]
        destination_data = destination["data"]
        reactive_origin = reactive_data["origin"]
        findings.extend(source_evidence_findings(
            origin_data["source_evidence"], origin_data["transaction_hash"], origin_data["log_index"],
            origin_data["source_block_hash"], origin_data["origin_event"],
        ))
        source = origin_data["source_evidence"]
        if source is not None:
            if origin_data["source_block_number"] is None:
                findings.append(finding("SOURCE_BLOCK_NUMBER_UNAVAILABLE", "UNAVAILABLE", "source block number is required"))
            elif origin_data["source_block_number"] != source["block"]["number"]:
                findings.append(finding("SOURCE_BLOCK_MISMATCH", "FAIL", "origin trace number differs from authenticated canonical block"))
            if origin_data["source_timestamp"] is not None and origin_data["source_timestamp"] != source["block"]["timestamp"]:
                findings.append(finding("SOURCE_TIMESTAMP_MISMATCH", "FAIL", "origin timestamp differs from authenticated canonical block"))
        if origin_data["source_block_hash"] is None or reactive_origin is None or reactive_origin["block_hash"] is None:
            findings.append(finding("ORIGIN_BLOCK_HASH_UNAVAILABLE", "UNAVAILABLE", "both traces require authenticated source block hashes"))
        if reactive_origin is None:
            findings.append(finding("ORIGIN_IDENTITY_UNKNOWN", "UNAVAILABLE", "Reactive trace lacks origin identity"))
        else:
            expected_identity = (
                origin_data["origin_chain_id"], origin_data["transaction_hash"], origin_data["log_index"]
            )
            observed_identity = (
                reactive_origin["chain_id"], reactive_origin["transaction_hash"], reactive_origin["log_index"]
            )
            if expected_identity != observed_identity:
                findings.append(finding("ORIGIN_REACTIVE_IDENTITY_MISMATCH", "FAIL", "origin transaction/log identity differs between traces"))
            findings.extend(source_evidence_findings(
                reactive_origin["source_evidence"], reactive_origin["transaction_hash"], reactive_origin["log_index"],
                reactive_origin["block_hash"], reactive_origin,
            ))
            if source is not None and reactive_origin["source_evidence"] is not None:
                if source["block"] != reactive_origin["source_evidence"]["block"]:
                    findings.append(finding("SOURCE_BLOCK_MISMATCH", "FAIL", "source canonical block differs between traces"))
            if (
                origin_data["source_block_hash"] is not None
                and reactive_origin["block_hash"] is not None
                and origin_data["source_block_hash"] != reactive_origin["block_hash"]
            ):
                findings.append(finding("ORIGIN_BLOCK_MISMATCH", "FAIL", "origin source block hash differs between traces"))
        if reactive_data["reactive_transaction_hash"] not in origin_data["reactive_transaction_hashes"]:
            findings.append(finding("REACTIVE_TRANSACTION_MISMATCH", "FAIL", "Reactive transaction is not linked to the origin trace"))
        if reactive_data["react_succeeded"] is False:
            findings.append(finding("REACTIVE_EXECUTION_FAILED", "FAIL", "Reactive react execution failed"))
        if origin_data["source_finalized"] is False:
            findings.append(finding("ORIGIN_NOT_FINAL", "FAIL", "origin event is not final under the supplied evidence"))
        elif origin_data["source_finalized"] is None:
            findings.append(finding("ORIGIN_FINALITY_DIAGNOSTIC_ONLY", "UNAVAILABLE", "origin finality is not established"))

        seen = set()
        for callback in [*origin_data["callbacks"], *reactive_data["callbacks"]]:
            identity = dumps(callback)
            if identity not in seen:
                seen.add(identity)
                unique_callbacks.append(callback)
        if not unique_callbacks:
            findings.append(finding("CALLBACK_NOT_RECORDED", "UNAVAILABLE", "no callback delivery is recorded; failure is not inferred"))
        if len(unique_callbacks) > 1:
            findings.append(finding("DUPLICATE_CALLBACK_DELIVERY", "WARN", "multiple distinct callback deliveries require idempotent destination handling"))

        if unique_callbacks and expected_rc is None:
            findings.append(finding("RC_IDENTITY_UNAVAILABLE", "UNAVAILABLE", "no independent expected RC is available for callback sender authentication"))
        if unique_callbacks and expected_callback_recipient is None:
            findings.append(finding("CALLBACK_RECIPIENT_EXPECTATION_MISSING", "UNAVAILABLE", "reviewed expected callback recipient was not supplied"))
        if unique_callbacks and expected_request_key is None:
            findings.append(finding("CALLBACK_REQUEST_KEY_EXPECTATION_MISSING", "UNAVAILABLE", "reviewed expected callback request key was not supplied"))
        expected_proxy = expected_callback_proxy
        for callback in unique_callbacks:
            if callback["sender"] is None:
                findings.append(finding("CALLBACK_SENDER_UNKNOWN", "UNAVAILABLE", "callback sender identity is unavailable"))
            elif expected_rc is not None and callback["sender"] != expected_rc:
                findings.append(finding("CALLBACK_SENDER_MISMATCH", "FAIL", "callback sender is not the configured RC"))
            if callback["recipient"] is None:
                findings.append(finding("CALLBACK_RECIPIENT_UNKNOWN", "UNAVAILABLE", "callback recipient identity is unavailable"))
            elif expected_callback_recipient is not None and callback["recipient"] != expected_callback_recipient:
                findings.append(finding("CALLBACK_RECIPIENT_MISMATCH", "FAIL", "callback recipient differs from the reviewed destination recipient"))
            if callback["request_key"] is None:
                findings.append(finding("CALLBACK_REQUEST_KEY_UNKNOWN", "UNAVAILABLE", "callback request-key identity is unavailable"))
            elif expected_request_key is not None and callback["request_key"] != expected_request_key:
                findings.append(finding("CALLBACK_REQUEST_KEY_MISMATCH", "FAIL", "callback request key differs from the reviewed request-key rule"))
            if callback["proxy"] is None:
                findings.append(finding("CALLBACK_PROXY_UNKNOWN", "UNAVAILABLE", "callback proxy identity is unavailable"))
            elif expected_proxy is not None and callback["proxy"] != expected_proxy:
                findings.append(finding("CALLBACK_PROXY_MISMATCH", "FAIL", "callback proxy differs from the validated network lane"))
            if callback["destination_chain_id"] != destination_data["chain_id"]:
                findings.append(finding("CALLBACK_DOMAIN_MISMATCH", "FAIL", "callback and independent destination chain domains differ"))
        if decode is not None and set(decode["data"]) == _FULL_DATA["decode-callback"]:
            decode_data = decode["data"]
            if decode_data["reactive_transaction_hash"] is None:
                findings.append(finding("DECODE_REACTIVE_TX_UNKNOWN", "UNAVAILABLE", "post-deployment decode evidence is not bound to a Reactive transaction"))
            elif decode_data["reactive_transaction_hash"] != reactive_data["reactive_transaction_hash"]:
                findings.append(finding("DECODE_REACTIVE_TX_MISMATCH", "FAIL", "decode evidence is not bound to the traced Reactive transaction"))
            if decode_data["destination_chain_id"] != destination_data["chain_id"]:
                findings.append(finding("DECODE_DESTINATION_MISMATCH", "FAIL", "decode evidence destination differs from the independent receipt"))
            if expected_callback_recipient is not None and decode_data["recipient"] != expected_callback_recipient:
                findings.append(finding("DECODE_RECIPIENT_MISMATCH", "FAIL", "decode evidence recipient differs from the reviewed recipient"))
            if decode_data["function_signature"] != KEEPER_FUNCTION_SIGNATURE:
                findings.append(finding("DECODE_FUNCTION_SIGNATURE_MISMATCH", "FAIL", "decode evidence function signature differs from the keeper policy"))
        if unique_callbacks and not any(
            callback["transaction_hash"] == destination_data["transaction_hash"] for callback in unique_callbacks
        ):
            findings.append(finding("DESTINATION_CALLBACK_TX_MISMATCH", "FAIL", "independent destination receipt is not linked to a recorded callback"))
        if destination_data["receipt_status"] == 0:
            findings.append(finding("DESTINATION_REVERTED", "FAIL", "independent destination receipt reverted"))
        if destination_data["finalized"] is not True:
            findings.append(finding("DESTINATION_FINALITY_NOT_PROVEN", "WARN", "independent destination finality is not proven"))

        source_number = origin_data["source_block_number"]
        destination_number = destination_data["block_number"]
        if origin_data["origin_chain_id"] != destination_data["chain_id"]:
            source_timestamp = origin_data["source_timestamp"]
            destination_timestamp = destination_data["block_timestamp"]
            if max_callback_delay_seconds is None:
                findings.append(finding(
                    "CALLBACK_DELAY_POLICY_MISSING", "UNAVAILABLE",
                    "cross-chain callback acceptance requires an explicit reviewed --max-callback-delay-seconds policy",
                ))
            elif source_timestamp is None or destination_timestamp is None:
                findings.append(finding(
                    "CALLBACK_DELAY_UNKNOWN", "UNAVAILABLE",
                    "cross-chain callback delay requires authenticated origin and destination block timestamps",
                ))
            else:
                delay_seconds = destination_timestamp - source_timestamp
                if delay_seconds < 0:
                    findings.append(finding(
                        "DESTINATION_PREDATES_ORIGIN", "FAIL",
                        "destination receipt timestamp predates the origin event timestamp",
                    ))
                elif delay_seconds > max_callback_delay_seconds:
                    findings.append(finding(
                        "CALLBACK_DELAY_EXCEEDS_POLICY", "WARN",
                        "cross-chain callback delay exceeds the configured second-delay policy",
                    ))
        elif source_number is not None and destination_number is not None:
            delay_blocks = destination_number - source_number
            if delay_blocks < 0:
                findings.append(finding("DESTINATION_PREDATES_ORIGIN", "FAIL", "destination receipt predates the origin event on the same chain"))
            elif delay_blocks > max_callback_delay_blocks:
                findings.append(finding("CALLBACK_DELAY_EXCEEDS_POLICY", "WARN", "same-chain callback delay exceeds the configured block-delay policy"))
        else:
            findings.append(finding("CALLBACK_DELAY_UNKNOWN", "UNAVAILABLE", "same-chain callback delay cannot be computed without both block numbers"))
        if (
            origin_data["origin_chain_id"] == destination_data["chain_id"]
            and origin_data["transaction_hash"] == destination_data["transaction_hash"]
        ):
            findings.append(finding("CALLBACK_ATOMICITY_CONTRADICTION", "FAIL", "origin and callback cannot be the same transaction in this relation"))

    if not components:
        mode = "not-configured"
    elif all(value["mode"] == "synthetic" for value in components):
        mode = "synthetic"
    else:
        mode = "offline-internal-consistency"
    component_verdicts = [
        max((item["verdict"] for item in value["findings"]), key=_RANK.__getitem__, default="OK")
        for value in components
    ]
    finding_verdicts = [value["verdict"] for value in findings]
    verdict = max([*component_verdicts, *finding_verdicts], key=_RANK.__getitem__, default="OK")

    xchain_codes = {
        "EVENT_RELATION_INPUT_MISSING", "EVENT_RELATION_INPUT_UNAVAILABLE", "ORIGIN_IDENTITY_UNKNOWN", "ORIGIN_REACTIVE_IDENTITY_MISMATCH",
        "ORIGIN_BLOCK_MISMATCH", "REACTIVE_TRANSACTION_MISMATCH", "REACTIVE_EXECUTION_FAILED",
        "ORIGIN_BLOCK_HASH_UNAVAILABLE", "ORIGIN_EVENT_FILTER_MISMATCH", "ORIGIN_EVENT_FILTER_UNAVAILABLE",
        "ORIGIN_NOT_FINAL", "ORIGIN_FINALITY_DIAGNOSTIC_ONLY", "CALLBACK_NOT_RECORDED",
        "DESTINATION_CALLBACK_TX_MISMATCH", "DESTINATION_REVERTED", "DESTINATION_PREDATES_ORIGIN",
        "DECODE_REACTIVE_TX_UNKNOWN", "DECODE_REACTIVE_TX_MISMATCH", "DECODE_DESTINATION_MISMATCH",
    }
    conditional_codes = {
        "EVENT_RELATION_INPUT_MISSING", "EVENT_RELATION_INPUT_UNAVAILABLE", "CALLBACK_NOT_RECORDED", "DUPLICATE_CALLBACK_DELIVERY",
        "CALLBACK_DELAY_EXCEEDS_POLICY", "CALLBACK_DELAY_UNKNOWN", "CALLBACK_DELAY_POLICY_MISSING", "CALLBACK_ATOMICITY_CONTRADICTION",
        "DESTINATION_CALLBACK_TX_MISMATCH", "DESTINATION_REVERTED", "DESTINATION_FINALITY_NOT_PROVEN",
    }
    xir_codes = {
        "EVENT_RELATION_INPUT_MISSING", "EVENT_RELATION_INPUT_UNAVAILABLE", "COMPONENT_MISSING", "CALLBACK_NOT_RECORDED", "CALLBACK_SENDER_UNKNOWN",
        "CALLBACK_SENDER_MISMATCH", "CALLBACK_PROXY_UNKNOWN", "CALLBACK_PROXY_MISMATCH",
        "CALLBACK_DOMAIN_MISMATCH", "DESTINATION_CALLBACK_TX_MISMATCH", "RC_IDENTITY_MISMATCH",
        "RC_IDENTITY_UNAVAILABLE", "CALLBACK_RECIPIENT_UNKNOWN", "CALLBACK_RECIPIENT_MISMATCH",
        "CALLBACK_RECIPIENT_EXPECTATION_MISSING", "CALLBACK_REQUEST_KEY_UNKNOWN",
        "CALLBACK_REQUEST_KEY_MISMATCH", "CALLBACK_REQUEST_KEY_EXPECTATION_MISSING",
        "ORIGIN_FILTER_EXPECTATION_MISSING", "CALLBACK_PROXY_EXPECTATION_MISSING",
        "ORIGIN_FILTER_POLICY_MISMATCH", "DESTINATION_LANE_POLICY_MISMATCH",
        "ORIGIN_EVENT_FILTER_MISMATCH", "ORIGIN_EVENT_FILTER_UNAVAILABLE", "ORIGIN_BLOCK_HASH_UNAVAILABLE",
        "DECODE_REACTIVE_TX_UNKNOWN", "DECODE_REACTIVE_TX_MISMATCH", "DECODE_DESTINATION_MISMATCH",
        "DECODE_RECIPIENT_MISMATCH", "DECODE_FUNCTION_SIGNATURE_MISMATCH",
    }
    research = [
        # Source evidence is diagnostic replay evidence, never live provenance.
        _research("xchainwatcher-event-relation", _status(findings, xchain_codes | {item["code"] for item in findings if item["code"].startswith("SOURCE_")}), "decoded origin/Reactive/destination records are related by explicit detection rules"),
        _research("conditional-callback-atomicity", _status(findings, conditional_codes), "callback execution is separate and non-atomic; delay and duplicate delivery remain observable", delay_blocks=delay_blocks, delay_seconds=delay_seconds),
        _research("xir-domain-delivery-identity", _status(findings, xir_codes), "chain, RC sender, proxy and delivery identities are bound across protocol boundaries"),
        _research("bridge-accounting-conservation", "NOT_APPLICABLE", "no bridge or token-flow accounting inputs exist in this read-only monitor"),
        _research("value-transfer-conservation", "NOT_APPLICABLE", "no value-transfer amounts are observed or invented"),
    ]
    report = {
        "schema_version": 1,
        "kind": "reactive-monitor-report",
        "mode": mode,
        "verdict": verdict,
        "summary": f"REPORT {verdict}: {len(components)} component(s), {len(findings)} relation/configuration finding(s)",
        "findings": findings,
        "components": [
            {
                "kind": value["kind"],
                "mode": value["mode"],
                "verdict": value["verdict"],
                "input_sha256": source_hash,
                "findings": value["findings"],
                "evidence": value["evidence"],
            }
            for value, source_hash in zip(components, source_hashes)
        ],
        "research_checks": research,
        "source_hashes": source_hashes,
        "policy": {
            "live_acceptance": "UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION",
            "max_callback_delay_blocks": max_callback_delay_blocks,
            "max_callback_delay_seconds": max_callback_delay_seconds,
            "expected_callback_recipient": expected_callback_recipient,
            "expected_request_key": expected_request_key,
            "expected_origin_chain_id": expected_origin_chain_id,
            "expected_origin_contract": expected_origin_contract,
            "expected_topic0": expected_topic0,
            "expected_topic1": expected_topic1,
            "expected_topic2": expected_topic2,
            "expected_topic3": expected_topic3,
            "expected_topics": None if normalized_origin_policy is None else expected_topics(normalized_origin_policy),
            "expected_callback_proxy": expected_callback_proxy,
            "expected_function_signature": KEEPER_FUNCTION_SIGNATURE,
        },
    }
    dumps(report)
    return report


def human_summary(result: dict[str, Any]) -> str:
    if result.get("kind") != "reactive-monitor-report":
        lines = [f"{result['kind'].upper()}: {result['verdict']}", f"mode: {result['mode']}"]
        lines.extend(f"- {item['code']}: {item['message']}" for item in result["findings"])
        lines.append(f"evidence records: {len(result['evidence'])}")
        return "\n".join(lines) + "\n"
    lines = [
        f"REACTIVE MONITOR REPORT: {result['verdict']}",
        f"mode: {result['mode']}",
        "components:",
    ]
    lines.extend(
        f"- {item['kind']}: {item['verdict']} sha256={item['input_sha256']}"
        for item in result["components"]
    )
    lines.append("findings:")
    lines.extend(f"- {item['code']}: {item['message']}" for item in result["findings"])
    lines.append("research checks:")
    lines.extend(f"- {item['id']}: {item['status']} - {item['message']}" for item in result["research_checks"])
    lines.append("MCP diagnostic evidence is not independent RPC proof; destination JSON-RPC supplies independent receipt/finality evidence.")
    if result["mode"] in {"synthetic", "offline-internal-consistency", "not-configured"}:
        lines.append("No live deployment is authenticated by synthetic, offline internal-consistency, or not-configured evidence.")
    return "\n".join(lines) + "\n"
