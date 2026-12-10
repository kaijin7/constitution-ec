"""Localiza ventanas de cotejo. No desambigua ni reemplaza texto automáticamente."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from column_audit import CNC, PdfReader, collect, columns
from corpus import MANIFEST, acquire, write_json

OUT = Path("results/geometry-sites.json")


def verify_windows(sites: list[dict], review: dict, pages: list[str]) -> None:
    """Contrasta testigos puntuales. Nunca modifica el orden de otras líneas."""
    docs = {r["id"]: r["sha256"] for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    if any(review[k] != docs[k] for k in ("cnc", "ro449")):
        raise ValueError("Edición distinta del cotejo")
    pending = {s["id"]: s for s in sites}
    seen = set()
    for w in review["windows"]:
        group = [pending.pop(k) for k in w["sites"]]
        s = group[0]
        key = (s["page"], tuple(s["chunks"]))
        if key in seen or any((r["ro449_pdf"], r["column"], r["chunks"]) !=
                              (w["ro449_pdf"], w["column"], w["cnc_chunks"]) for r in group):
            raise ValueError("Ventana repetida o desalineada")
        seen.add(key)
        lines = pages[s["page"] - 1].splitlines()
        parts = [lines[i - 1].strip() for i in s["lines"]]
        kind = w["kind"]
        anchor = w["visual_anchor"]
        if (kind == "control") != (s["flags"] == ["control"]):
            raise ValueError("Control mal clasificado")
        if kind == "glyph":
            letter, left, right = parts
            if len(letter) != 1 or not letter.isalpha():
                raise ValueError("Glifo no aislado")
            probe = (left + letter + right).replace(" ", "")
        elif kind in ("control", "fragment"):
            probe = "".join(parts)
        elif kind == "damaged":
            continue
        else:
            raise ValueError(kind)
        if not anchor or anchor not in probe:
            raise ValueError(f"Testigo no reproducido en {s['id']}")
    if pending:
        raise ValueError("Faltan ventanas")


def controls(profiles: list[dict]) -> list[int]:
    # Orden pseudoaleatorio fijado antes de examinar los controles, sin reemplazo.
    pool = [r["page"] for r in profiles if not r["geometric_ambiguity"]]
    return sorted(pool, key=lambda p: sha256(f"{CNC}:control-v1:{p}".encode()).digest())[:5]


def generate(render: bool) -> list[dict]:
    docs = {r["id"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    cnc = PdfReader(acquire(docs["cnc"], False))
    ro = acquire(docs["ro449"], False)
    data = json.loads(Path("results/column-profile.json").read_text(encoding="utf-8"))
    if data["sha256"] != CNC:
        raise ValueError("Perfil de otra edición")
    sample = controls(data["pages"])
    sites = []
    for profile in data["pages"]:
        p = profile["page"]
        if not profile["geometric_ambiguity"] and p not in sample:
            continue
        rows, meta = columns(collect(cnc.pages[p-1]))
        if dict(page=p, **meta) != profile:
            raise ValueError(f"Cambio de perfil en página {p}")
        split = (meta["anchor_left"] + meta["anchor_right"]) / 2 + 60
        flags: dict[int, list[str]] = {}
        for i, (col, row) in enumerate(rows):
            if i and rows[i-1][0] == col and abs(row.y - rows[i-1][1].y) < 1.5:
                flags.setdefault(i, []).append("baseline")
            if abs(row.x - split) < 25:
                flags.setdefault(i, []).append("split")
        if p in sample:
            flags[len(rows)//4] = ["control"]
        for i, reasons in flags.items():
            col, row = rows[i]
            site = f"{p}-{i+1}"
            window = [(j, r) for j, (c, r) in enumerate(rows)
                      if c == col and abs(r.y - row.y) <= 5]
            sites.append(dict(id=site, page=p, column=col, x=round(row.x, 2),
                              y=round(row.y, 2), flags=reasons, ro449_pdf=p+1,
                              lines=[j+1 for j, _ in window],
                              chunks=[t.id for _, r in window for t in r.chunks]))
            if render:
                prefix = Path("tmp/pdfs") / site
                prefix.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["pdftoppm", "-singlefile", "-f", str(p+1), "-r", "108",
                                "-x", str(460 if col == 2 else 28),
                                "-y", str(max(0, round((842-row.y)*1.41)-103)),
                                "-W", "425", "-H", "380", "-png", str(ro), str(prefix)],
                               check=True)
                print(site, "|", " ".join(r.text for _, r in window)[:72])
    return sites


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sites = generate(args.render)
    local = json.loads(Path("data/normalized/cnc-geometric.json").read_text(encoding="utf-8"))
    if local["sha256"] != CNC:
        raise SystemExit("Extracción de otra edición")
    review = json.loads(Path("research/geometry-review.json").read_text(encoding="utf-8"))
    verify_windows(sites, review, local["pages"])
    if args.check:
        if sites != json.loads(OUT.read_text(encoding="utf-8")):
            raise SystemExit("Cambios de localización")
    else:
        write_json(OUT, sites)
