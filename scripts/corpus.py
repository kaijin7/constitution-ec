"""Inventario F06. Ejecutar desde la raíz. No publica textos ni corrige el PDF."""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Literal, TypedDict
from urllib.request import urlopen

from pypdf import PdfReader

MANIFEST = Path("data/manifests/cre.json")
LOCAL = Path("data/normalized")
Scope = Literal["main", "transition"]
EXPECTED: dict[Scope, int] = {"main": 444, "transition": 30}
BOUNDARIES = ("PREÁMBULO", "DISPOSICIONES TRANSITORIAS",
              "RÉGIMEN DE TRANSICIÓN", "DISPOSICIÓN FINAL")
LABEL = re.compile(r"^[aá]rt(?:[ií]culo)?(?:\.-?|\s)\s*([0-9]+|II)\.-", re.I)
# Equivalencias acotadas al hash, página PDF y rótulo. Ver RESEARCH.md.
CNC = "817fe3275cd82cf3448d568bb644570c312ff65dd537294859e86dc3a1d06b6c"
READINGS = {(CNC, 64, "Art. 3811.-"): 380, (CNC, 77, "Art. II.-"): 11}


class Source(TypedDict):
    id: str
    url: str
    sha256: str
    paginas: int


@dataclass(frozen=True)
class Entry:
    scope: Scope
    page: int
    line: int
    label: str
    number: int
    reviewed: bool

    @property
    def uid(self) -> str:
        prefix = "ART" if self.scope == "main" else "RT.ART"
        return f"EC.CRE.2008.{prefix}.{self.number}"


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def acquire(src: Source, download: bool) -> Path:
    path = Path("data/raw") / (src["id"] + ".pdf")
    if path.exists():
        data = path.read_bytes()
    elif download and src["url"].startswith("https://"):
        with urlopen(src["url"], timeout=60) as response:
            data = response.read(16 * 1024 * 1024)
    else:
        raise FileNotFoundError(f"{path} ausente. Reintenta con --download")
    if digest(data) != src["sha256"] or not data.startswith(b"%PDF-"):
        raise ValueError(f"Bytes no reconocidos para {path}. Revisar versión por separado.")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)
    return path


def extract(pages: list[str], fingerprint: str) -> list[Entry]:
    entries: list[Entry] = []
    phase = 0
    for page, text in enumerate(pages, 1):
        if not text.strip():
            raise ValueError(f"Página sin texto {page}")
        for line, raw in enumerate(text.splitlines(), 1):
            s = raw.strip()
            if s in BOUNDARIES:
                if phase >= len(BOUNDARIES) or s != BOUNDARIES[phase]:
                    raise ValueError(f"Límite ambiguo en p. {page}: {s}")
                phase += 1
                continue
            if phase not in (1, 3):
                continue
            m = LABEL.match(s)
            if not m:
                if re.match(r"^[aá]rt\.|^[aá]rt(?:[ií]culo)?\s+\d+[^.]{0,16}\.-", s, re.I):
                    raise ValueError(f"Rótulo no reconocido en {page}:{line}")
                continue
            key = (fingerprint, page, m[0])
            value = READINGS.get(key)
            if value is None:
                if not m[1].isdigit():
                    raise ValueError(f"Lectura sin verificar en {page}:{line}")
                value = int(m[1])
            entries.append(Entry("main" if phase == 1 else "transition",
                                 page, line, m[0], value, key in READINGS))
    if phase != len(BOUNDARIES):
        raise ValueError("Segmentación incompleta")
    return entries


def discrepancies(numbers: list[int], expected: int) -> list[dict[str, int | None]]:
    """Testigos posicionales, sin inferir inexistencia jurídica."""
    from itertools import zip_longest
    return [{"position": i, "expected": a, "observed": b}
            for i, (a, b) in enumerate(zip_longest(range(1, expected + 1), numbers), 1)
            if a != b]


def write_json(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def inventory(src: Source, path: Path) -> list[Entry]:
    reader = PdfReader(path)
    if len(reader.pages) != src["paginas"]:
        raise ValueError(f"Número de páginas inesperado en {path}")
    pages = [p.extract_text() for p in reader.pages]
    entries = extract(pages, src["sha256"])
    # Se conservan líneas y páginas tal como se extrajeron, incluidas notas y pies.
    write_json(LOCAL / f"{src['id']}.json", {
        "sha256": src["sha256"], "pages": pages,
        "labels": [dict(asdict(e), uid=e.uid) for e in entries],
    })
    return entries


def main(download: bool) -> None:
    sources: list[Source] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if [s["id"] for s in sources] != ["ro449", "cnc", "presidencia", "defensoria"]:
        raise ValueError("Inventario de fuentes inesperado")
    report: list[dict[str, object]] = []
    index: list[dict[str, object]] = []
    lean = ["import ConstitutionEC.Structure", "", "namespace ConstitutionEC",
            "set_option maxRecDepth 4096", "set_option maxHeartbeats 2000000", ""]
    for src in sources:
        path = acquire(src, download)
        if src["id"] == "ro449":
            continue  # Solo cotejo visual del facsímil.
        if src["id"] not in ("cnc", "presidencia", "defensoria"):
            raise ValueError("Fuente sin perfil de extracción")
        entries = inventory(src, path)
        for e in entries:
            index.append({"source": src["id"], "uid": e.uid, "page": e.page,
                          "line": e.line, "label": e.label, "reviewed": e.reviewed})
        for scope, count in EXPECTED.items():
            group = [e for e in entries if e.scope == scope]
            numbers = [e.number for e in group]
            diffs = discrepancies(numbers, count)
            name = f"{src['id']}_{scope}"
            report.append(dict(source=src["id"], sha256=src["sha256"], scope=scope,
                               labels=len(group), expected=count, deviations=len(diffs),
                               reviewed_readings=sum(e.reviewed for e in group),
                               first_page=group[0].page if group else None,
                               last_page=group[-1].page if group else None))
            write_json(LOCAL / f"{name}.deviations.json", diffs)
            lean.extend([
                f'def {name} : Inventory := ⟨"{src["sha256"]}", .{scope},',
                f'  {numbers}⟩',
                f'theorem check_{name} : flag {count} {name} = {str(bool(diffs)).lower()} := by',
                '  decide +kernel', '',
            ])
    lean.append("end ConstitutionEC")
    Path("ConstitutionEC/Snapshots.lean").write_text(
        "\n".join(lean) + "\n", encoding="utf-8", newline="\n")
    write_json(Path("results/coverage.json"), report)
    for file, rows in [("coverage", report), ("index", index)]:
        with Path(f"results/{file}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for r in report:
        print(r["source"], r["scope"], r["labels"], "desviaciones", r["deviations"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true")
    main(parser.parse_args().download)
