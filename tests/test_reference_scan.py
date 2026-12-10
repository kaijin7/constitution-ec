"""Conservative scan regressions, without redistributing legal text."""
import csv
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from corpus import extract
from reference_scan import scan


class ReferenceScanTests(unittest.TestCase):
    def test_synthetic_candidates(self):
        pages = ["PREÁMBULO\nArt. 1.- artículo 4 de la Constitución\n"
                 "Art. 2.- Artículo 1 de esta Constitución\n"
                 "artículos 1 y 2 de la Constitución\n"
                 "artículo 2 de la ley\n"
                 "artículo 2\nde la Constitución\n"
                 "DISPOSICIONES TRANSITORIAS\nartículo 1 de la Constitución\n"
                 "RÉGIMEN DE TRANSICIÓN\nArt. 1.- artículo 2 de la Constitución\n"
                 "DISPOSICIÓN FINAL\nartículo 3 de la Constitución"]
        entries = extract(pages, "synthetic")
        rows = scan("synthetic", "synthetic", pages, entries)
        self.assertEqual(len(rows), 3)
        self.assertEqual([r.target_label_present for r in rows], [False, True, True])
        self.assertTrue(rows[-1].nearest_label.endswith("RT.ART.1"))
        self.assertTrue(all(not r.reviewed and r.legal_status == "unresolved" for r in rows))

    def test_snapshot_traceability(self):
        rows = json.loads(Path("results/reference-candidates.json").read_text(encoding="utf-8"))
        sources = json.loads(Path("data/manifests/cre.json").read_text(encoding="utf-8"))
        fingerprints = {s["id"]: s["sha256"] for s in sources}
        with Path("results/index.csv").open(encoding="utf-8", newline="") as stream:
            indexed = {(r["source"], r["uid"]) for r in csv.DictReader(stream)}
        self.assertTrue(rows)
        locations = set()
        for r in rows:
            self.assertEqual(r["sha256"], fingerprints[r["source"]])
            self.assertIn((r["source"], r["nearest_label"]), indexed)
            self.assertEqual(r["target_label_present"], (r["source"], r["proposed_target"]) in indexed)
            key = (r["source"], r["page"], r["line"], r["column"])
            self.assertNotIn(key, locations)
            locations.add(key)
            self.assertFalse(r["reviewed"])
            self.assertEqual(r["legal_status"], "unresolved")
