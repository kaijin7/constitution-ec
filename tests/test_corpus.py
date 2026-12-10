"""Todos los ejemplos inventados son sintéticos. Las regresiones usan metadatos."""
from __future__ import annotations

import csv
import json
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.corpus import BOUNDARIES, CNC, MANIFEST, Source, acquire, discrepancies, extract


def synthetic(label: str) -> list[str]:
    a, b, c, d = BOUNDARIES
    return [f"{a}\n{label}\n{b}\n{c}\nArt. 1.- sintético\n{d}"]


class Tests(unittest.TestCase):
    def test_scopes(self) -> None:
        a, b = extract(synthetic("Art. 1.- sintético"), "synthetic")
        self.assertEqual(a.number, b.number)
        self.assertNotEqual(a.uid, b.uid)

    def test_headings_fail_closed(self) -> None:
        for text in ("", "PREÁMBULO", "PREÁMBULO\nPREÁMBULO", "DISPOSICIÓN FINAL"):
            with self.assertRaises(ValueError):
                extract([text], "synthetic")

    def test_no_silent_repair(self) -> None:
        with self.assertRaises(ValueError):
            extract(synthetic("Art. II.-"), "synthetic")
        self.assertEqual(extract(synthetic("Art. 3811.-"), CNC)[0].number, 3811)
        with self.assertRaises(ValueError):
            extract(synthetic("Art. 8 bis.-"), "synthetic")

    def test_typography(self) -> None:
        for label in ("Art.- 16.-", "Árt. 16.-"):
            self.assertEqual(extract(synthetic(label), "synthetic")[0].number, 16)

    def test_hidden_duplicate(self) -> None:
        for label in ("ART. 1.-", "Artículo 1.-", "Art 1.-"):
            doc = synthetic(f"Art. 1.-\n{label}\nArt. 2.-")
            main = [e.number for e in extract(doc, "synthetic") if e.scope == "main"]
            self.assertEqual(main, [1, 1, 2])
            self.assertTrue(discrepancies(main, 2))

    def test_prose_reference(self) -> None:
        doc = synthetic("Art. 1.-\nartículo 10 de la ley")
        self.assertEqual(len(extract(doc, "synthetic")), 2)

    def test_mutations(self) -> None:
        original = list(range(1, 445))
        self.assertFalse(discrepancies(original, 444))
        for i in range(444):
            for mutation in (original[:i] + original[i + 1:],
                             original[:i] + [original[i]] + original[i:],
                             original[:i] + [999] + original[i + 1:]):
                self.assertTrue(discrepancies(mutation, 444))
        for i in range(443):
            changed = original.copy()
            changed[i:i+2] = reversed(changed[i:i+2])
            self.assertTrue(discrepancies(changed, 444))

    def test_bounded_equivalence(self) -> None:
        for length in range(5):
            for values in product(range(5), repeat=length):
                for n in range(5):
                    self.assertEqual(bool(discrepancies(list(values), n)),
                                     values != tuple(range(1, n + 1)))

    def test_reject_bad_download(self) -> None:
        src: Source = dict(id="bad", url="https://example.invalid", sha256="0"*64, paginas=1)
        with TemporaryDirectory() as temp, patch("scripts.corpus.Path", return_value=Path(temp)):
            (Path(temp) / "bad.pdf").write_bytes(b"%PDF-tampered")
            with self.assertRaises(ValueError):
                acquire(src, False)

    def test_evidence(self) -> None:
        sources = json.loads(MANIFEST.read_text(encoding="utf-8"))
        report = json.loads(Path("results/coverage.json").read_text(encoding="utf-8"))
        by_id = {s["id"]: s["sha256"] for s in sources}
        self.assertEqual(len(by_id), 4)
        self.assertEqual(len(report), 6)
        with Path("results/index.csv").open(encoding="utf-8", newline="") as f:
            index = list(csv.DictReader(f))
        self.assertEqual(len(index), 1422)
        lean = Path("ConstitutionEC/Snapshots.lean").read_text(encoding="utf-8")
        scopes = {"main": "EC.CRE.2008.ART.", "transition": "EC.CRE.2008.RT.ART."}
        pairs = {(s, t) for s in by_id if s != "ro449" for t in scopes}
        self.assertEqual({(r["source"], r["scope"]) for r in report}, pairs)
        for row in report:
            source, scope = row["source"], row["scope"]
            numbers = [int(e["uid"].split(".")[-1]) for e in index
                       if e["source"] == source and e["uid"].startswith(scopes[scope])]
            name = f"{source}_{scope}"
            self.assertIn(f'def {name} : Inventory := ⟨"{by_id[source]}", .{scope},\n'
                          f'  {numbers}⟩', lean)
            self.assertIn(f'theorem check_{name} : flag {row["expected"]} {name} = false', lean)
            self.assertEqual(len(numbers), row["labels"])
            self.assertEqual(row["sha256"], by_id[row["source"]])
            self.assertEqual(row["deviations"], 0)
            self.assertEqual(row["labels"], 444 if row["scope"] == "main" else 30)

    def test_handoff(self) -> None:
        base = Path("BASE.md").read_bytes()
        self.assertTrue(Path("CHECKPOINT.md").read_bytes().endswith(base))

    def test_rejected_evidence(self) -> None:
        sources = json.loads(MANIFEST.read_text(encoding="utf-8"))
        by_id = {s["id"]: s["sha256"] for s in sources}
        rejected = json.loads(Path("results/rejected.json").read_text(encoding="utf-8"))
        with Path("results/rejected.csv").open(encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.DictReader(f)),
                             [{k: str(v) for k, v in r.items()} for r in rejected])
        with Path("results/index.csv").open(encoding="utf-8", newline="") as f:
            reviewed = {r["uid"]: r for r in csv.DictReader(f) if r["reviewed"] == "True"}
        self.assertEqual(set(reviewed), {r["uid"] for r in rejected})
        for r in rejected:
            self.assertEqual(r["witness_sha256"], by_id["ro449"])
            self.assertEqual(r["sha256"], by_id["cnc"])
            self.assertEqual(r["observed"], reviewed[r["uid"]]["label"])
            self.assertEqual(r["verified_number"], int(r["uid"].split(".")[-1]))
