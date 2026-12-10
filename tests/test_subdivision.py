"""Pilot subdivision identity, evidence and conservative boundaries."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from subdivision_audit import candidates, generate, uid
from test_case_audit import source_index


class SubdivisionTests(unittest.TestCase):
    def test_boundaries(self):
        data={"labels":[{"page":1,"line":1,"uid":"EC.CRE.2008.ART.120"},
                        {"page":1,"line":5,"uid":"EC.CRE.2008.ART.441"}],
              "pages":["Art. 120.-\n1. text\nNota:\n2. quote\nArt. 441.-\n1. text\n"
                       "DISPOSICIONES TRANSITORIAS\n2. other"]}
        self.assertEqual([r["uid"] for r in candidates(data,"presidencia")],
                         [uid(120,1),uid(441,1)])
        self.assertTrue(all(r["status"]=="observed" for r in candidates(data,"presidencia")))

    def test_snapshot(self):
        sources=source_index()
        rows=json.loads(Path("results/subdivision-pilot.json").read_text(encoding="utf-8"))
        links=json.loads(Path("results/subdivision-reference-pilot.json").read_text(encoding="utf-8"))
        expected={uid(a,n) for a,count in ((11,9),(120,13),(180,3),(181,5),(436,10),(441,2))
                  for n in range(1,count+1)}
        self.assertEqual(len(rows),168)
        self.assertEqual(len({r["version_key"] for r in rows}),168)
        for row in rows:
            self.assertEqual(row["version_key"],row["sha256"]+":"+row["uid"])
        for source in ("ro449","cnc","presidencia","defensoria"):
            group=[r for r in rows if r["source"]==source]
            self.assertEqual({r["uid"] for r in group},expected)
            for r in group:
                self.assertEqual(r["sha256"],sources[source]["sha256"])
                self.assertLessEqual(r["page"],sources[source]["paginas"])
                self.assertEqual(r["status"],"confirmed" if source=="ro449" else "observed")
        self.assertEqual(len(links),6)
        self.assertEqual({r["target"] for r in links},{uid(120,6),uid(436,1),uid(436,6)})
        lookup={(r["source"],r["uid"]):r for r in rows}
        for r in links:
            self.assertEqual(r["target_status"],"observed")
            self.assertEqual(r["context"],"marked_note")
            self.assertEqual(r["legal_status"],"unresolved")
            self.assertEqual(r["target_page"],lookup[r["source"],r["target"]]["page"])
            self.assertTrue(r["original_label_confirmed"])
        lean=Path("ConstitutionEC/Subdivision.lean").read_text(encoding="utf-8")
        self.assertIn("numerals 120 13 ++ numerals 436 10 ++ numerals 441 2",lean)
        self.assertIn("numerals 11 9 ++ numerals 180 3 ++ numerals 181 5",lean)

    def test_local_reproduction(self):
        if all(Path(f"data/normalized/{s}.json").exists()
               for s in ("cnc-geometric","presidencia","defensoria")):
            rows,links=generate()
            self.assertEqual(rows,json.loads(Path("results/subdivision-pilot.json").read_text(encoding="utf-8")))
            self.assertEqual(links,json.loads(Path("results/subdivision-reference-pilot.json").read_text(encoding="utf-8")))
