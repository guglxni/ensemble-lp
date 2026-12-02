"""Small ABI adapter used by the owned local demo runner and verifier."""

from __future__ import annotations

import copy
from eth_abi import decode as abi_decode, encode as abi_encode
from eth_utils import keccak


def canonical_type(parameter: dict) -> str:
    kind = parameter["type"]
    if kind.startswith("tuple"):
        return "(" + ",".join(canonical_type(item) for item in parameter["components"]) + ")" + kind[5:]
    return kind


def signature(item: dict) -> str:
    return item["name"] + "(" + ",".join(canonical_type(arg) for arg in item.get("inputs", [])) + ")"


def selector(item: dict) -> bytes:
    return keccak(text=signature(item))[:4]


def event_topic(item: dict) -> str:
    return "0x" + keccak(text=signature(item)).hex()


def function(artifact: dict, name: str, arity: int | None = None) -> dict:
    matches = [
        item for item in artifact["abi"]
        if item.get("type") == "function" and item.get("name") == name
        and (arity is None or len(item.get("inputs", [])) == arity)
    ]
    if len(matches) != 1:
        raise ValueError(f"function {name}/{arity} is not unique")
    return matches[0]


def _base_parameter(parameter: dict) -> dict:
    kind = parameter["type"]
    index = kind.rfind("[")
    result = copy.copy(parameter)
    result["type"] = kind[:index] + kind[index + 1 :].split("]", 1)[1]
    return result


def to_abi(parameter: dict, value):
    kind = parameter["type"]
    if kind.endswith("]"):
        base = _base_parameter(parameter)
        return [to_abi(base, item) for item in value]
    if kind.startswith("tuple"):
        components = parameter["components"]
        if isinstance(value, dict):
            return tuple(to_abi(item, value[item["name"]]) for item in components)
        return tuple(to_abi(item, item_value) for item, item_value in zip(components, value, strict=True))
    if kind == "address":
        return value
    if kind.startswith("bytes") and isinstance(value, str):
        return bytes.fromhex(value.removeprefix("0x"))
    return value


def from_abi(parameter: dict, value):
    kind = parameter["type"]
    if kind.endswith("]"):
        base = _base_parameter(parameter)
        return [from_abi(base, item) for item in value]
    if kind.startswith("tuple"):
        return {
            component["name"] or f"_{index}": from_abi(component, item)
            for index, (component, item) in enumerate(zip(parameter["components"], value, strict=True))
        }
    if kind == "address":
        return value.lower()
    if kind.startswith("bytes"):
        return "0x" + value.hex()
    return value


def encode_parameters(parameters: list[dict], values) -> bytes:
    return abi_encode([canonical_type(item) for item in parameters], [to_abi(item, value) for item, value in zip(parameters, values, strict=True)])


def decode_parameters(parameters: list[dict], data: str | bytes) -> dict:
    raw = bytes.fromhex(data.removeprefix("0x")) if isinstance(data, str) else data
    values = abi_decode([canonical_type(item) for item in parameters], raw)
    return {
        parameter["name"] or f"_{index}": from_abi(parameter, value)
        for index, (parameter, value) in enumerate(zip(parameters, values, strict=True))
    }


def encode_call(artifact: dict, name: str, args: list, arity: int | None = None) -> tuple[dict, str]:
    item = function(artifact, name, arity)
    return item, "0x" + (selector(item) + encode_parameters(item.get("inputs", []), args)).hex()


def decode_call(artifact: dict, data: str) -> dict:
    raw = bytes.fromhex(data.removeprefix("0x"))
    matches = []
    for item in artifact["abi"]:
        if item.get("type") == "function" and selector(item) == raw[:4]:
            decoded = decode_parameters(item.get("inputs", []), "0x" + raw[4:].hex())
            if encode_parameters(item.get("inputs", []), list(decoded.values())).hex() == raw[4:].hex():
                matches.append((item, decoded))
    if len(matches) != 1:
        raise ValueError("calldata does not canonically match exactly one ABI function")
    item, decoded = matches[0]
    return {"name": item["name"], "signature": signature(item), "args": decoded}


def decode_output(item: dict, data: str) -> dict:
    outputs = item.get("outputs", [])
    decoded = decode_parameters(outputs, data)
    values = [decoded[parameter["name"] or f"_{index}"] for index, parameter in enumerate(outputs)]
    raw = bytes.fromhex(data.removeprefix("0x")) if isinstance(data, str) else data
    if encode_parameters(outputs, values) != raw:
        raise ValueError("function result is not canonical ABI output")
    return decoded


def decode_error(artifacts: list[dict], data: str) -> dict | None:
    if not data or not data.startswith("0x") or len(data) < 10:
        return None
    raw = bytes.fromhex(data.removeprefix("0x"))
    for artifact in artifacts:
        for item in artifact["abi"]:
            if item.get("type") == "error" and selector(item) == raw[:4]:
                args = decode_parameters(item.get("inputs", []), "0x" + raw[4:].hex())
                if encode_parameters(item.get("inputs", []), list(args.values())).hex() == raw[4:].hex():
                    return {"name": item["name"], "signature": signature(item), "args": args}
    return None


def _indexed_dynamic(parameter: dict) -> bool:
    kind = parameter["type"]
    return kind in ("string", "bytes") or kind.startswith("tuple") or kind.endswith("]")


def decode_event(item: dict, log: dict) -> dict:
    inputs = item.get("inputs", [])
    indexed = [arg for arg in inputs if arg.get("indexed")]
    ordinary = [arg for arg in inputs if not arg.get("indexed")]
    topics = log.get("topics", [])
    if item.get("anonymous", False):
        raise ValueError("anonymous events are outside the demo ABI")
    if len(topics) != len(indexed) + 1 or topics[0].lower() != event_topic(item).lower():
        raise ValueError("event topic cardinality mismatch")
    args = {}
    for topic, parameter in zip(topics[1:], indexed, strict=True):
        name = parameter["name"] or "indexed"
        if _indexed_dynamic(parameter):
            args[name] = topic
        else:
            decoded = decode_parameters([parameter], topic)
            args[name] = next(iter(decoded.values()))
    args.update(decode_parameters(ordinary, log.get("data", "0x")))
    if encode_parameters(ordinary, [args[arg["name"] or f"_{i}"] for i, arg in enumerate(ordinary)]).hex() != log.get("data", "0x").removeprefix("0x"):
        raise ValueError("event data is not canonical ABI")
    return {"name": item["name"], "signature": signature(item), "args": args}
