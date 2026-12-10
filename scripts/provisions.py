"""Inventario de rótulos. Nunca convierte la falta de una observación en derogación."""
import argparse
from dataclasses import dataclass, asdict
import json
from pathlib import Path
import re

ORDINALS = """primera segunda tercera cuarta quinta sexta séptima octava novena décima
undécima duodécima decimotercera decimocuarta decimoquinta decimosexta decimoséptima
decimoctava decimonovena vigésima vigesimoprimera vigesimosegunda vigesimotercera
vigesimocuarta vigesimoquinta vigesimosexta vigesimoséptima vigesimoctava
vigesimonovena trigésima""".split()
BASE = "CRE.2008-10-20.RO449"
Q2 = "Q2.2018-02-15.RO181"
A = "A.2024-05-09.RO554"
HEADINGS = {"DISPOSICIONES TRANSITORIAS": "DT", "DISPOSICIONES GENERALES": "DG",
            "DISPOSICIÓN DEROGATORIA": "DD", "RÉGIMEN DE TRANSICIÓN": "RT",
            "DISPOSICIÓN FINAL": "DF"}
OUT = Path("results/provisions.json")


@dataclass(frozen=True)
class Key:
    instrument: str
    group: str
    ordinal: int

    def uid(self) -> str:
        if self.ordinal < 1 or self.group not in HEADINGS.values() or not self.instrument:
            raise ValueError("Identidad inválida")
        return f"EC.{self.instrument}.{self.group}.{self.ordinal}"


def locate(pages: list[str]) -> dict[Key, tuple[int, int]]:
    """Solo para las tres ediciones fijadas. La cabecera persiste entre páginas."""
    group = ""
    sections: list[str] = []
    found: dict[Key, tuple[int, int]] = {}
    for page, text in enumerate(pages, 1):
        for line, raw in enumerate(text.splitlines(), 1):
            s = raw.strip()
            instrument = BASE
            if s in HEADINGS:
                group = HEADINGS[s]
                sections.append(group)
                if group not in ("DD", "DF"):
                    continue
                number = 1
            elif group in ("DT", "DG") and (m := re.match(r"^(\w+)\.-", s)):
                number = ORDINALS.index(m[1].casefold()) + 1
                if group == "DG":
                    if number not in (1, 2, 3):
                        raise ValueError("General sin procedencia revisada")
                    instrument = A if number == 3 else Q2
            elif group == "RT" and s.startswith("Art. 1.-"):
                number = 1
            else:
                continue
            k = Key(instrument, group, number)
            if k in found:
                raise ValueError(f"Duplicado dentro de un instrumento: {k}")
            found[k] = (page, line)
    if sections not in (["DT", "DD", "RT", "DF"], ["DT", "DG", "DD", "RT", "DF"]):
        raise ValueError("Fronteras no reconocidas")
    return found


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def generate() -> list[dict]:
    sources = {s["id"]: s["sha256"] for name in ("cre", "history-2024-2025")
               for s in load(f"data/manifests/{name}.json")}
    rows = []

    def emit(k: Key, src: str, page: int, line: int | None, basis: str) -> None:
        rows.append(dict(**asdict(k), uid=k.uid(), edition=sources[src], source=src,
                         page=page, line=line, evidence=basis, applicability="unknown"))

    for src in ("cnc", "presidencia", "defensoria"):
        fn = "cnc-geometric" if src == "cnc" else src
        data = load(f"data/normalized/{fn}.json")
        if data["sha256"] != sources[src]:
            raise ValueError(src)
        found = locate(data["pages"])
        if [k.ordinal for k in found if k.group == "DT"] != list(range(1, 31)):
            raise ValueError("Secuencia inesperada de transitorias")
        for k, (p, line) in found.items():
            basis = "editorial_attribution" if k.instrument == Q2 else "observed"
            emit(k, src, p, line, basis)
    for group, number, page in (("DT", 1, 74), ("DT", 2, 74), ("DT", 3, 74),
                                ("DD", 1, 77), ("RT", 1, 77), ("DF", 1, 80)):
        emit(Key(BASE, group, number), "ro449", page, None, "visual_original")
    # La versión del anexo de convocatoria precede a la proclamación del resultado.
    for group, number in (("DG", 3), ("DT", 2), ("DT", 3), ("DF", 1)):
        emit(Key(A, group, number), "ro508", 24, None, "visual_proposal")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    snapshot = json.dumps(generate(), ensure_ascii=False, indent=2) + "\n"
    if parser.parse_args().check:
        if OUT.read_text(encoding="utf-8") != snapshot:
            raise SystemExit("Inventario divergente")
    else:
        OUT.write_text(snapshot, encoding="utf-8", newline="\n")
