"""F10: closure of strict conjunctive prerequisites, not a reference graph."""
from __future__ import annotations

from typing import TypedDict, Literal


class Report(TypedDict):
    status: Literal["unknown", "evaluated"]
    reachable: list[int] | None
    blocked: list[int] | None
    witness: dict[int, int] | None
    legal_status: Literal["unresolved"]


def audit(prereqs: dict[int, list[int]], seeds: list[int], complete: bool) -> Report:
    if type(complete) is not bool or not isinstance(prereqs, dict) or not isinstance(seeds, list):
        raise ValueError("Invalid graph")
    def natural(n: object) -> bool:
        return type(n) is int and n >= 0
    if not all(natural(n) for n in prereqs) or not all(natural(n) for n in seeds):
        raise ValueError("Node IDs must be natural numbers")
    nodes = set(prereqs)
    if len(set(seeds)) != len(seeds) or not set(seeds) <= nodes:
        raise ValueError("Unknown or duplicated seed")
    for deps in prereqs.values():
        if not isinstance(deps, list) or not all(natural(d) for d in deps):
            raise ValueError("Invalid prerequisite list")
        if len(set(deps)) != len(deps) or not set(deps) <= nodes:
            raise ValueError("Unknown or duplicated prerequisite")
    if not complete:
        return {"status":"unknown", "reachable":None, "blocked":None,
                "witness":None, "legal_status":"unresolved"}
    # Repeated closure: at most |nodes| productive rounds.
    reached = set(seeds)
    while True:
        added = {n for n in nodes - reached if set(prereqs[n]) <= reached}
        if not added:
            break
        reached |= added
    blocked = nodes - reached
    witness = {n: min(set(prereqs[n]) & blocked) for n in sorted(blocked)}
    return {"status":"evaluated", "reachable":sorted(reached), "blocked":sorted(blocked),
            "witness":witness, "legal_status":"unresolved"}
