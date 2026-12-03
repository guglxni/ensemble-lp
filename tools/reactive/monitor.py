"""Read-only Reactive monitor normalization and fail-closed verdicts."""

from __future__ import annotations

import re
from typing import Any

from .canonical import (
    CanonicalError,
    parse_chain_int,
    parse_hex_quantity,
    require_list,
    require_object,
    validate_address,
    validate_hash32,
    validate_https_url,
)
from .transport import TransportError


LASNA_CHAIN_ID = 5318007
UNICHAIN_SEPOLIA_CHAIN_ID = 1301
SYSTEM_CONTRACT = "0x8888888888888888888888888888888888888888"
LASNA_CRON_EMITTER = "0x" + "0" * 34 + "ffffff"
# Live Reactive MCP verdict names observed on Lasna (2026-12-03); mapped to the monitor's reviewed names only for the
# one tool that returns them. The raw verdict stays in the retained response bytes.
LIVE_VERDICT_ALIASES = {"list_subscriptions": {"OK_SUBSCRIBED": "OK_SUBSCRIPTIONS"}, "get_rc_health": {"HEALTHY": "OK_HEALTH"}}
_LABELLED_TOPIC = re.compile(r"(0x[0-9a-fA-F]{64}|any) \([A-Za-z0-9_(), .\[\]-]{1,120}\)")
_CHAIN_LABEL = re.compile(r"[A-Za-z0-9 ._-]{1,64} \((\d{1,16})\)")
UNICHAIN_SEPOLIA_PROXY = "0x775c9B990ADe401060B78D0e98684eEf8d2466C1"
ZERO_HASH = "0x" + "00" * 32
MAX_SAFE_CHAIN_ID = 2**53 - 1
KEEPER_FUNCTION_SIGNATURE = "keepEpoch(address,address,uint64,bytes32,bytes32)"
_VERDICT_RANK = {"OK": 0, "WARN": 1, "UNAVAILABLE": 2, "FAIL": 3}


def finding(code: str, verdict: str, message: str) -> dict[str, str]:
    if verdict not in _VERDICT_RANK:
        raise ValueError("invalid verdict")
    return {"code": code, "verdict": verdict, "message": message}


def _worst(findings: list[dict[str, str]]) -> str:
    return max((item["verdict"] for item in findings), key=_VERDICT_RANK.__getitem__, default="OK")


def _result(
    kind: str,
    mode: str,
    data: dict[str, Any],
    evidence: list[dict[str, Any]],
    findings: list[dict[str, str]],
) -> dict[str, Any]:
    verdict = _worst(findings)
    codes = ",".join(item["code"] for item in findings) or "checks-passed"
    return {
        "schema_version": 1,
        "kind": kind,
        "mode": mode,
        "verdict": verdict,
        "summary": f"{kind.upper()} {verdict}: {codes}",
        "findings": findings,
        "data": data,
        "evidence": evidence,
    }


