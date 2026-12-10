"""F17 numeric what-if audit; no legal conclusion or implicit legal comparability."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Literal, TypedDict

Change = Literal["unknown", "unchanged", "newly_accepted", "newly_rejected"]


class Proposal(TypedDict):
    comparison_confirmed: bool
    old_threshold: int | None
    new_threshold: int | None
    available: int | None


class Report(TypedDict):
    change: Change
    changed_range: list[int] | None
    changed_count: int | None
    old_reachable: bool | None
    new_reachable: bool | None
    legal_status: Literal["unresolved"]


def validate(payload: object) -> Proposal:
    if not isinstance(payload, dict) or set(payload) != {
        "comparison_confirmed", "old_threshold", "new_threshold", "available"
    }:
        raise ValueError("Expected precisely the four proposal fields")
    c = payload["comparison_confirmed"]
    if type(c) is not bool:
        raise ValueError("comparison_confirmed must be boolean")
    def natural(key: str) -> int | None:
        value = payload[key]
        if value is None:
            return None
        if type(value) is not int or value < 0:
            raise ValueError(f"{key} must be null or a nonnegative integer")
        return value
    return {"comparison_confirmed": c, "old_threshold": natural("old_threshold"),
            "new_threshold": natural("new_threshold"), "available": natural("available")}


def audit(payload: object) -> Report:
    p = validate(payload)
    o, n, a = p["old_threshold"], p["new_threshold"], p["available"]
    if not p["comparison_confirmed"] or o is None or n is None or a is None:
        return {"change": "unknown", "changed_range": None, "changed_count": None,
                "old_reachable": None, "new_reachable": None, "legal_status": "unresolved"}
    old_effective, new_effective = min(o, a + 1), min(n, a + 1)
    change: Change = "unchanged"
    band = None
    count = 0
    if new_effective < old_effective:
        change = "newly_accepted"
        band = [n, min(a, o - 1)]
    elif old_effective < new_effective:
        change = "newly_rejected"
        band = [o, min(a, n - 1)]
    if band is not None:
        count = band[1] - band[0] + 1
    return {"change": change, "changed_range": band, "changed_count": count,
            "old_reachable": o <= a, "new_reachable": n <= a,
            "legal_status": "unresolved"}


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proposal", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.proposal.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        print(json.dumps(audit(payload), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Invalid proposal: {exc}\n")


if __name__ == "__main__":
    main()
