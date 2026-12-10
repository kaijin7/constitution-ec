"""F07 visual review traceability and F15 impact checks."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from corpus import extract
from text_audit import scan
from reference_impact import audit, observed
from test_case_audit import source_index


class TextImpactTests(unittest.TestCase):
    def test_repeat_boundaries(self):
        pages = ["PREÁMBULO\nArt. 1.- la la ley\n"
                 "ley\nley\nley, ley\n"
                 "Art. 2.- Art. 3 no no\n"
                 "DISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\n"
                 "Art. 1.- I I.\nDISPOSICIÓN FINAL"]
        rows = scan("synthetic", "synthetic", pages)
        self.assertEqual([(r["first_line"],r["last_line"]) for r in rows],
                         [(2,2),(2,3),(3,4),(4,5),(6,6),(9,9)])
        self.assertTrue(all(not r["reviewed"] for r in rows))

    def test_review_traceability(self):
        rows = json.loads(Path("results/text-repeat-candidates.json").read_text(encoding="utf-8"))
        reviews = json.loads(Path("results/text-repeat-review.json").read_text(encoding="utf-8"))
        key = lambda r: (r["source"], r["page"], r["first_line"] if "first_line" in r else r["line"])
        self.assertEqual({key(r) for r in rows}, {key(r) for r in reviews})
        self.assertEqual(len(rows),len(reviews))
        self.assertEqual(len(rows),6)
        sources = source_index()
        for r in rows:
            self.assertEqual(r["sha256"],sources[r["source"]]["sha256"])
        for r in reviews:
            self.assertFalse(r["legal_error"])
            self.assertEqual(r["classification"],"REJECTED")
            self.assertLessEqual(r["witness"]["page"],sources["ro449"]["paginas"])
        misassigned = next(r for r in rows if r["page"] == 22)
        corrected = next(r for r in reviews if r["page"] == 22)
        self.assertTrue(misassigned["nearest_label"].endswith(".82"))
        self.assertEqual(corrected["actual_uid"],"EC.CRE.2008.ART.77.NUM.11")
        self.assertTrue(corrected["scope_warning"])

    def test_reference_impact(self):
        r = observed()
        self.assertEqual(r["unmodified_origins_review"],[])
        self.assertEqual(r["hypothetical_179_only"],
                         [("EC.CRE.2008.RT.ART.20","EC.CRE.2008.ART.179")])
        self.assertFalse(r["coverage_complete"])
        a,b = r["hypothetical_179_only"][0]
        self.assertEqual(audit([(a,b),(a,b)],[b]),[(a,b)])
        self.assertEqual(audit([(a,b)],[a,b]),[])
        self.assertEqual(audit([(a,b)],["EC.CRE.2008.ART.20"]),[])
        with self.assertRaises(ValueError):
            audit([(a,b)],["179"])
