"""Extended candidate extraction: physical positions, no inferred legal status."""
from __future__ import annotations

import argparse
from bisect import bisect_right
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import re

from pypdf import PdfReader

from corpus import BOUNDARIES, Entry, MANIFEST, acquire, extract, write_json

MONTHS = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
          "agosto", "septiembre", "octubre", "noviembre", "diciembre")
DATE = re.compile(r"\b([0-9]{1,2})\s+de\s+(" + "|".join(MONTHS) +
                  r")\s+(?:de|del)\s+([0-9]{4})\b", re.I)
NUMBERS = r"[0-9]+(?:\s*(?:,\s*|\by\s+|\be\s+)[0-9]+)*"
REF = re.compile(
    r"\b(?:(?:artículo|articulo|art\.)\s+([0-9]+)"
    r"(?:\s*,?\s+numeral(?:es)?\s+(" + NUMBERS + r"))?"
    r"(?:\s*,?\s+literal(?:es)?\s+([a-z])\))?"
    r"|(?:artículos|articulos|arts\.)\s+(" + NUMBERS + r"))"
    r"\s+de\s+(?:esta|la)\s+constituci[oó]n\b", re.I)
NOTE = re.compile(r"^notas?\s*:", re.I)
FURNITURE = re.compile(r"^https?://|^todos los derechos reservados|^piense en el medio ambiente", re.I)


# A lexical exclusion gate, not a determination of constitutional identity.
# A named or historical qualification cannot silently become a main-2008 ID.
TITLE = re.compile(r"^\s+(?:de\s+la\s+rep[uú]blica(?:\s+del\s+ecuador)?|del\s+ecuador)\b", re.I)
QUALIFIER = re.compile(r"^\s+(?:de|del|pol[ií]tica|federal|hist[oó]rica|anterior|derogada|[0-9]{4})\b", re.I)

def constitutional_candidate(tail: str) -> bool:
    """Only excludes explicit ambiguous qualifiers in this narrow grammar.
    Ordinary unqualified references remain candidates, not resolved identities.
    """
    title = TITLE.match(tail)
    rest = tail[title.end():] if title else tail
    return QUALIFIER.match(rest) is None

def invalid_date(year: int, month: int, day: int) -> bool:
    if year < 1 or not 1 <= month <= 12 or day < 1:
        return True
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    limits = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    return day > limits[month - 1]


@dataclass(frozen=True)
class Block:
    page: int
    first_line: int
    lines: tuple[str, ...]
    nearest_label: str | None
    context: str

    def position(self, offset: int) -> tuple[int, int]:
        starts = [0]
        for line in self.lines[:-1]:
            starts.append(starts[-1] + len(line) + 1)
        i = bisect_right(starts, offset) - 1
        return self.first_line + i, offset - starts[i] + 1


def blocks(pages: list[str], entries: list[Entry]) -> list[Block]:
    by_position = {(e.page, e.line): e for e in entries}
    if len(by_position) != len(entries):
        raise ValueError("Ambiguous label positions")
    result: list[Block] = []
    current: Entry | None = None
    phase = 0
    note = False
    for page, text in enumerate(pages, 1):
        pending: list[str] = []
        first = 1
        def flush() -> None:
            if pending:
                result.append(Block(page, first, tuple(pending),
                                    current.uid if current else None,
                                    "marked_note" if note else "unclassified"))
                pending.clear()
        for i, raw in enumerate(text.splitlines(), 1):
            s = raw.strip()
            if s in BOUNDARIES:
                flush()
                if phase >= len(BOUNDARIES) or s != BOUNDARIES[phase]:
                    raise ValueError("Unexpected boundary")
                phase += 1
                current, note = None, False
                continue
            if (page, i) in by_position:
                flush()
                current, note = by_position[page, i], False
            if NOTE.match(s):
                flush()
                note = True
            if not s or FURNITURE.match(s):
                flush()
                continue
            if not pending:
                first = i
            pending.append(raw)
        flush()
    if phase != len(BOUNDARIES):
        raise ValueError("Incomplete boundaries")
    return result


def scan(source: str, fingerprint: str, pages: list[str], entries: list[Entry]):
    dates, refs = [], []
    main = {e.number for e in entries if e.scope == "main"}
    for block in blocks(pages, entries):
        text = "\n".join(block.lines)
        for pattern, output in ((DATE, dates), (REF, refs)):
            for match in pattern.finditer(text):
                first, col = block.position(match.start())
                last, end_col = block.position(match.end() - 1)
                if last - first > 2:
                    continue
                base = dict(source=source, sha256=fingerprint, page=block.page,
                            first_line=first, column=col, last_line=last, end_column=end_col,
                            nearest_label=block.nearest_label, context=block.context,
                            legal_status="unresolved")
                if pattern is DATE:
                    day, month, year = int(match[1]), MONTHS.index(match[2].lower()) + 1, int(match[3])
                    output.append(dict(base, year=year, month=month, day=day,
                                       calendar_invalid=invalid_date(year, month, day)))
                elif block.nearest_label is not None and constitutional_candidate(text[match.end():]):
                    article_ids = [int(match[1])] if match[1] else [int(x) for x in re.findall(r"[0-9]+", match[4])]
                    numerals = [int(x) for x in re.findall(r"[0-9]+", match[2] or "")]
                    # Literal scope is not resolved; numeral membership is not checked.
                    output.append(dict(base, articles=article_ids, numerals=numerals,
                                       literal=match[3].lower() if match[3] else None,
                                       article_labels_present=[n in main for n in article_ids]))
    return dates, refs


def generate():
    sources = json.loads(MANIFEST.read_text(encoding="utf-8"))
    with Path("results/index.csv").open(encoding="utf-8", newline="") as f:
        index = list(csv.DictReader(f))
    dates, refs = [], []
    for src in sources:
        if src["id"] == "ro449":
            continue
        reader = PdfReader(acquire(src, False))
        if len(reader.pages) != src["paginas"]:
            raise ValueError("Page count mismatch")
        pages = [p.extract_text() for p in reader.pages]
        entries = extract(pages, src["sha256"])
        actual = [(e.uid, e.page, e.line) for e in entries]
        expected = [(r["uid"], int(r["page"]), int(r["line"])) for r in index if r["source"] == src["id"]]
        if actual != expected:
            raise ValueError("Index mismatch")
        a, b = scan(src["id"], src["sha256"], pages, entries)
        dates.extend(a)
        refs.extend(b)
    return dates, refs


def main(check: bool) -> None:
    dates, refs = generate()
    for name, rows in (("date-candidates", dates), ("reference-extended", refs)):
        p = Path("results") / (name + ".json")
        if check:
            if json.loads(p.read_text(encoding="utf-8")) != rows:
                raise SystemExit("Snapshot mismatch: " + name)
        else:
            write_json(p, rows)
        print(name, len(rows), "marked_notes", sum(r["context"] == "marked_note" for r in rows))
    print("calendar_invalid", sum(r["calendar_invalid"] for r in dates))
    print("article_label_missing", sum(not all(r["article_labels_present"]) for r in refs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
