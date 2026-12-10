"""Bounded version selection under explicit reviewed coverage.

No documentary ledger row is automatically converted into a reviewed span.
"""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Span:
    version: str
    first: date
    last_exclusive: date
    known: date
    reviewed: bool


def select(complete: bool, spans: list[Span], day: date, as_of: date) -> tuple[str, str | None]:
    if type(complete) is not bool or any(type(s.reviewed) is not bool for s in spans):
        raise ValueError("Review flags must be boolean")
    if not complete or any(not s.reviewed or s.first >= s.last_exclusive or s.known > as_of
                           for s in spans):
        return "unknown", None
    active=[s for s in spans if s.first <= day < s.last_exclusive]
    if not active:
        return "none_in_reviewed_set", None
    if len(active)>1:
        return "overlap", None
    return "unique", active[0].version
