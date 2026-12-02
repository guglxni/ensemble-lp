"""Fail-closed Ethereum JSON-RPC validation with injectable offline transports."""
from __future__ import annotations

import hashlib
import ipaddress
import json
import socket
from typing import Any, Callable
from urllib import request as urlrequest
from urllib.parse import urlsplit

from eth_abi import decode as abi_decode, encode as abi_encode
from eth_utils import keccak

from .manifest import ManifestError, parse_hex, parse_json


RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
CHAIN_ID = 11155111


class RpcError(ValueError):
    """An endpoint, RPC response, receipt, or finality invariant failed."""


def _default_resolver(host: str) -> list[str]:
    rows = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    return [row[4][0] for row in rows]


def validate_rpc_url(
    value: Any,
    *,
    expected: str = RPC_URL,
    source: str = "override",
    resolver: Callable[[str], list[str]] | None = None,
) -> str:
    """Return the canonical public endpoint or reject without echoing input."""
    try:
        if source not in ("manifest", "override") or expected != RPC_URL:
            raise ValueError("source/expected")
        if not isinstance(value, str) or not value or value != value.strip():
            raise ValueError("shape")
        if any(ord(char) < 0x21 or ord(char) == 0x7F for char in value):
            raise ValueError("control")
        if "%" in value:
            raise ValueError("percent")
        parts = urlsplit(value)
        if parts.scheme != "https" or parts.username is not None or parts.password is not None:
            raise ValueError("scheme/userinfo")
        if parts.query or parts.fragment or parts.hostname != "ethereum-sepolia-rpc.publicnode.com":
            raise ValueError("host/query/fragment")
        if parts.port not in (None, 443) or parts.path not in ("", "/"):
            raise ValueError("port/path")
        # Exactly one optional trailing slash is normalized for the single
        # declared comparison against the canonical manifest value.
        normalized = value[:-1] if value.endswith("/") else value
        if normalized != expected:
            raise ValueError("override mismatch")
        addresses = (resolver or _default_resolver)(parts.hostname)
        if not addresses:
            raise ValueError("DNS unavailable")
        for address in addresses:
            if not ipaddress.ip_address(address).is_global:
                raise ValueError("non-global DNS")
        return RPC_URL
    except Exception as exc:
        raise RpcError("RPC_URL_REJECTED:" + source) from None


def parse_quantity(value: Any) -> int:
    if not isinstance(value, str) or not value.startswith("0x"):
        raise RpcError("invalid JSON-RPC quantity")
    body = value[2:]
    if not body or body != body.lower() or not all(char in "0123456789abcdef" for char in body):
        raise RpcError("invalid JSON-RPC quantity")
    if len(body) > 1 and body.startswith("0"):
        raise RpcError("noncanonical JSON-RPC quantity")
    return int(body, 16)


def quantity(value: int) -> str:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise RpcError("invalid quantity input")
    return hex(value)


def parse_data(value: Any, *, size: int | None = None) -> bytes:
    try:
        raw = parse_hex(value)
    except ManifestError as exc:
        raise RpcError("invalid JSON-RPC data") from exc
    if size is not None and len(raw) != size:
        raise RpcError("JSON-RPC data length mismatch")
    return raw


