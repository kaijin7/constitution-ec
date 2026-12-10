"""Control local completo de manifiestos. No descarga ni redistribuye fuentes."""
import hashlib
import json
from pathlib import Path
import re


def audit(root: Path) -> int:
    index: dict[str, str] = {}
    for manifest in sorted((root / "manifests").glob("*.json")):
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for row in data if isinstance(data, list) else [data]:
            key = row["id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", key) or key in index:
                raise ValueError(f"Identificador ambiguo en {manifest.name}: {key}")
            index[key] = row["sha256"]
    raw = root / "raw"
    files = {p.stem for p in raw.glob("*.pdf")}
    if not index or files != set(index):
        raise ValueError(f"Inventario divergente: {sorted(files ^ set(index))}")
    for key, expected in index.items():
        with (raw / f"{key}.pdf").open("rb") as f:
            if f.read(5) != b"%PDF-":
                raise ValueError(f"Cabecera inválida: {key}")
            f.seek(0)
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"SHA-256 distinto: {key}")
    return len(index)


if __name__ == "__main__":
    print("PDF locales comprobados:", audit(Path("data")))
