"""F15: review inbound links when the target, but not the origin, is explicitly affected."""
from __future__ import annotations

import json
from pathlib import Path
import re

UID = re.compile(r"EC\.CRE\.2008\.(?:RT\.)?ART\.[1-9][0-9]*\Z")


def audit(edges: list[tuple[str, str]], changed: list[str]) -> list[tuple[str, str]]:
    if not all(isinstance(s, str) and UID.fullmatch(s) for s in changed):
        raise ValueError("Expected canonical article IDs")
    if not all(isinstance(e, tuple) and len(e) == 2 and
               all(isinstance(s, str) and UID.fullmatch(s) for s in e) for e in edges):
        raise ValueError("Expected canonical edge IDs")
    affected = set(changed)
    return sorted({(o,t) for o,t in edges if t in affected and o not in affected})


def observed() -> dict:
    pilot = json.loads(Path("results/reference-pilot.json").read_text(encoding="utf-8"))
    edge = (pilot["origin"], pilot["target"])
    events = json.loads(Path("research/version-events.json").read_text(encoding="utf-8"))
    event = next(r for r in events if r["id"] == "E2011-Q4-Q5")
    mapping = {"RT20": "EC.CRE.2008.RT.ART.20",
               "179":"EC.CRE.2008.ART.179", "180":"EC.CRE.2008.ART.180",
               "181":"EC.CRE.2008.ART.181"}
    changed = [mapping[p] for p in event["provisions"]]
    return {"observed_event":event["id"],
            "unmodified_origins_review": audit([edge], changed),
            "hypothetical_179_only":audit([edge], [edge[1]]),
            "coverage_complete":False,
            "legal_status":"unresolved"}


if __name__ == "__main__":
    print(json.dumps(observed(), indent=2))