def _http_transport(endpoint: str, payload: dict, timeout: float) -> bytes:
    req = urlrequest.Request(
        endpoint,
        data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlrequest.urlopen(req, timeout=timeout) as response:
            if response.status != 200:
                raise RpcError("RPC HTTP status")
            return response.read(2 * 1024 * 1024 + 1)
    except RpcError:
        raise
    except Exception as exc:
        raise RpcError("RPC transport failed") from exc


class JsonRpcClient:
    def __init__(
        self,
        endpoint: str,
        *,
        transport: Callable[[dict], bytes | str | dict] | None = None,
        resolver: Callable[[str], list[str]] | None = None,
        timeout: float = 20.0,
    ):
        self.endpoint = validate_rpc_url(endpoint, expected=RPC_URL, source="override", resolver=resolver)
        self.transport = transport
        self.timeout = timeout
        self._next_id = 1

    def call(self, method: str, params: list[Any]) -> Any:
        if not isinstance(method, str) or not method.startswith("eth_") or not isinstance(params, list):
            raise RpcError("invalid RPC request")
        request_id = self._next_id
        self._next_id += 1
        payload = {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}
        if self.transport is None:
            raw = _http_transport(self.endpoint, payload, self.timeout)
        else:
            raw = self.transport(payload)
        if isinstance(raw, dict):
            response = raw
        else:
            try:
                response = parse_json(raw)
            except ManifestError as exc:
                raise RpcError("invalid RPC JSON") from exc
        if not isinstance(response, dict) or set(response) - {"jsonrpc", "id", "result", "error"}:
            raise RpcError("RPC response shape")
        if response.get("jsonrpc") != "2.0" or response.get("id") != request_id or isinstance(response.get("id"), bool):
            raise RpcError("RPC response identity")
        if ("result" in response) == ("error" in response):
            raise RpcError("RPC result/error cardinality")
        if "error" in response:
            error = response["error"]
            if not isinstance(error, dict) or set(error) - {"code", "message", "data"}:
                raise RpcError("RPC error shape")
            if isinstance(error.get("code"), bool) or not isinstance(error.get("code"), int) or not isinstance(error.get("message"), str):
                raise RpcError("RPC error fields")
            raise RpcError("RPC method returned an error")
        return response["result"]

    def chain_id(self) -> int:
        value = parse_quantity(self.call("eth_chainId", []))
        if value != CHAIN_ID:
            raise RpcError("unexpected chain ID")
        return value

    def block(self, tag: str | int = "latest") -> dict:
        block_tag = quantity(tag) if isinstance(tag, int) else tag
        if block_tag not in ("latest", "finalized", "safe", "pending", "earliest") and not block_tag.startswith("0x"):
            raise RpcError("invalid block tag")
        return validate_block(self.call("eth_getBlockByNumber", [block_tag, False]))

    def code(self, address: str, block_hash: str | None = None) -> bytes:
        # Pin every code read to the same block hash.  Nodes without EIP-1898
        # support fail closed rather than silently substituting latest state.
        parse_data(address, size=20)
        block: Any = {"blockHash": block_hash} if block_hash is not None else "latest"
        if block_hash is not None:
            parse_data(block_hash, size=32)
        return parse_data(self.call("eth_getCode", [address, block]))

    def balance(self, address: str, block_hash: str) -> int:
        parse_data(address, size=20)
        parse_data(block_hash, size=32)
        return parse_quantity(self.call("eth_getBalance", [address, {"blockHash": block_hash}]))

    def transaction_count(self, address: str, block_hash: str) -> int:
        parse_data(address, size=20)
        parse_data(block_hash, size=32)
        return parse_quantity(self.call("eth_getTransactionCount", [address, {"blockHash": block_hash}]))

    def max_priority_fee(self) -> int:
        return parse_quantity(self.call("eth_maxPriorityFeePerGas", []))

    def transaction(self, transaction_hash: str) -> dict:
        parse_data(transaction_hash, size=32)
        result = self.call("eth_getTransactionByHash", [transaction_hash])
        if not isinstance(result, dict):
            raise RpcError("transaction is unavailable")
        return result

    def receipt(self, transaction_hash: str) -> dict:
        parse_data(transaction_hash, size=32)
        result = self.call("eth_getTransactionReceipt", [transaction_hash])
        if not isinstance(result, dict):
            raise RpcError("transaction receipt is unavailable")
        return result

    def eth_call(self, transaction: dict, block_hash: str) -> bytes:
        parse_data(block_hash, size=32)
        return parse_data(self.call("eth_call", [transaction, {"blockHash": block_hash}]))

    def estimate_gas(self, transaction: dict, block_hash: str) -> int:
        return parse_quantity(self.call("eth_estimateGas", [transaction, {"blockHash": block_hash}]))


def validate_block(value: Any, *, expected_number: int | None = None, expected_hash: str | None = None) -> dict:
    if not isinstance(value, dict):
        raise RpcError("block is unavailable")
    required = ("number", "hash", "timestamp", "gasLimit", "baseFeePerGas")
    if any(key not in value for key in required):
        raise RpcError("block required fields")
    number = parse_quantity(value["number"])
    timestamp = parse_quantity(value["timestamp"])
    gas_limit = parse_quantity(value["gasLimit"])
    base_fee = parse_quantity(value["baseFeePerGas"])
    block_hash = value["hash"]
    parse_data(block_hash, size=32)
    if gas_limit == 0 or (expected_number is not None and number != expected_number):
        raise RpcError("block number/gas limit mismatch")
    if expected_hash is not None and block_hash != expected_hash:
        raise RpcError("block hash mismatch")
    return {
        "number": number,
        "hash": block_hash,
        "timestamp": timestamp,
        "gasLimit": gas_limit,
        "baseFeePerGas": base_fee,
        "raw": value,
    }


def validate_runtime(code: Any, *, expected_sha256: str, expected_keccak256: str) -> dict:
    raw = parse_data(code)
    if not raw:
        raise RpcError("canonical runtime is empty")
    actual_sha = hashlib.sha256(raw).hexdigest()
    actual_keccak = "0x" + keccak(raw).hex()
    if actual_sha != expected_sha256 or actual_keccak != expected_keccak256:
        raise RpcError("canonical runtime hash mismatch")
    return {
        "runtimeBytes": len(raw),
        "runtimeSha256": actual_sha,
        "runtimeKeccak256": actual_keccak,
    }


def decode_abi_strict(types: list[str], data: Any) -> tuple:
    raw = parse_data(data)
    try:
        values = abi_decode(types, raw)
        if abi_encode(types, values) != raw:
            raise RpcError("noncanonical ABI output")
        return values
    except RpcError:
        raise
    except Exception as exc:
        raise RpcError("invalid or trailing ABI output") from exc


def _expected_field(expected: dict, rpc_name: str, python_name: str) -> Any:
    return expected[rpc_name] if rpc_name in expected else expected[python_name]


def _validate_log(log: Any, receipt: dict) -> dict:
    if not isinstance(log, dict):
        raise RpcError("log shape")
    required = ("address", "topics", "data", "blockHash", "blockNumber", "transactionHash", "transactionIndex", "logIndex", "removed")
    if any(key not in log for key in required) or log["removed"] is not False:
        raise RpcError("log fields/removed")
    parse_data(log["address"], size=20)
    if not isinstance(log["topics"], list):
        raise RpcError("log topics")
    for topic in log["topics"]:
        parse_data(topic, size=32)
    parse_data(log["data"])
    if log["blockHash"] != receipt["blockHash"] or parse_quantity(log["blockNumber"]) != parse_quantity(receipt["blockNumber"]):
        raise RpcError("log block identity")
    if log["transactionHash"] != receipt["transactionHash"] or parse_quantity(log["transactionIndex"]) != parse_quantity(receipt["transactionIndex"]):
        raise RpcError("log transaction identity")
    return {
        "address": log["address"],
        "topics": log["topics"],
        "data": log["data"],
        "logIndex": parse_quantity(log["logIndex"]),
    }


def validate_receipt(receipt: Any, transaction: Any, *, expected: dict, gas_limit: int | None = None) -> dict:
    if not isinstance(receipt, dict) or not isinstance(transaction, dict):
        raise RpcError("transaction/receipt unavailable")
    required = ("transactionHash", "transactionIndex", "from", "to", "contractAddress", "status", "blockHash", "blockNumber", "gasUsed", "logs")
    if any(key not in receipt for key in required):
        raise RpcError("receipt required fields")
    tx_hash = _expected_field(expected, "hash", "hash") if "hash" in expected else transaction.get("hash")
    if not tx_hash or receipt["transactionHash"] != tx_hash or transaction.get("hash") != tx_hash:
        raise RpcError("transaction hash mismatch")
    parse_data(tx_hash, size=32)
    if parse_quantity(receipt["status"]) != 1:
        raise RpcError("receipt status is not success")
    for rpc_name, python_name in (("from", "from"), ("to", "to")):
        expected_value = _expected_field(expected, rpc_name, python_name)
        actual = transaction.get(rpc_name)
        if actual != expected_value or receipt[rpc_name] != expected_value:
            raise RpcError("transaction/receipt " + rpc_name + " mismatch")
        if actual is not None:
            parse_data(actual, size=20)
    expected_nonce = _expected_field(expected, "nonce", "nonce")
    expected_value = _expected_field(expected, "value", "value")
    if isinstance(expected_nonce, str) and expected_nonce.startswith("0x"):
        expected_nonce = parse_quantity(expected_nonce)
    if isinstance(expected_value, str) and expected_value.startswith("0x"):
        expected_value = parse_quantity(expected_value)
    if isinstance(expected_nonce, str):
        expected_nonce = int(expected_nonce)
    if isinstance(expected_value, str):
        expected_value = int(expected_value)
    expected_input = expected.get("input", expected.get("data"))
    if parse_quantity(transaction["nonce"]) != expected_nonce or parse_quantity(transaction["value"]) != expected_value:
        raise RpcError("transaction nonce/value mismatch")
    if transaction.get("input") != expected_input:
        raise RpcError("transaction input mismatch")
    parse_data(expected_input)
    if receipt["blockHash"] != transaction.get("blockHash") or parse_quantity(receipt["blockNumber"]) != parse_quantity(transaction["blockNumber"]):
        raise RpcError("transaction/receipt block mismatch")
    parse_data(receipt["blockHash"], size=32)
    used = parse_quantity(receipt["gasUsed"])
    limit = gas_limit if gas_limit is not None else expected.get("gasLimit", expected.get("gas"))
    if limit is None or used > limit:
        raise RpcError("receipt gas used exceeds limit")
    expected_contract = expected.get("contractAddress")
    if expected.get("to") is None:
        if not expected_contract or receipt["contractAddress"] != expected_contract:
            raise RpcError("CREATE contract address mismatch")
        parse_data(expected_contract, size=20)
    elif receipt["contractAddress"] is not None:
        raise RpcError("unexpected contract address")
    if not isinstance(receipt["logs"], list):
        raise RpcError("receipt logs shape")
    logs = [_validate_log(log, receipt) for log in receipt["logs"]]
    indices = [log["logIndex"] for log in logs]
    if len(indices) != len(set(indices)):
        raise RpcError("duplicate log index")
    if "logs" in expected:
        projected = [{"address": log["address"], "topics": log["topics"], "data": log["data"]} for log in logs]
        if projected != expected["logs"]:
            raise RpcError("canonical logs mismatch")
    return {
        "transactionHash": tx_hash,
        "status": 1,
        "blockHash": receipt["blockHash"],
        "blockNumber": parse_quantity(receipt["blockNumber"]),
        "gasUsed": used,
        "contractAddress": receipt["contractAddress"],
        "logs": logs,
    }


def require_finalized(receipt: dict, *, finalized_block: dict, receipt_block: dict) -> None:
    def revalidate(value: dict) -> dict:
        if isinstance(value, dict) and "raw" in value:
            return validate_block(
                value["raw"], expected_number=value.get("number"),
                expected_hash=value.get("hash"),
            )
        return validate_block(value)

    finalized = revalidate(finalized_block)
    original = revalidate(receipt_block)
    block_number = receipt["blockNumber"] if isinstance(receipt.get("blockNumber"), int) else parse_quantity(receipt["blockNumber"])
    if block_number > finalized["number"]:
        raise RpcError("receipt is not finalized")
    if original["number"] != block_number or original["hash"] != receipt["blockHash"]:
        raise RpcError("receipt block hash changed before finality")