def _unavailable(
    kind: str,
    mode: str,
    code: str,
    evidence: list[dict[str, Any]],
    data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return _result(
        kind,
        mode,
        data if data is not None else {},
        evidence,
        [finding(code, "UNAVAILABLE", "required read-only evidence is unavailable")],
    )


def _data(response: dict[str, Any]) -> dict[str, Any]:
    data = response.get("data")
    if not isinstance(data, dict):
        raise CanonicalError("MCP response data must be an object")
    return data


def _diagnostic_verdict(response: dict[str, Any]) -> str:
    value = response.get("verdict", "UNKNOWN")
    if not isinstance(value, str) or not value or len(value) > 100:
        raise CanonicalError("MCP diagnostic verdict must be bounded nonempty text")
    return value


def _optional_object(container: dict[str, Any], key: str) -> dict[str, Any]:
    """An absent nested object is empty; a present one of the wrong type is malformed evidence, not 'nothing reported'."""
    value = container.get(key)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise CanonicalError(f"{key} must be an object when present")
    return value


def _flat_or_nested_int(flat: dict[str, Any], nested: dict[str, Any], key: str) -> int | None:
    """Flat key and the live nested key must agree when both are present; conflicts are malformed evidence."""
    outer = _optional_chain_int(flat, key)
    inner = _optional_chain_int(nested, key)
    if outer is not None and inner is not None and outer != inner:
        raise CanonicalError(f"flat and nested {key} disagree")
    return outer if outer is not None else inner


def _aliased_verdict(response: dict[str, Any], tool: str) -> str:
    verdict = _diagnostic_verdict(response)
    return LIVE_VERDICT_ALIASES.get(tool, {}).get(verdict, verdict)


def _diagnostic_finding(diagnostic: str, expected: str, failure_code: str) -> dict[str, str] | None:
    if diagnostic == expected:
        return None
    if "FAIL" in diagnostic.upper():
        return finding(failure_code, "FAIL", "MCP diagnostic reports failure")
    return finding("MCP_VERDICT_UNKNOWN", "UNAVAILABLE", f"MCP diagnostic verdict is not the required {expected}")


def _alias(container: dict[str, Any], *names: str) -> Any:
    for name in names:
        if name in container:
            return container[name]
    return None


def _optional_alias_bool(container: dict[str, Any], *names: str) -> bool | None:
    value = _alias(container, *names)
    if value is not None and not isinstance(value, bool):
        raise CanonicalError(f"{names[0]} must be boolean or null")
    return value


def _optional_alias_address(container: dict[str, Any], *names: str) -> str | None:
    value = _alias(container, *names)
    return None if value is None else validate_address(value, names[0])


def _optional_alias_chain(container: dict[str, Any], *names: str) -> int | None:
    value = _alias(container, *names)
    return None if value is None else parse_chain_int(value, names[0], maximum=MAX_SAFE_CHAIN_ID)


def _optional_bool(container: dict[str, Any], key: str) -> bool | None:
    value = container.get(key)
    if value is not None and not isinstance(value, bool):
        raise CanonicalError(f"{key} must be boolean or null")
    return value


def _optional_chain_int(container: dict[str, Any], key: str) -> int | None:
    value = container.get(key)
    return None if value is None else parse_chain_int(value, key)


def _topic(value: Any) -> str:
    if value == "any":
        return value
    return validate_hash32(value, "subscription topic")


def normalize_expected_filter(expected: dict[str, Any]) -> dict[str, Any]:
    """Validate the complete six-field subscription/event policy."""
    required = {"origin_chain_id", "origin_contract", "topic0", "topic1", "topic2", "topic3"}
    if not isinstance(expected, dict) or set(expected) != required:
        raise CanonicalError("expected origin filter requires chain, contract, and exactly four topics")
    normalized = {
        "origin_chain_id": parse_chain_int(
            expected["origin_chain_id"], "expected origin chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID,
        ),
        "origin_contract": validate_address(expected["origin_contract"], "expected origin contract"),
    }
    for index in range(4):
        key = f"topic{index}"
        if index == 0 and expected[key] == "any":
            raise CanonicalError("expected topic0 must be an exact event hash")
        normalized[key] = _topic(expected[key])
    return normalized


def expected_topics(expected: dict[str, Any]) -> list[str]:
    return [expected[f"topic{index}"] for index in range(4)]


def _normalize_event_topics(value: Any) -> list[str]:
    topics = require_list(value, "origin event topics", maximum=4)
    if not topics:
        raise CanonicalError("origin event topics must contain topic0")
    return [validate_hash32(topic, "origin event topic") for topic in topics]


def event_policy_finding(
    expected: dict[str, Any] | None,
    chain_id: Any,
    contract: Any,
    topics: Any,
) -> dict[str, str] | None:
    """Bind an observed event to exact indexed topics and Omni wildcards."""
    if expected is None:
        return None
    if chain_id is None or contract is None or topics is None:
        return finding(
            "ORIGIN_EVENT_FILTER_UNAVAILABLE", "UNAVAILABLE",
            "authenticated origin chain, contract, and event topics are required by the reviewed policy",
        )
    mismatch = chain_id != expected["origin_chain_id"] or contract != expected["origin_contract"]
    wanted = expected_topics(expected)
    if len(topics) > 4 or not topics or topics[0] != wanted[0]:
        mismatch = True
    highest_exact = max((index for index in range(1, 4) if wanted[index] != "any"), default=0)
    if len(topics) < highest_exact + 1:
        mismatch = True
    if wanted[1:] == ["any", "any", "any"]:
        # Synthetic/other lanes with all-wildcard indexed policy carry no indexed argument. The real Lasna cron emitter
        # indexes the block number (topic0 + one indexed topic; observed on chain 2026-12-03), so require exactly two.
        required = 2 if expected["origin_contract"].lower() == LASNA_CRON_EMITTER.lower() else 1
        if len(topics) != required:
            mismatch = True
    for index in range(1, min(len(topics), 4)):
        if wanted[index] != "any" and topics[index] != wanted[index]:
            mismatch = True
    if mismatch:
        return finding(
            "ORIGIN_EVENT_FILTER_MISMATCH", "FAIL",
            "origin event chain, contract, topic count, or indexed topics differ from reviewed policy",
        )
    return None


def _normalize_origin_event(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise CanonicalError("origin event must be an object")
    chain = _alias(value, "originChainId", "origin_chain_id", "chainId", "chain_id")
    contract = _alias(value, "originContract", "origin_contract", "contract")
    topics = value.get("topics")
    if chain is None and contract is None and topics is None:
        return None
    return {
        "chain_id": None if chain is None else parse_chain_int(
            chain, "origin event chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID,
        ),
        "contract": None if contract is None else validate_address(contract, "origin event contract"),
        "topics": None if topics is None else _normalize_event_topics(topics),
    }


def _normalize_subscription(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or not isinstance(value.get("active"), bool):
        raise CanonicalError("subscription must contain boolean active state")
    chain = value.get("chainId", value.get("chain_id"))
    if chain is None and isinstance(value.get("chain"), str):
        # Live MCP shape: "Reactive Lasna (5318007)".
        labelled = _CHAIN_LABEL.fullmatch(value["chain"])
        chain = None if labelled is None else labelled.group(1)
    contract = value.get("contract", value.get("originContract", value.get("origin_contract")))
    return {
        "origin_chain_id": parse_chain_int(chain, "subscription chainId", maximum=MAX_SAFE_CHAIN_ID),
        "origin_contract": validate_address(contract, "subscription contract"),
        "topics": [_topic(_strip_topic_label(value.get(f"topic{index}"))) for index in range(4)],
        "active": value["active"],
    }


def _strip_topic_label(value: Any) -> Any:
    """Live MCP renders topic0 as ``0x<hash> (Cron100(uint256))``; accept only that exact decoration."""
    if isinstance(value, str) and _LABELLED_TOPIC.fullmatch(value):
        return value.split(" ", 1)[0]
    return value


def normalize_source_evidence(value: Any) -> dict[str, Any] | None:
    """Strict retained MCP source evidence; not independent RPC provenance."""
    if value is None:
        return None
    require_object(value, "source evidence", required=("receipt", "block", "latest", "finalized"))
    result: dict[str, Any] = {}
    for name in ("block", "latest", "finalized"):
        fields = ("number", "hash", "timestamp") if name == "block" else ("number", "hash")
        block = require_object(value[name], f"source {name}", required=fields)
        result[name] = {"number": parse_chain_int(block["number"], f"source {name} number"),
                        "hash": validate_hash32(block["hash"], f"source {name} hash")}
        if name == "block":
            result[name]["timestamp"] = None if block["timestamp"] is None else parse_chain_int(
                block["timestamp"], "source block timestamp", maximum=MAX_SAFE_CHAIN_ID,
            )
    receipt = require_object(value["receipt"], "source receipt", required=(
        "transaction_hash", "block_hash", "block_number", "status", "logs",
    ))
    result["receipt"] = {
        "transaction_hash": validate_hash32(receipt["transaction_hash"], "source receipt transaction"),
        "block_hash": validate_hash32(receipt["block_hash"], "source receipt block hash"),
        "block_number": parse_chain_int(receipt["block_number"], "source receipt block number"),
        "status": parse_chain_int(receipt["status"], "source receipt status", maximum=1),
        "logs": [],
    }
    for log in require_list(receipt["logs"], "source receipt logs", maximum=1000):
        require_object(log, "source receipt log", required=(
            "log_index", "contract", "topics", "transaction_hash", "block_hash", "block_number", "removed",
        ))
        if not isinstance(log["removed"], bool):
            raise CanonicalError("source log removed must be boolean")
        result["receipt"]["logs"].append({
            "log_index": parse_chain_int(log["log_index"], "source log index", maximum=MAX_SAFE_CHAIN_ID),
            "contract": validate_address(log["contract"], "source log contract"),
            "topics": _normalize_event_topics(log["topics"]),
            "transaction_hash": validate_hash32(log["transaction_hash"], "source log transaction"),
            "block_hash": validate_hash32(log["block_hash"], "source log block hash"),
            "block_number": parse_chain_int(log["block_number"], "source log block number"),
            "removed": log["removed"],
        })
    return result


def source_evidence_findings(
    evidence: dict[str, Any] | None, tx_hash: str, log_index: int,
    block_hash: str | None, event: dict[str, Any] | None,
) -> list[dict[str, str]]:
    if evidence is None:
        return [finding("SOURCE_EVIDENCE_UNAVAILABLE", "UNAVAILABLE", "source receipt, canonical block and finality heads are required")]
    findings = []
    receipt, block, latest, finalized = (evidence[key] for key in ("receipt", "block", "latest", "finalized"))
    number = receipt["block_number"]
    if receipt["transaction_hash"] != tx_hash or (block_hash is not None and receipt["block_hash"] != block_hash):
        findings.append(finding("SOURCE_RECEIPT_MISMATCH", "FAIL", "source receipt differs from traced transaction/block hash"))
    if receipt["status"] != 1:
        findings.append(finding("SOURCE_RECEIPT_REVERTED", "FAIL", "source receipt reverted"))
    if block["number"] != number or block["hash"] != receipt["block_hash"] or block["hash"] == ZERO_HASH:
        findings.append(finding("SOURCE_BLOCK_MISMATCH", "FAIL", "source receipt is not in the stated canonical block"))
    logs = [log for log in receipt["logs"] if log["log_index"] == log_index]
    if event is None or event.get("contract") is None or event.get("topics") is None:
        findings.append(finding("SOURCE_EVENT_UNAVAILABLE", "UNAVAILABLE", "source emitter and topics are required to bind receipt log"))
    elif len(logs) != 1 or any((
        logs[0]["transaction_hash"] != tx_hash,
        logs[0]["block_hash"] != receipt["block_hash"],
        logs[0]["block_number"] != number,
        logs[0]["contract"] != event["contract"],
        logs[0]["topics"] != event["topics"],
        logs[0]["removed"],
    )):
        findings.append(finding("SOURCE_LOG_MISMATCH", "FAIL", "source receipt must contain exactly the unremoved traced event"))
    if finalized["number"] > latest["number"] or (
        finalized["number"] == latest["number"] and finalized["hash"] != latest["hash"]
    ) or latest["number"] < number:
        findings.append(finding("SOURCE_HEAD_INCONSISTENT", "UNAVAILABLE", "source latest/finalized heads are inconsistent"))
    if latest["number"] == number and latest["hash"] != block["hash"]:
        findings.append(finding("SOURCE_BLOCK_MISMATCH", "FAIL", "source latest head conflicts with canonical block"))
    if finalized["number"] == number and finalized["hash"] != block["hash"]:
        findings.append(finding("SOURCE_FINALITY_CONFLICT", "FAIL", "source finalized head conflicts with canonical block"))
    if finalized["number"] < number:
        findings.append(finding("SOURCE_NOT_FINAL", "FAIL", "source receipt is above finalized head"))
    return findings


def _normalize_origin(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise CanonicalError("trace origin must be an object")
    block_hash = value.get("blockHash", value.get("block_hash"))
    contract = value.get("contract", value.get("originContract", value.get("origin_contract")))
    topics = value.get("topics")
    return {
        "chain_id": parse_chain_int(
            value.get("chainId", value.get("chain_id")),
            "origin chainId",
            minimum=1,
            maximum=MAX_SAFE_CHAIN_ID,
        ),
        "transaction_hash": validate_hash32(
            value.get("txHash", value.get("transactionHash", value.get("transaction_hash"))),
            "origin transaction hash",
        ),
        "log_index": parse_chain_int(
            value.get("logIndex", value.get("log_index")),
            "origin logIndex",
            maximum=MAX_SAFE_CHAIN_ID,
        ),
        "block_hash": None if block_hash is None else validate_hash32(block_hash, "origin block hash"),
        "source_evidence": normalize_source_evidence(_alias(value, "sourceEvidence", "source_evidence")),
        "contract": None if contract is None else validate_address(contract, "origin event contract"),
        "topics": None if topics is None else _normalize_event_topics(topics),
    }


def _normalize_callbacks(values: Any) -> list[dict[str, Any]]:
    records = require_list(values, "callback records", maximum=1000)
    callbacks = []
    for value in records:
        if not isinstance(value, dict):
            raise CanonicalError("callback record must be an object")
        chain = value.get("destinationChainId", value.get("chainId", value.get("destination_chain_id")))
        transaction = value.get("transactionHash", value.get("txHash", value.get("transaction_hash")))
        recipient = value.get("recipient")
        proxy = value.get("callbackProxy", value.get("proxy", value.get("callback_proxy")))
        sender = value.get("reactiveContract", value.get("rc", value.get("sender")))
        request_key = value.get("requestKey", value.get("request_key"))
        status = value.get("status", value.get("deliveryStatus", "unknown"))
        if not isinstance(status, str) or len(status) > 80:
            raise CanonicalError("callback status must be bounded text")
        callbacks.append({
            "destination_chain_id": parse_chain_int(
                chain,
                "callback destinationChainId",
                minimum=1,
                maximum=MAX_SAFE_CHAIN_ID,
            ),
            "transaction_hash": None if transaction is None else validate_hash32(transaction, "callback transaction hash"),
            "recipient": None if recipient is None else validate_address(recipient, "callback recipient"),
            "proxy": None if proxy is None else validate_address(proxy, "callback proxy"),
            "sender": None if sender is None else validate_address(sender, "callback sender"),
            "status": status.lower(),
            "request_key": None if request_key is None else validate_request_key(request_key),
        })
    return callbacks


def validate_request_key(value: Any) -> str:
    value = validate_hash32(value, "callback request key")
    if value == ZERO_HASH:
        raise CanonicalError("callback request key must be nonzero")
    return value


def _reactive_transactions(data: dict[str, Any]) -> tuple[list[str], list[dict[str, Any]]]:
    values = data.get("reactiveTransactions", data.get("reactive_transactions", []))
    records = require_list(values, "reactive transaction records", maximum=1000)
    hashes: list[str] = []
    callbacks: list[dict[str, Any]] = []
    for value in records:
        if isinstance(value, str):
            hashes.append(validate_hash32(value, "reactive transaction hash"))
            continue
        if not isinstance(value, dict):
            raise CanonicalError("reactive transaction record must be text or object")
        transaction = value.get("txHash", value.get("transactionHash", value.get("hash")))
        hashes.append(validate_hash32(transaction, "reactive transaction hash"))
        nested = value.get("callbacks", value.get("callbackRequests", []))
        callbacks.extend(_normalize_callbacks(nested))
    direct = data.get("callbacks", data.get("callbackRequests", data.get("deliveries", [])))
    callbacks.extend(_normalize_callbacks(direct))
    return hashes, callbacks


class Monitor:
    def __init__(self, mcp: Any, rpc: Any, *, mode: str = "live"):
        if mode not in {"live", "synthetic"}:
            raise ValueError("monitor mode must be live or synthetic")
        self.mcp = mcp
        self.rpc = rpc
        self.mode = mode

    def network(self, required_lanes: dict[int, str] | None = None) -> dict[str, Any]:
        if required_lanes is None:
            required_lanes = {UNICHAIN_SEPOLIA_CHAIN_ID: UNICHAIN_SEPOLIA_PROXY}
        expected: dict[int, str] = {}
        for chain, proxy in required_lanes.items():
            chain_id = parse_chain_int(chain, "required chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
            expected[chain_id] = validate_address(proxy, "required callback proxy")
        try:
            response, evidence = self.mcp.call("get_network_info", {"network": "lasna"})
        except TransportError as exc:
            return _unavailable("network", self.mode, exc.code, exc.evidence)
        findings: list[dict[str, str]] = []
        try:
            data = _data(response)
            chain_id = parse_chain_int(data.get("chainId"), "Reactive chainId", maximum=MAX_SAFE_CHAIN_ID)
            system_contract = validate_address(data.get("systemContract"), "system contract")
            head = _optional_chain_int(data, "head")
            lanes = []
            for value in require_list(data.get("chains"), "network chains", maximum=1000):
                if not isinstance(value, dict):
                    raise CanonicalError("network lane must be an object")
                proxy = value.get("callbackProxy")
                lanes.append({
                    "chain_id": parse_chain_int(value.get("chainId"), "lane chainId", maximum=MAX_SAFE_CHAIN_ID),
                    "name": str(value.get("name", ""))[:200],
                    "callback_proxy": None if proxy is None else validate_address(proxy, "lane callback proxy"),
                })
            sequencer = None
            raw_findings = response.get("findings", [])
            if not isinstance(raw_findings, list):
                raise CanonicalError("network findings must be an array")
            for item in raw_findings:
                if isinstance(item, dict) and item.get("stage") == "sequencer":
                    sequencer = item.get("verdict") == "SEQUENCER_MOVING"
            diagnostic_verdict = _diagnostic_verdict(response)
        except CanonicalError:
            return _unavailable("network", self.mode, "MALFORMED_MCP_RESPONSE", evidence)
        normalized = {
            "network": "lasna",
            "chain_id": chain_id,
            "system_contract": system_contract,
            "head": head,
            "sequencer_ingesting": sequencer,
            "diagnostic_verdict": diagnostic_verdict,
            "lanes": lanes,
            "required_lanes": [],
        }
        diagnostic = _diagnostic_finding(diagnostic_verdict, "OK_NETWORK", "NETWORK_DIAGNOSTIC_FAILED")
        if diagnostic is not None:
            findings.append(diagnostic)
        if chain_id != LASNA_CHAIN_ID:
            findings.append(finding("REACTIVE_CHAIN_MISMATCH", "FAIL", "Reactive network is not Lasna chain 5318007"))
        if system_contract != SYSTEM_CONTRACT.lower():
            findings.append(finding("SYSTEM_CONTRACT_MISMATCH", "FAIL", "Lasna system contract differs from the required registry identity"))
        by_chain = {lane["chain_id"]: lane for lane in lanes}
        for required_chain, required_proxy in sorted(expected.items()):
            lane = by_chain.get(required_chain)
            normalized["required_lanes"].append({
                "chain_id": required_chain,
                "expected_callback_proxy": required_proxy,
                "callback_proxy": None if lane is None else lane["callback_proxy"],
            })
            if lane is None:
                findings.append(finding("REQUIRED_LANE_MISSING", "FAIL", f"required destination lane {required_chain} is absent"))
            elif lane["callback_proxy"] != required_proxy:
                findings.append(finding("CALLBACK_PROXY_MISMATCH", "FAIL", f"callback proxy mismatch on destination chain {required_chain}"))
        if sequencer is False:
            findings.append(finding("SEQUENCER_NOT_INGESTING", "WARN", "Reactive sequencer is not currently ingesting origin events"))
        elif sequencer is None:
            findings.append(finding("SEQUENCER_STATUS_UNKNOWN", "WARN", "Reactive sequencer ingestion status is unavailable"))
        return _result("network", self.mode, normalized, evidence, findings)

    def subscriptions(
        self,
        rc: str,
        *,
        deployer: str | None = None,
        expected: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        rc = validate_address(rc, "RC address")
        deployer = None if deployer is None else validate_address(deployer, "deployer address")
        normalized_expected = None if expected is None else normalize_expected_filter(expected)
        arguments: dict[str, Any] = {"network": "lasna", "rc": rc}
        if deployer:
            arguments["deployer"] = deployer
        try:
            response, evidence = self.mcp.call("list_subscriptions", arguments)
        except TransportError as exc:
            return _unavailable("subscriptions", self.mode, exc.code, exc.evidence, {"rc": rc, "deployer": deployer})
        try:
            data = _data(response)
            raw_subscriptions = data.get("subscriptions", data.get("filters"))
            subscriptions = [_normalize_subscription(item) for item in require_list(raw_subscriptions, "subscriptions")]
            deployer_reported = "deployerSubscriptions" in data or "deployer_subscriptions" in data
            raw_deployer = data.get("deployerSubscriptions", data.get("deployer_subscriptions", []))
            deployer_subscriptions = [_normalize_subscription(item) for item in require_list(raw_deployer, "deployer subscriptions")]
            diagnostic_verdict = _aliased_verdict(response, "list_subscriptions")
        except CanonicalError:
            return _unavailable("subscriptions", self.mode, "MALFORMED_MCP_RESPONSE", evidence, {"rc": rc, "deployer": deployer})
        normalized = {
            "rc": rc,
            "deployer": deployer,
            "deployer_check": ("checked" if deployer_reported else "not-reported-by-mcp") if deployer else "not-configured",
            "diagnostic_verdict": diagnostic_verdict,
            "expected_filter": normalized_expected,
            "subscriptions": subscriptions,
            "deployer_subscriptions": deployer_subscriptions,
        }
        findings: list[dict[str, str]] = []
        diagnostic = _diagnostic_finding(diagnostic_verdict, "OK_SUBSCRIPTIONS", "SUBSCRIPTIONS_DIAGNOSTIC_FAILED")
        if diagnostic is not None:
            findings.append(diagnostic)
        if data.get("subscriptionsTruncated") is True:
            findings.append(finding("SUBSCRIPTIONS_TRUNCATED", "UNAVAILABLE", "MCP truncated the subscription list; absence of a filter is not established"))
        active = [item for item in subscriptions if item["active"]]
        if not active:
            findings.append(finding("NO_ACTIVE_SUBSCRIPTION", "FAIL", "RC has no active subscription"))
        if deployer and not deployer_reported:
            findings.append(finding("DEPLOYER_CHECK_NOT_REPORTED", "WARN", "MCP did not return deployer-EOA subscriptions; the EOA check was not performed"))
        if any(item["active"] for item in deployer_subscriptions):
            findings.append(finding("DEPLOYER_EOA_SUBSCRIPTION", "FAIL", "deployer EOA owns an active subscription instead of the RC"))
        elif deployer_subscriptions:
            findings.append(finding("DEPLOYER_EOA_HISTORY", "WARN", "deployer EOA has inactive subscription history"))
        seen = set()
        duplicate = False
        for item in active:
            identity = (item["origin_chain_id"], item["origin_contract"], *item["topics"])
            if identity in seen:
                duplicate = True
            seen.add(identity)
            if any(topic == ZERO_HASH for topic in item["topics"]):
                findings.append(finding("ZERO_TOPIC_WILDCARD", "FAIL", "zero topic is not the Omni wildcard sentinel"))
        if duplicate:
            findings.append(finding("DUPLICATE_ACTIVE_SUBSCRIPTION", "WARN", "duplicate active subscriptions can produce duplicate billed reactions"))
        if normalized_expected is not None:
            def matches(item: dict[str, Any]) -> bool:
                for key, wanted in normalized_expected.items():
                    observed = item["topics"][int(key[-1])] if key.startswith("topic") else item[key]
                    if observed != wanted:
                        return False
                return True
            if any(matches(item) and not item["active"] for item in subscriptions):
                findings.append(finding("SUBSCRIPTION_INACTIVE", "FAIL", "expected filter is present but inactive"))
            if not any(matches(item) for item in active):
                findings.append(finding("EXPECTED_FILTER_NOT_ACTIVE", "FAIL", "no active RC subscription matches every expected filter field"))
        return _result("subscriptions", self.mode, normalized, evidence, findings)

    def health(self, rc: str) -> dict[str, Any]:
        rc = validate_address(rc, "RC address")
        try:
            response, evidence = self.mcp.call("get_rc_health", {"network": "lasna", "rc": rc})
        except TransportError as exc:
            return _unavailable("health", self.mode, exc.code, exc.evidence, {"rc": rc})
        try:
            data = _data(response)
            account = _optional_object(data, "account")
            subscriptions = _optional_object(data, "subscriptions")
            revert_rate = _optional_object(data, "revertRate")
            # Live MCP shape nests account{debt,reserves,balance}, subscriptions{total,active} and revertRate{reverts};
            # the flat names remain accepted.
            debt = _flat_or_nested_int(data, account, "debt")
            reserves = _flat_or_nested_int(data, account, "reserves")
            balance = _flat_or_nested_int(data, account, "balance")
            active = _optional_chain_int(data, "activeSubscriptionCount")
            if active is None and isinstance(data.get("activeSubscriptions"), int) and not isinstance(data.get("activeSubscriptions"), bool):
                active = parse_chain_int(data["activeSubscriptions"], "activeSubscriptions")
            nested_active = _optional_chain_int(subscriptions, "active")
            if active is not None and nested_active is not None and active != nested_active:
                raise CanonicalError("flat and nested active subscription counts disagree")
            if active is None:
                active = nested_active
            payment_failures = require_list(data.get("paymentFailures", []), "payment failures", maximum=1000)
            react_reverts = require_list(data.get("reactReverts", []), "react reverts", maximum=1000)
            live_reverts = _optional_chain_int(revert_rate, "reverts")
            supplied_pay = _optional_bool(data, "canPay")
            supplied_react = _optional_bool(data, "canReact")
            diagnostic_verdict = _aliased_verdict(response, "get_rc_health")
        except CanonicalError:
            return _unavailable("health", self.mode, "MALFORMED_MCP_RESPONSE", evidence, {"rc": rc})
        can_pay = supplied_pay
        if can_pay is None:
            if (debt is not None and debt > 0) or reserves == 0:
                can_pay = False
            elif debt == 0 and reserves is not None and reserves > 0:
                can_pay = True
        can_react = supplied_react
        if can_react is None:
            if can_pay is False or active == 0:
                can_react = False
            elif can_pay is True and active is not None and active > 0:
                can_react = True
        normalized = {
            "rc": rc,
            "diagnostic_verdict": diagnostic_verdict,
            "debt": debt,
            "reserves": reserves,
            "balance": balance,
            "active_subscription_count": active,
            "can_pay": can_pay,
            "can_react": can_react,
            "payment_failure_count": len(payment_failures),
            "react_revert_count": len(react_reverts) if live_reverts is None else live_reverts,
        }
        findings: list[dict[str, str]] = []
        diagnostic = _diagnostic_finding(diagnostic_verdict, "OK_HEALTH", "HEALTH_DIAGNOSTIC_FAILED")
        if diagnostic is not None:
            findings.append(diagnostic)
        if debt is None or reserves is None:
            findings.append(finding("HEALTH_FIELDS_UNAVAILABLE", "UNAVAILABLE", "debt or reserves were not returned; balance is not a reserve substitute"))
        if active is None:
            findings.append(finding("ACTIVE_SUBSCRIPTION_COUNT_UNKNOWN", "UNAVAILABLE", "active subscription count is unavailable"))
        if can_pay is None:
            findings.append(finding("PAY_CAPABILITY_UNKNOWN", "UNAVAILABLE", "RC payment capability is unknown"))
        elif can_pay is False:
            findings.append(finding("CANNOT_PAY", "FAIL", "RC cannot pay for Reactive execution"))
        if can_react is None:
            findings.append(finding("REACT_CAPABILITY_UNKNOWN", "UNAVAILABLE", "RC reaction capability is unknown"))
        elif can_react is False:
            findings.append(finding("CANNOT_REACT", "FAIL", "RC cannot react now"))
        if debt is not None and debt > 0:
            findings.append(finding("REACTIVE_DEBT", "FAIL", "positive debt stops Reactive execution"))
        if reserves == 0:
            findings.append(finding("NO_REACTIVE_RESERVES", "FAIL", "RC has no usable Reactive reserves"))
        if active == 0:
            findings.append(finding("HEALTH_NO_ACTIVE_SUBSCRIPTION", "FAIL", "health check reports no active subscriptions"))
        if supplied_pay is True and debt is not None and debt > 0:
            findings.append(finding("HEALTH_INCONSISTENT", "FAIL", "MCP canPay contradicts positive debt"))
        if payment_failures:
            findings.append(finding("PAYMENT_FAILURE_HISTORY", "WARN", "payment failures were observed in the health lookback"))
        if react_reverts or live_reverts:
            findings.append(finding("REACT_REVERT_HISTORY", "WARN", "react reverts were observed in the health lookback"))
        return _result("health", self.mode, normalized, evidence, findings)

    def trace_reactive(self, tx_hash: str, *, expected: dict[str, Any] | None = None) -> dict[str, Any]:
        tx_hash = validate_hash32(tx_hash, "Reactive transaction hash")
        normalized_expected = None if expected is None else normalize_expected_filter(expected)
        try:
            response, evidence = self.mcp.call("trace_reactive_tx", {"network": "lasna", "txHash": tx_hash})
        except TransportError as exc:
            return _unavailable("trace-reactive", self.mode, exc.code, exc.evidence, {"reactive_transaction_hash": tx_hash})
        try:
            data = _data(response)
            origin = _normalize_origin(data.get("origin", data.get("triggeringLog")))
            callbacks = _normalize_callbacks(data.get("callbacks", data.get("callbackRequests", [])))
            react_succeeded = _optional_bool(data, "reactSucceeded")
            diagnostic_verdict = _diagnostic_verdict(response)
        except CanonicalError:
            return _unavailable("trace-reactive", self.mode, "MALFORMED_MCP_RESPONSE", evidence, {"reactive_transaction_hash": tx_hash})
        normalized = {
            "reactive_transaction_hash": tx_hash,
            "origin": origin,
            "callbacks": callbacks,
            "react_succeeded": react_succeeded,
            "diagnostic_verdict": diagnostic_verdict,
            "expected_filter": normalized_expected,
        }
        findings: list[dict[str, str]] = []
        if normalized_expected is not None:
            policy_finding = event_policy_finding(
                normalized_expected,
                None if origin is None else origin["chain_id"],
                None if origin is None else origin["contract"],
                None if origin is None else origin["topics"],
            )
            if policy_finding is not None:
                findings.append(policy_finding)
        diagnostic = _diagnostic_finding(diagnostic_verdict, "OK_TRACE", "REACTIVE_EXECUTION_FAILED")
        if diagnostic is not None:
            if diagnostic_verdict == "CALLBACK_PENDING":
                findings.append(finding("REACTIVE_TRACE_PENDING", "WARN", "Reactive trace reports a pending callback relation"))
            else:
                findings.append(diagnostic)
        if react_succeeded is False:
            if "REACTIVE_EXECUTION_FAILED" not in {item["code"] for item in findings}:
                findings.append(finding("REACTIVE_EXECUTION_FAILED", "FAIL", "Reactive execution or trace reports failure"))
        elif react_succeeded is None:
            findings.append(finding("REACT_EXECUTION_UNKNOWN", "WARN", "Reactive trace does not establish whether react succeeded"))
        if origin is None:
            findings.append(finding("ORIGIN_IDENTITY_UNKNOWN", "WARN", "Reactive trace did not provide a complete origin identity"))
        if origin is None or origin["block_hash"] is None:
            findings.append(finding("ORIGIN_BLOCK_HASH_UNAVAILABLE", "UNAVAILABLE", "Reactive trace requires the origin source block hash"))
        if origin is not None:
            findings.extend(source_evidence_findings(
                origin["source_evidence"], origin["transaction_hash"], origin["log_index"], origin["block_hash"], origin,
            ))
        if not callbacks:
            findings.append(finding("CALLBACK_NOT_RECORDED", "WARN", "no callback is recorded; this is not proof of callback failure"))
        elif any(item["status"] in {"failed", "reverted", "failure"} for item in callbacks):
            findings.append(finding("CALLBACK_FAILED", "FAIL", "a recorded destination callback failed"))
        elif any(item["status"] not in {"success", "delivered", "applied"} or item["transaction_hash"] is None for item in callbacks):
            findings.append(finding("CALLBACK_DELIVERY_UNKNOWN", "WARN", "a callback request has no proven successful destination receipt"))
        return _result("trace-reactive", self.mode, normalized, evidence, findings)

    def trace_origin(
        self,
        chain_id: int,
        tx_hash: str,
        log_index: int,
        *,
        rc: str | None = None,
        expected: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        chain_id = parse_chain_int(chain_id, "origin chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
        normalized_expected = None if expected is None else normalize_expected_filter(expected)
        tx_hash = validate_hash32(tx_hash, "origin transaction hash")
        log_index = parse_chain_int(log_index, "origin log index", maximum=MAX_SAFE_CHAIN_ID)
        rc = None if rc is None else validate_address(rc, "RC address")
        arguments: dict[str, Any] = {
            "network": "lasna",
            "originChainId": chain_id,
            "txHash": tx_hash,
            "logIndex": log_index,
        }
        if rc:
            arguments["rc"] = rc
        request_data = {
            "origin_chain_id": chain_id,
            "transaction_hash": tx_hash,
            "log_index": log_index,
            "rc": rc,
        }
        try:
            response, evidence = self.mcp.call("trace_origin_event", arguments)
        except TransportError as exc:
            return _unavailable("trace-origin", self.mode, exc.code, exc.evidence, request_data)
        try:
            data = _data(response)
            origin_event = _normalize_origin_event(data.get("originEvent", data.get("origin_event", data)))
            reactive_hashes, callbacks = _reactive_transactions(data)
            source_block = data.get("sourceBlockHash", data.get("source_block_hash"))
            source_block_hash = None if source_block is None else validate_hash32(source_block, "source block hash")
            source_block_number = data.get("sourceBlockNumber", data.get("source_block_number"))
            if source_block_number is not None:
                source_block_number = parse_chain_int(source_block_number, "source block number")
            source_timestamp = data.get("sourceTimestamp", data.get("source_timestamp"))
            if source_timestamp is not None:
                source_timestamp = parse_chain_int(
                    source_timestamp, "source timestamp", minimum=0, maximum=MAX_SAFE_CHAIN_ID,
                )
            source_finalized = _optional_bool(data, "sourceFinalized")
            source_evidence = normalize_source_evidence(_alias(data, "sourceEvidence", "source_evidence"))
            diagnostic_verdict = _diagnostic_verdict(response)
        except CanonicalError:
            return _unavailable("trace-origin", self.mode, "MALFORMED_MCP_RESPONSE", evidence, request_data)
        normalized = {
            **request_data,
            "reactive_transaction_hashes": reactive_hashes,
            "callbacks": callbacks,
            "source_block_hash": source_block_hash,
            "source_block_number": source_block_number,
            "source_timestamp": source_timestamp,
            "source_finalized": source_finalized,
            "source_evidence": source_evidence,
            "diagnostic_verdict": diagnostic_verdict,
            "expected_filter": normalized_expected,
            "origin_event": origin_event,
        }
        findings: list[dict[str, str]] = []
        if normalized_expected is not None:
            policy_finding = event_policy_finding(
                normalized_expected,
                None if origin_event is None else origin_event["chain_id"],
                None if origin_event is None else origin_event["contract"],
                None if origin_event is None else origin_event["topics"],
            )
            if policy_finding is not None:
                findings.append(policy_finding)
        if source_block_hash is None:
            findings.append(finding("ORIGIN_BLOCK_HASH_UNAVAILABLE", "UNAVAILABLE", "origin trace requires the source block hash"))
        findings.extend(source_evidence_findings(source_evidence, tx_hash, log_index, source_block_hash, origin_event))
        if source_evidence is not None:
            block = source_evidence["block"]
            if source_block_number is None:
                findings.append(finding("SOURCE_BLOCK_NUMBER_UNAVAILABLE", "UNAVAILABLE", "source block number is required"))
            elif source_block_number != block["number"]:
                findings.append(finding("SOURCE_BLOCK_MISMATCH", "FAIL", "trace source number differs from canonical block"))
            if source_timestamp is not None and source_timestamp != block["timestamp"]:
                findings.append(finding("SOURCE_TIMESTAMP_MISMATCH", "FAIL", "trace timestamp differs from canonical source block"))
        diagnostic = _diagnostic_finding(diagnostic_verdict, "OK_TRACE", "ORIGIN_TRACE_FAILED")
        if diagnostic is not None:
            if diagnostic_verdict == "CALLBACK_PENDING":
                findings.append(finding("ORIGIN_TRACE_PENDING", "WARN", "origin trace reports a pending callback relation"))
            else:
                findings.append(diagnostic)
        if not reactive_hashes:
            findings.append(finding("REACTIVE_TRANSACTION_NOT_RECORDED", "WARN", "no Reactive transaction is recorded for the origin log"))
        if not callbacks:
            findings.append(finding("CALLBACK_NOT_RECORDED", "WARN", "no callback is recorded; this is not proof of callback failure"))
        elif any(item["status"] in {"failed", "reverted", "failure"} for item in callbacks):
            findings.append(finding("CALLBACK_FAILED", "FAIL", "a recorded destination callback failed"))
        elif any(item["status"] not in {"success", "delivered", "applied"} or item["transaction_hash"] is None for item in callbacks):
            findings.append(finding("CALLBACK_DELIVERY_UNKNOWN", "WARN", "a callback request has no proven successful destination receipt"))
        if source_finalized is False:
            findings.append(finding("ORIGIN_NOT_FINAL", "WARN", "MCP reports that the origin event is not final"))
        elif source_finalized is None:
            findings.append(finding("ORIGIN_FINALITY_UNKNOWN", "UNAVAILABLE", "origin finality is not established by this diagnostic"))
        return _result("trace-origin", self.mode, normalized, evidence, findings)

    def decode_callback(
        self,
        *,
        reactive_tx_hash: str | None = None,
        payload: str | None = None,
        destination_chain_id: int,
        recipient: str,
        gas_limit: int,
        rc: str,
        function_signature: str,
        expected: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        normalized_expected = None if expected is None else normalize_expected_filter(expected)
        if (reactive_tx_hash is None) == (payload is None):
            raise CanonicalError("decode-callback requires exactly one Reactive transaction or payload")
        reactive_tx_hash = None if reactive_tx_hash is None else validate_hash32(reactive_tx_hash, "Reactive transaction hash")
        if payload is not None and (
            not isinstance(payload, str)
            or len(payload) > 200000
            or re.fullmatch(r"0x[0-9a-fA-F]*", payload) is None
        ):
            raise CanonicalError("callback payload must be bounded hexadecimal text")
        destination_chain_id = parse_chain_int(
            destination_chain_id, "destination chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID
        )
        recipient = validate_address(recipient, "callback recipient")
        gas_limit = parse_chain_int(gas_limit, "callback gas limit", minimum=0, maximum=MAX_SAFE_CHAIN_ID)
        rc = validate_address(rc, "RC address")
        if function_signature != KEEPER_FUNCTION_SIGNATURE:
            raise CanonicalError(f"callback function signature must be {KEEPER_FUNCTION_SIGNATURE}")
        request_data = {
            "reactive_transaction_hash": reactive_tx_hash,
            "payload": payload,
            "destination_chain_id": destination_chain_id,
            "recipient": recipient,
            "gas_limit": gas_limit,
            "rc": rc,
            "function_signature": function_signature,
        }
        arguments: dict[str, Any] = {
            "network": "lasna",
            "destinationChainId": destination_chain_id,
            "recipient": recipient,
            "gasLimit": gas_limit,
            "rc": rc,
        }
        if reactive_tx_hash is not None:
            arguments["reactiveTxHash"] = reactive_tx_hash
        else:
            arguments["payload"] = payload
        arguments["functionSignature"] = function_signature
        try:
            response, evidence = self.mcp.call("decode_callback", arguments)
        except TransportError as exc:
            return _unavailable("decode-callback", self.mode, exc.code, exc.evidence, request_data)
        try:
            data = _data(response)
            origin_event = _normalize_origin_event(data.get("originEvent", data.get("origin_event", data)))
            checks = data.get("checks", data)
            if not isinstance(checks, dict):
                raise CanonicalError("decode callback checks must be an object")
            diagnostic_verdict = _diagnostic_verdict(response)
            first_address = _optional_alias_bool(
                checks, "firstAddressSlotValid", "first_address_slot_valid", "firstAddressValid", "firstAddressSlot"
            )
            gas_valid = _optional_alias_bool(
                checks, "gasValid", "gas_valid", "gasLimitValid", "gas_limit_valid", "sufficientGas"
            )
            if gas_valid is None:
                within_bounds = _optional_alias_bool(checks, "gasLimitWithinBounds", "gas_limit_within_bounds")
                above_overhead = _optional_alias_bool(checks, "gasAboveProxyOverhead", "gas_above_proxy_overhead")
                if within_bounds is not None and above_overhead is not None:
                    gas_valid = within_bounds and above_overhead
            recipient_code = _optional_alias_bool(
                checks, "recipientHasCode", "recipient_has_code", "hasCode", "recipientCode"
            )
            sender_matches = _optional_alias_bool(
                checks,
                "callbackSenderMatchesRc", "callback_sender_matches_rc", "senderMatchesRc", "rcMatches",
            )
            debt_clear = _optional_alias_bool(
                checks, "destinationDebtClear", "destination_debt_clear", "debtClear", "notInDebt"
            )
            destination_debt = _optional_alias_chain(checks, "destinationDebt", "destination_debt", "debt")
            decoded_chain = _optional_alias_chain(data, "destinationChainId", "destination_chain_id")
            decoded_recipient = _optional_alias_address(data, "recipient", "callbackRecipient", "callback_recipient")
            decoded_rc = _optional_alias_address(data, "rc", "reactiveContract", "callbackSender", "callback_sender")
            decoded_gas = _optional_alias_chain(data, "gasLimit", "gas_limit")
        except CanonicalError:
            return _unavailable("decode-callback", self.mode, "MALFORMED_MCP_RESPONSE", evidence, request_data)
        normalized = {
            **request_data,
            "diagnostic_verdict": diagnostic_verdict,
            "first_address_slot_valid": first_address,
            "gas_valid": gas_valid,
            "recipient_has_code": recipient_code,
            "callback_sender_matches_rc": sender_matches,
            "destination_debt": destination_debt,
            "destination_debt_clear": debt_clear,
            "decoded_destination_chain_id": decoded_chain,
            "decoded_recipient": decoded_recipient,
            "decoded_rc": decoded_rc,
            "decoded_gas_limit": decoded_gas,
            "expected_filter": normalized_expected,
            "origin_event": origin_event,
        }
        findings: list[dict[str, str]] = []
        if normalized_expected is not None:
            policy_finding = event_policy_finding(
                normalized_expected,
                None if origin_event is None else origin_event["chain_id"],
                None if origin_event is None else origin_event["contract"],
                None if origin_event is None else origin_event["topics"],
            )
            if policy_finding is not None:
                findings.append(policy_finding)
        diagnostic = _diagnostic_finding(diagnostic_verdict, "OK_DECODE", "CALLBACK_DECODE_FAILED")
        if diagnostic is not None:
            findings.append(diagnostic)
        for value, unknown_code, invalid_code, message in (
            (first_address, "FIRST_ADDRESS_SLOT_UNKNOWN", "FIRST_ADDRESS_SLOT_INVALID", "first callback address slot"),
            (gas_valid, "CALLBACK_GAS_UNKNOWN", "CALLBACK_GAS_INVALID", "callback gas limit"),
            (recipient_code, "RECIPIENT_CODE_UNKNOWN", "RECIPIENT_CODE_MISSING", "recipient runtime code"),
            (sender_matches, "CALLBACK_SENDER_CHECK_UNKNOWN", "CALLBACK_SENDER_RC_MISMATCH", "callback sender/RC identity"),
        ):
            if value is None:
                findings.append(finding(unknown_code, "UNAVAILABLE", f"{message} check is unavailable"))
            elif value is False:
                findings.append(finding(invalid_code, "FAIL", f"{message} check failed"))
        if destination_debt is None:
            findings.append(finding("DESTINATION_DEBT_UNKNOWN", "UNAVAILABLE", "numeric destination debt is unavailable"))
        elif destination_debt != 0:
            findings.append(finding("DESTINATION_DEBT", "FAIL", "destination recipient is in debt"))
        if debt_clear is None:
            findings.append(finding("DESTINATION_DEBT_CLEAR_UNKNOWN", "UNAVAILABLE", "destination debt-clear check is unavailable"))
        elif debt_clear is False:
            findings.append(finding("DESTINATION_DEBT", "FAIL", "destination recipient is in debt"))
        for observed, wanted, code, message in (
            (decoded_chain, destination_chain_id, "DECODE_DESTINATION_CHAIN_MISMATCH", "decoded destination chain"),
            (decoded_recipient, recipient, "DECODE_RECIPIENT_MISMATCH", "decoded recipient"),
            (decoded_rc, rc, "DECODE_RC_MISMATCH", "decoded RC"),
            (decoded_gas, gas_limit, "DECODE_GAS_LIMIT_MISMATCH", "decoded gas limit"),
        ):
            if observed is None:
                findings.append(finding("DECODE_IDENTITY_UNAVAILABLE", "UNAVAILABLE", f"{message} is unavailable"))
            elif observed != wanted:
                findings.append(finding(code, "FAIL", f"{message} differs from the reviewed request"))
        return _result("decode-callback", self.mode, normalized, evidence, findings)

    def destination(self, chain_id: int, rpc_url: str, tx_hash: str) -> dict[str, Any]:
        chain_id = parse_chain_int(chain_id, "destination chain", minimum=1, maximum=MAX_SAFE_CHAIN_ID)
        tx_hash = validate_hash32(tx_hash, "destination transaction hash")
        rpc_url = validate_https_url(rpc_url)
        data: dict[str, Any] = {
            "chain_id": chain_id,
            "transaction_hash": tx_hash,
            "rpc_url": rpc_url,
            "receipt_status": None,
            "block_number": None,
            "block_hash": None,
            "block_timestamp": None,
            "canonical_block_hash": None,
            "latest_block_number": None,
            "latest_block_hash": None,
            "finalized_block_number": None,
            "finalized_block_hash": None,
            "finalized": None,
            "confirmations": None,
        }
        evidence: list[dict[str, Any]] = []
        findings: list[dict[str, str]] = []

        def call(method: str, params: list[Any]) -> Any:
            result, refs = self.rpc.call(rpc_url, method, params)
            evidence.extend(refs)
            return result

        try:
            observed_chain = parse_hex_quantity(call("eth_chainId", []), "destination chainId")
            if observed_chain != chain_id:
                findings.append(finding("DESTINATION_CHAIN_MISMATCH", "FAIL", "independent RPC chain ID does not match the requested destination"))
                return _result("destination", self.mode, data, evidence, findings)
            receipt = call("eth_getTransactionReceipt", [tx_hash])
            if receipt is None:
                return _unavailable("destination", self.mode, "DESTINATION_RECEIPT_MISSING", evidence, data)
            if not isinstance(receipt, dict):
                raise CanonicalError("destination receipt must be an object")
            if validate_hash32(receipt.get("transactionHash"), "receipt transaction hash") != tx_hash:
                findings.append(finding("DESTINATION_TX_MISMATCH", "FAIL", "receipt transaction hash differs from the request"))
                return _result("destination", self.mode, data, evidence, findings)
            block_number = parse_hex_quantity(receipt.get("blockNumber"), "receipt blockNumber")
            block_hash = validate_hash32(receipt.get("blockHash"), "receipt blockHash")
            status = parse_hex_quantity(receipt.get("status"), "receipt status")
            if status not in (0, 1):
                raise CanonicalError("receipt status must be zero or one")
            data.update({"receipt_status": status, "block_number": block_number, "block_hash": block_hash})
            if status == 0:
                findings.append(finding("DESTINATION_REVERTED", "FAIL", "destination transaction receipt status is reverted"))
            canonical = call("eth_getBlockByNumber", [hex(block_number), False])
            if not isinstance(canonical, dict):
                raise CanonicalError("canonical receipt block must be an object")
            canonical_number = parse_hex_quantity(canonical.get("number"), "canonical block number")
            canonical_hash = validate_hash32(canonical.get("hash"), "canonical block hash")
            canonical_timestamp = canonical.get("timestamp")
            if canonical_timestamp is not None:
                canonical_timestamp = parse_hex_quantity(canonical_timestamp, "canonical block timestamp")
            data["canonical_block_hash"] = canonical_hash
            data["block_timestamp"] = canonical_timestamp
            if canonical_number != block_number or canonical_hash != block_hash:
                findings.append(finding("DESTINATION_REORG", "FAIL", "receipt block hash is not canonical at its block number"))
            latest = call("eth_getBlockByNumber", ["latest", False])
            finalized = call("eth_getBlockByNumber", ["finalized", False])
            if not isinstance(latest, dict) or not isinstance(finalized, dict):
                raise CanonicalError("latest/finalized blocks must be objects")
            latest_number = parse_hex_quantity(latest.get("number"), "latest block number")
            latest_hash = validate_hash32(latest.get("hash"), "latest block hash")
            finalized_number = parse_hex_quantity(finalized.get("number"), "finalized block number")
            finalized_hash = validate_hash32(finalized.get("hash"), "finalized block hash")
            data.update({
                "latest_block_number": latest_number,
                "latest_block_hash": latest_hash,
                "finalized_block_number": finalized_number,
                "finalized_block_hash": finalized_hash,
            })
        except TransportError as exc:
            findings.append(finding(exc.code, "UNAVAILABLE", "independent destination RPC evidence is unavailable"))
            return _result("destination", self.mode, data, evidence, findings)
        except CanonicalError:
            findings.append(finding("MALFORMED_RPC_RESPONSE", "UNAVAILABLE", "independent destination RPC response is malformed"))
            return _result("destination", self.mode, data, evidence, findings)
        if canonical_number != block_number or canonical_hash != block_hash:
            if "DESTINATION_REORG" not in {item["code"] for item in findings}:
                findings.append(finding("DESTINATION_REORG", "FAIL", "receipt block hash is not canonical at its block number"))
        if latest_number < block_number:
            findings.append(finding("RECEIPT_BLOCK_AHEAD_OF_HEAD", "FAIL", "receipt block is ahead of the RPC latest block"))
        else:
            data["confirmations"] = latest_number - block_number + 1
        if finalized_number > latest_number:
            data["finalized"] = None
            findings.append(finding(
                "DESTINATION_HEAD_INCONSISTENT", "UNAVAILABLE",
                "finalized block is ahead of the latest block",
            ))
            return _result("destination", self.mode, data, evidence, findings)
        if finalized_number == latest_number and finalized_hash != latest_hash:
            data["finalized"] = None
            findings.append(finding(
                "DESTINATION_HEAD_INCONSISTENT", "UNAVAILABLE",
                "latest and finalized hashes differ at the same block number",
            ))
            return _result("destination", self.mode, data, evidence, findings)
        if finalized_number == block_number and finalized_hash != block_hash:
            findings.append(finding("FINALITY_CONFLICT", "FAIL", "finalized block conflicts with the receipt block hash"))
        data["finalized"] = finalized_number >= block_number and canonical_hash == block_hash
        if status == 0 and "DESTINATION_REVERTED" not in {item["code"] for item in findings}:
            findings.append(finding("DESTINATION_REVERTED", "FAIL", "destination transaction receipt status is reverted"))
        if not data["finalized"]:
            findings.append(finding("DESTINATION_NOT_FINAL", "WARN", "destination receipt is not at or below the finalized block"))
        return _result("destination", self.mode, data, evidence, findings)
