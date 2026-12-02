"""Command-line entrypoint for the read-only Reactive monitor."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from .canonical import CanonicalError, dumps, parse_chain_int
from .evidence import EvidenceStore
from .monitor import Monitor, UNICHAIN_SEPOLIA_CHAIN_ID, UNICHAIN_SEPOLIA_PROXY
from .report import build_report, human_summary, load_component
from .transport import DEFAULT_MCP_ENDPOINT, Fixture, JsonRPCClient, MCPClient, TransportError


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m tools.reactive", description="Read-only Reactive deployment monitor")
    parser.add_argument("--run-root", default=str(Path.home() / ".cache" / "ensemblelp" / "reactive-monitor"))
    parser.add_argument("--fixture", help="explicit synthetic MCP/RPC fixture; output is labelled synthetic")
    parser.add_argument("--mcp-endpoint", default=DEFAULT_MCP_ENDPOINT)
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--attempts", type=int, default=3)
    parser.add_argument("--human", action="store_true", help="print the human summary instead of canonical JSON")
    commands = parser.add_subparsers(dest="command", required=True)

    network = commands.add_parser("network")
    network.add_argument("--require-lane", action="append", metavar="CHAIN_ID:PROXY")

    subscriptions = commands.add_parser("subscriptions")
    subscriptions.add_argument("--rc", required=True)
    subscriptions.add_argument("--deployer")
    subscriptions.add_argument("--origin-chain-id")
    subscriptions.add_argument("--origin-contract")
    for index in range(4):
        subscriptions.add_argument(f"--topic{index}")

    health = commands.add_parser("health")
    health.add_argument("--rc", required=True)

    trace_reactive = commands.add_parser("trace-reactive")
    trace_reactive.add_argument("--tx", required=True)
    trace_reactive.add_argument("--origin-chain-id")
    trace_reactive.add_argument("--origin-contract")
    for index in range(4):
        trace_reactive.add_argument(f"--topic{index}")

    trace_origin = commands.add_parser("trace-origin")
    trace_origin.add_argument("--chain-id", required=True)
    trace_origin.add_argument("--tx", required=True)
    trace_origin.add_argument("--log-index", required=True)
    trace_origin.add_argument("--rc")
    trace_origin.add_argument("--origin-contract")
    for index in range(4):
        trace_origin.add_argument(f"--topic{index}")

    decode = commands.add_parser("decode-callback")
    decode_source = decode.add_mutually_exclusive_group(required=True)
    decode_source.add_argument("--reactive-tx")
    decode_source.add_argument("--payload")
    decode.add_argument("--destination-chain-id", required=True)
    decode.add_argument("--recipient", required=True)
    decode.add_argument("--gas-limit", required=True)
    decode.add_argument("--rc", required=True)
    decode.add_argument("--function-signature", required=True)
    decode.add_argument("--origin-chain-id")
    decode.add_argument("--origin-contract")
    for index in range(4):
        decode.add_argument(f"--topic{index}")

    destination = commands.add_parser("destination")
    destination.add_argument("--chain-id", required=True)
    destination.add_argument("--rpc-url", required=True)
    destination.add_argument("--tx", required=True)

    report = commands.add_parser("report")
    report.add_argument("--input", action="append", default=[])
    report.add_argument("--max-callback-delay-blocks", default="100")
    report.add_argument("--max-callback-delay-seconds")
    report.add_argument("--expected-callback-recipient")
    report.add_argument("--expected-request-key")
    report.add_argument("--expected-origin-chain-id")
    report.add_argument("--expected-origin-contract")
    for index in range(4):
        report.add_argument(f"--expected-topic{index}")
    report.add_argument("--expected-callback-proxy")
    return parser


def _lanes(values: list[str] | None) -> dict[int, str]:
    if not values:
        return {UNICHAIN_SEPOLIA_CHAIN_ID: UNICHAIN_SEPOLIA_PROXY}
    result = {}
    for value in values:
        chain, separator, proxy = value.partition(":")
        if not separator:
            raise CanonicalError("required lane must use CHAIN_ID:PROXY")
        chain_id = parse_chain_int(chain, "required lane chain", minimum=1, maximum=2**53 - 1)
        if chain_id in result:
            raise CanonicalError("duplicate required lane chain")
        result[chain_id] = proxy
    return result


def _expected_filter(args: argparse.Namespace, *, chain_id: Any = None) -> dict[str, Any] | None:
    supplied_chain_id = getattr(args, "origin_chain_id", None)
    origin_contract = getattr(args, "origin_contract", None)
    topics = {f"topic{index}": getattr(args, f"topic{index}", None) for index in range(4)}
    if all(value is None for value in (supplied_chain_id, origin_contract, *topics.values())):
        return None
    values = {
        "origin_chain_id": chain_id if chain_id is not None else supplied_chain_id,
        "origin_contract": origin_contract,
        **topics,
    }
    return values


def _error(exc: Exception) -> int:
    if isinstance(exc, CanonicalError):
        code = "INVALID_INPUT"
        message = str(exc)
    elif isinstance(exc, TransportError):
        code = exc.code
        message = "read-only transport failed"
    else:
        code = "INPUT_IO_ERROR"
        message = "input or evidence file could not be read"
    output = {
        "schema_version": 1,
        "kind": "reactive-monitor-error",
        "verdict": "FAIL",
        "error": {"code": code, "message": message},
    }
    sys.stdout.write(dumps(output).decode("utf-8"))
    return 2


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        fixture = Fixture.from_file(args.fixture) if args.fixture else None
        store = EvidenceStore(args.run_root)
        if args.command == "report":
            loaded = [
                load_component(
                    path,
                    expected_origin_chain_id=args.expected_origin_chain_id,
                    expected_origin_contract=args.expected_origin_contract,
                    expected_topic0=args.expected_topic0,
                    expected_topic1=args.expected_topic1,
                    expected_topic2=args.expected_topic2,
                    expected_topic3=args.expected_topic3,
                    expected_callback_proxy=args.expected_callback_proxy,
                )
                for path in args.input
            ]
            result = build_report(
                [item[0] for item in loaded],
                [item[1] for item in loaded],
                max_callback_delay_blocks=args.max_callback_delay_blocks,
                max_callback_delay_seconds=args.max_callback_delay_seconds,
                expected_callback_recipient=args.expected_callback_recipient,
                expected_request_key=args.expected_request_key,
                expected_origin_chain_id=args.expected_origin_chain_id,
                expected_origin_contract=args.expected_origin_contract,
                expected_topic0=args.expected_topic0,
                expected_topic1=args.expected_topic1,
                expected_topic2=args.expected_topic2,
                expected_topic3=args.expected_topic3,
                expected_callback_proxy=args.expected_callback_proxy,
            )
        else:
            mcp = MCPClient(
                store,
                endpoint=args.mcp_endpoint,
                fixture=fixture,
                timeout=args.timeout,
                attempts=args.attempts,
            )
            rpc = JsonRPCClient(store, fixture=fixture, timeout=args.timeout, attempts=args.attempts)
            monitor = Monitor(mcp, rpc, mode="synthetic" if fixture else "live")
            if args.command == "network":
                result = monitor.network(_lanes(args.require_lane))
            elif args.command == "subscriptions":
                result = monitor.subscriptions(
                    args.rc,
                    deployer=args.deployer,
                    expected=_expected_filter(args),
                )
            elif args.command == "health":
                result = monitor.health(args.rc)
            elif args.command == "trace-reactive":
                result = monitor.trace_reactive(args.tx, expected=_expected_filter(args))
            elif args.command == "trace-origin":
                result = monitor.trace_origin(
                    args.chain_id,
                    args.tx,
                    args.log_index,
                    rc=args.rc,
                    expected=_expected_filter(args, chain_id=args.chain_id),
                )
            elif args.command == "decode-callback":
                result = monitor.decode_callback(
                    reactive_tx_hash=args.reactive_tx,
                    payload=args.payload,
                    destination_chain_id=args.destination_chain_id,
                    recipient=args.recipient,
                    gas_limit=args.gas_limit,
                    rc=args.rc,
                    function_signature=args.function_signature,
                    expected=_expected_filter(args),
                )
            elif args.command == "destination":
                result = monitor.destination(args.chain_id, args.rpc_url, args.tx)
            else:
                raise AssertionError("unknown command")
        store.write_result(result, human_summary(result))
        sys.stdout.write(human_summary(result) if args.human else dumps(result).decode("utf-8"))
        if result["verdict"] == "FAIL":
            return 1
        if result["verdict"] == "UNAVAILABLE":
            return 3
        return 0
    except (CanonicalError, TransportError, OSError) as exc:
        return _error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
