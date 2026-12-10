"""Candidate scan F01, not an authoritative parser or an error detector.

Only singular explicit Constitution references on one physical extracted line.
All occurrences are unreviewed; annotation and scope ambiguity remain possible.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Iterable

from pypdf import PdfReader

from corpus import BOUNDARIES, Entry, MANIFEST, acquire, extract, write_json


PATTERN = re.compile(
    r"\bart(?:ículo|iculo|\.)\s+(\d+)\s+de\s+(?:la|esta)\s+constituci[oó]n\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Candidate:
    source: str
    sha256: str
    page: int
    line: int
    column: int
    nearest_label: str
    proposed_target: str
    target_label_present: bool
    reviewed: bool = False
    legal_status: str = "unresolved"


def scan(source: str, fingerprint: str, pages: list[str],
         labels: Iterable[Entry]) -> list[Candidate]:
    entries = list(labels)
    by_position = {(e.page, e.line): e for e in entries}
    if len(by_position) != len(entries):
        raise ValueError("Ambiguous label positions")
    main_numbers = {e.number for e in entries if e.scope == "main"}
    current: Entry | None = None
    phase = 0
    result = []
    for page, text in enumerate(pages, 1):
        for line, raw in enumerate(text.splitlines(), 1):
            if raw.strip() in BOUNDARIES:
                if phase >= len(BOUNDARIES) or raw.strip() != BOUNDARIES[phase]:
                    raise ValueError("Unexpected section boundary")
                phase += 1
                current = None
                continue
            if (page, line) in by_position:
                current = by_position[page, line]
            if phase not in (1, 3) or current is None:
                continue
            for m in PATTERN.finditer(raw):
                target = int(m[1])
                result.append(Candidate(source, fingerprint, page, line,
                                        m.start() + 1, current.uid,
                                        f"EC.CRE.2008.ART.{target}",
                                        target in main_numbers))
    if phase != len(BOUNDARIES):
        raise ValueError("Incomplete section boundaries")
    return result


def generate() -> list[Candidate]:
    sources = json.loads(MANIFEST.read_text(encoding="utf-8"))
    with Path("results/index.csv").open(encoding="utf-8", newline="") as stream:
        index = list(csv.DictReader(stream))
    result = []
    for source in sources:
        if source["id"] == "ro449":
            continue
        reader = PdfReader(acquire(source, False))
        if len(reader.pages) != source["paginas"]:
            raise ValueError("Page count mismatch")
        pages = [p.extract_text() for p in reader.pages]
        entries = extract(pages, source["sha256"])
        expected = [(e.uid, e.page, e.line) for e in entries]
        observed = [(r["uid"], int(r["page"]), int(r["line"])) for r in index
                    if r["source"] == source["id"]]
        if expected != observed:
            raise ValueError("Index mismatch")
        result.extend(scan(source["id"], source["sha256"], pages, entries))
    return result


def main(check: bool) -> None:
    rows = [asdict(r) for r in generate()]
    path = Path("results/reference-candidates.json")
    if check:
        if rows != json.loads(path.read_text(encoding="utf-8")):
            raise SystemExit("Reference candidate snapshot mismatch")
    else:
        write_json(path, rows)
    for source in sorted({r["source"] for r in rows}):
        group = [r for r in rows if r["source"] == source]
        print(source, len(group), "label_present", sum(r["target_label_present"] for r in group))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
