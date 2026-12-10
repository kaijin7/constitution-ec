from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import unittest

from scripts.provisions import BASE, A, Q2, Key, locate, OUT, generate


class ProvisionTests(unittest.TestCase):
    def test_sections_across_pages(self):
        pages = ["DISPOSICIONES TRANSITORIAS\nPrimera.-\nDISPOSICIONES GENERALES",
                 "Primera.-\nDISPOSICIÓN DEROGATORIA\nRÉGIMEN DE TRANSICIÓN",
                 "Art. 1.-\nDISPOSICIÓN FINAL"]
        got = locate(pages)
        self.assertEqual(got[Key(BASE, "DT", 1)], (1, 2))
        self.assertEqual(got[Key(Q2, "DG", 1)], (2, 1))
        self.assertEqual(got[Key(BASE, "RT", 1)], (3, 1))
        with self.assertRaises(ValueError):
            locate([pages[0], "Primera.-", *pages[1:]])
        with self.assertRaises(ValueError):
            locate(pages[:-1])

    def test_identity_and_evidence(self):
        rows = json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), len({(r["edition"], r["uid"]) for r in rows}))
        self.assertEqual(Counter(r["source"] for r in rows),
                         dict(cnc=33, presidencia=36, defensoria=35, ro449=6, ro508=4))
        self.assertNotEqual(Key(BASE, "DT", 2).uid(), Key(A, "DT", 2).uid())
        for r in rows:
            self.assertEqual(Key(r["instrument"], r["group"], r["ordinal"]).uid(), r["uid"])
            self.assertEqual(r["applicability"], "unknown")
            if r["source"] == "ro508":
                self.assertEqual(r["evidence"], "visual_proposal")
        if Path("data/normalized/cnc-geometric.json").exists():
            self.assertEqual(rows, generate())

    def test_referendum(self):
        src = json.loads(Path("data/manifests/ro180.json").read_text(encoding="utf-8"))
        pdf = Path("data/raw/ro180.pdf")
        if pdf.exists():
            self.assertEqual(sha256(pdf.read_bytes()).hexdigest(), src["sha256"])
        votes = src["pregunta_2"]
        self.assertEqual(votes["si"] + votes["no"], 9525888)
        self.assertEqual(f'{100 * votes["si"] / 9525888:.2f}', votes["porcentaje_si"])
