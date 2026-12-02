"""Canonical JSON and strict, non-secret input validation."""

from __future__ import annotations

import hashlib
import ipaddress
import json
import re
from typing import Any, Iterable
from urllib.parse import urlsplit, urlunsplit


MAX_JSON_BYTES = 2 * 1024 * 1024
MAX_JSON_INT_DIGITS = 256
MAX_CHAIN_INT = 2**256 - 1
_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")
_HASH32 = re.compile(r"^0x[0-9a-fA-F]{64}$")
_DECIMAL = re.compile(r"^(?:0|[1-9][0-9]*)$")
_HEX = re.compile(r"^0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)$")
_HOST = re.compile(r"^[A-Za-z0-9.-]+$")


class CanonicalError(ValueError):
    """An input or evidence object violates the canonical contract."""


def _reject_constant(_value: str) -> None:
    raise CanonicalError("non-finite JSON number")


def _reject_float(_value: str) -> None:
    raise CanonicalError("floating-point JSON values are forbidden")


def _bounded_int(value: str, base: int = 10) -> int:
    digits = value[1:] if value.startswith("-") else value
    if base == 16 and digits.startswith("0x"):
        digits = digits[2:]
    if not digits or len(digits) > MAX_JSON_INT_DIGITS:
        raise CanonicalError("JSON integer exceeds digit bound")
    try:
        return int(value, base)
    except ValueError as exc:
        raise CanonicalError("JSON integer is invalid") from exc


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CanonicalError("duplicate JSON object key")
        result[key] = value
    return result


def _validate_tree(value: Any) -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        raise CanonicalError("floating-point JSON values are forbidden")
    if isinstance(value, list):
        for item in value:
            _validate_tree(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise CanonicalError("JSON object keys must be strings")
            _validate_tree(item)
        return
    raise CanonicalError("value is not JSON serializable")


def loads(data: bytes | str) -> Any:
    """Parse bounded UTF-8 JSON, rejecting duplicates and all floats."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    if not isinstance(data, bytes):
        raise CanonicalError("JSON input must be bytes or text")
    if len(data) > MAX_JSON_BYTES:
        raise CanonicalError("JSON input exceeds size bound")
    try:
        text = data.decode("utf-8")
        value = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
            parse_float=_reject_float,
            parse_int=_bounded_int,
        )
        _validate_tree(value)
    except CanonicalError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError) as exc:
        raise CanonicalError("malformed or excessively nested JSON") from exc
    return value


def dumps(value: Any) -> bytes:
    """Return deterministic UTF-8 JSON with one trailing newline."""
    _validate_tree(value)
    try:
        text = json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    except (TypeError, ValueError, RecursionError) as exc:
        raise CanonicalError("value is not canonically serializable") from exc
    encoded = (text + "\n").encode("utf-8")
    if len(encoded) > MAX_JSON_BYTES:
        raise CanonicalError("canonical JSON exceeds size bound")
    return encoded


def sha256(data: bytes) -> str:
    if not isinstance(data, bytes):
        raise CanonicalError("SHA-256 input must be bytes")
    return hashlib.sha256(data).hexdigest()


def validate_address(value: Any, name: str = "address") -> str:
    if not isinstance(value, str) or not _ADDRESS.fullmatch(value):
        raise CanonicalError(f"{name} must be a 20-byte 0x address")
    return value.lower()


def validate_hash32(value: Any, name: str = "hash") -> str:
    if not isinstance(value, str) or not _HASH32.fullmatch(value):
        raise CanonicalError(f"{name} must be a 32-byte 0x hash")
    return value.lower()


def parse_chain_int(
    value: Any,
    name: str,
    *,
    minimum: int = 0,
    maximum: int = MAX_CHAIN_INT,
) -> int:
    if isinstance(value, bool) or isinstance(value, float):
        raise CanonicalError(f"{name} must be an integer")
    if isinstance(value, int):
        parsed = value
    elif isinstance(value, str) and (_DECIMAL.fullmatch(value) or _HEX.fullmatch(value)):
        parsed = _bounded_int(value, 16 if value.startswith("0x") else 10)
    else:
        raise CanonicalError(f"{name} must be an integer")
    if not minimum <= parsed <= maximum:
        raise CanonicalError(f"{name} is outside its integer bounds")
    return parsed


def parse_hex_quantity(value: Any, name: str) -> int:
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        raise CanonicalError(f"{name} must be a canonical JSON-RPC quantity")
    if len(value) > 3 and value[2] == "0":
        raise CanonicalError(f"{name} has non-canonical leading zeroes")
    return parse_chain_int(value, name)


def validate_https_url(value: Any, *, live: bool = True) -> str:
    """Validate and sanitize a credential-free HTTPS endpoint.

    Rejected inputs are never included in the exception, so credential-bearing
    URLs cannot leak through logs. Queries and fragments are rejected outright.
    """
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise CanonicalError("invalid non-secret HTTPS URL")
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError as exc:
        raise CanonicalError("invalid non-secret HTTPS URL") from exc
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or (port is not None and not 1 <= port <= 65535)
    ):
        raise CanonicalError("invalid non-secret HTTPS URL")
    hostname = parsed.hostname.rstrip(".").lower()
    if not hostname or (not _HOST.fullmatch(hostname) and ":" not in hostname):
        raise CanonicalError("invalid non-secret HTTPS URL")
    if live:
        try:
            address = ipaddress.ip_address(hostname)
        except ValueError:
            if hostname == "localhost" or hostname.endswith(".localhost"):
                raise CanonicalError("invalid non-secret HTTPS URL")
        else:
            if not address.is_global:
                raise CanonicalError("invalid non-secret HTTPS URL")
    host = f"[{hostname}]" if ":" in hostname else hostname
    default_port = port == 443
    netloc = host if port is None or default_port else f"{host}:{port}"
    path = parsed.path or ""
    if any(ord(character) < 32 for character in path):
        raise CanonicalError("invalid non-secret HTTPS URL")
    return urlunsplit(("https", netloc, path, "", ""))


def require_object(
    value: Any,
    name: str,
    *,
    required: Iterable[str] = (),
    optional: Iterable[str] = (),
) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise CanonicalError(f"{name} must be an object")
    required_set = set(required)
    allowed = required_set | set(optional)
    missing = sorted(required_set - set(value))
    unknown = sorted(set(value) - allowed)
    if missing or unknown:
        raise CanonicalError(f"{name} has an exact-schema mismatch")
    return value


def require_list(value: Any, name: str, *, maximum: int = 10000) -> list[Any]:
    if not isinstance(value, list) or len(value) > maximum:
        raise CanonicalError(f"{name} must be a bounded array")
    return value
