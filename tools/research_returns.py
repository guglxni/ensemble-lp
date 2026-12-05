"""Deterministic offline LP accounting for pre-marked research samples.

Inputs are decimal strings in one declared numeraire. This tool does not supply
prices, infer missing cash-flow marks or decide whether evidence is finalized.
"""
from __future__ import annotations

import argparse
import json
import re
from decimal import Decimal, localcontext
from pathlib import Path


def decimal(value: str) -> Decimal:
    if not isinstance(value, str) or len(value) > 100 or not re.fullmatch(r"-?\d+(?:\.\d+)?", value):
        raise ValueError("expected a bounded plain decimal string")
    return Decimal(value)


def time_weighted_return(windows: list[dict]) -> Decimal | None:
    """Chain windows whose start is valued after flow and whose end is valued before flow."""
    if not windows:
        return None
    linked = Decimal(1)
    prior = None
    with localcontext() as ctx:
        ctx.prec = 80
        for window in windows:
            start, end = window["start"], window["end"]
            if type(start) is not int or type(end) is not int or start >= end or (prior is not None and prior != start):
                raise ValueError("valuation intervals must be ordered, contiguous UTC seconds")
            if window["postFlowNav"] is None or window["preFlowNav"] is None:
                return None
            opening, closing = decimal(window["postFlowNav"]), decimal(window["preFlowNav"])
            if opening <= 0 or closing < 0:
                return None
            linked *= closing / opening
            prior = end
        return linked - 1


def pool_markout(amounts: list[str], decimals: list[int], marks: list[str | None]) -> Decimal | None:
    """Positive raw deltas are paid by the pool. Marks are quote per whole token."""
    if len(amounts) != 2 or len(decimals) != 2 or len(marks) != 2:
        raise ValueError("markout requires exactly two token amounts, precisions and marks")
    if any(type(n) is not int or not 0 <= n <= 36 for n in decimals):
        raise ValueError("invalid token precision")
    if any(mark is None for mark in marks):
        return None
    with localcontext() as ctx:
        ctx.prec = 80
        result = Decimal(0)
        for amount, precision, mark in zip(amounts, decimals, marks):
            raw, price = decimal(amount), decimal(mark)
            if raw != raw.to_integral_value() or price <= 0:
                raise ValueError("markout requires atomic integer amounts and positive marks")
            result -= raw.scaleb(-precision) * price
        return result


def report(document: dict) -> dict:
    revision = document["sourceRevision"]
    numeraire = document["numeraire"]
    if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("report requires the exact source revision")
    if not isinstance(numeraire, str) or not numeraire.strip():
        raise ValueError("declare one numeraire")
    result = time_weighted_return(document["windows"])
    markouts = []
    identities = set()
    for swap in document.get("swaps", []):
        identity = swap["identity"]
        horizon = swap["horizonSeconds"]
        if type(horizon) is not int or not 0 < horizon < 2**32:
            raise ValueError("markout horizon must be positive whole seconds")
        if not isinstance(identity, str) or not identity or (identity, horizon) in identities:
            raise ValueError("duplicate or missing swap and horizon identity")
        identities.add((identity, horizon))
        value = pool_markout(swap["amounts"], swap["decimals"], swap["marks"])
        markouts.append({"identity": identity, "horizonSeconds": horizon, "value": None if value is None else str(value)})
    return {"schema": 1, "sourceRevision": revision, "numeraire": numeraire,
            "timeWeightedReturn": None if result is None else str(result),
            "windows": len(document["windows"]), "markouts": markouts}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(json.loads(args.manifest.read_text())), indent=2))


if __name__ == "__main__":
    main()
