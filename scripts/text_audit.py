"""F07 repeated-token candidates in extracted text; never classify legal errors."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from pypdf import PdfReader

from corpus import MANIFEST, acquire, extract, write_json
from scan_extended import blocks

# Unicode letters, excluding digits and underscores. Only whitespace between repeats.
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)


def scan(source: str, sha: str, pages: list[str]):
    rows = []
    for block in blocks(pages, extract(pages, sha)):
        if block.nearest_label is None:
            continue
        text = "\n".join(block.lines)
        tokens = list(WORD.finditer(text))
        for a,b in zip(tokens, tokens[1:]):
            if a[0].casefold() != b[0].casefold() or not text[a.end():b.start()].isspace():
                continue
            first, col = block.position(a.start())
            last, end_col = block.position(b.end()-1)
            if last-first > 1:
                continue
            rows.append(dict(source=source, sha256=sha, page=block.page,
                             first_line=first, column=col, last_line=last,
                             end_column=end_col, nearest_label=block.nearest_label,
                             context=block.context, reviewed=False, legal_status="unresolved"))
    return rows


def generate():
    rows = []
    for s in json.loads(MANIFEST.read_text(encoding="utf-8")):
        if s["id"] == "ro449":
            continue
        reader = PdfReader(acquire(s, False))
        if len(reader.pages) != s["paginas"]:
            raise ValueError("Page count mismatch")
        rows.extend(scan(s["id"], s["sha256"], [p.extract_text() for p in reader.pages]))
    return rows


def main(check: bool):
    rows = generate()
    path = Path("results/text-repeat-candidates.json")
    if check:
        if rows != json.loads(path.read_text(encoding="utf-8")):
            raise SystemExit("Snapshot mismatch")
    else:
        write_json(path, rows)
    print("repeat_candidates", len(rows), "marked_notes", sum(r["context"] == "marked_note" for r in rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    main(p.parse_args().check)
