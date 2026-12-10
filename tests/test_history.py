"""Pruebas de eventos y referencias sin inferir vigencia jurídica."""
import csv
import hashlib
import itertools
import json
import re
import unittest
from pathlib import Path


class HistoryTests(unittest.TestCase):
    def test_sources(self) -> None:
        rows = json.loads(Path("data/manifests/history-2024-2025.json").read_text(encoding="utf-8"))
        self.assertEqual({r["id"] for r in rows}, {"ro508", "ro554", "ro610", "ro142"})
        for r in rows:
            self.assertRegex(r["sha256"], r"^[a-f0-9]{64}$")
            p = Path("data/raw") / (r["id"] + ".pdf")
            if p.exists():
                with p.open("rb") as f:
                    self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), r["sha256"])

    def test_referendum(self) -> None:
        rows = json.loads(Path("research/referendum-2024.json").read_text(encoding="utf-8"))
        self.assertEqual([r["casillero"] for r in rows], list("ABCDE"))
        self.assertEqual([r["resultado"] for r in rows], ["aprobado"] * 3 + ["rechazado"] * 2)
        lean = Path("ConstitutionEC/Referendum.lean").read_text(encoding="utf-8")
        literal = lean.split("def results : List (Nat × Nat) :=", 1)[1].split("theorem results_2024", 1)[0]
        self.assertEqual([(int(a), int(b)) for a, b in re.findall(r"\((\d+),(\d+)\)", literal)],
                         [(r["yes"], r["no"]) for r in rows])
        for r in rows:
            self.assertEqual(r["yes"] > r["no"], r["resultado"] == "aprobado")
        for yes, no, pub, annex in itertools.product(range(6), range(6), (False, True), (False, True)):
            eligible = yes > no and pub and annex
            if yes <= no or not pub or not annex:
                self.assertFalse(eligible)

    def test_reference_pilot(self) -> None:
        p = json.loads(Path("results/reference-pilot.json").read_text(encoding="utf-8"))
        with Path("results/index.csv").open(encoding="utf-8", newline="") as f:
            indexed = {(r["source"], r["uid"]) for r in csv.DictReader(f)}
        self.assertIn((p["source"], p["origin"]), indexed)
        self.assertIn((p["source"], p["target"]), indexed)
        sources = json.loads(Path("data/manifests/cre.json").read_text(encoding="utf-8"))
        self.assertEqual(p["sha256"], next(r["sha256"] for r in sources if r["id"] == p["source"]))
        normalized = Path("data/normalized/presidencia.json")
        if normalized.exists():
            d = json.loads(normalized.read_text(encoding="utf-8"))
            self.assertEqual(d["sha256"], p["sha256"])
            self.assertRegex(d["pages"][p["page"]-1].splitlines()[p["line"]-1],
                             r"(?i)art.culo 179 de la Constituci.n enmendada")
        self.assertFalse(p["coverage_complete"])
        self.assertEqual(p["status"], "present_in_document")
