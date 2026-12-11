import unittest
from pathlib import Path
from scripts.competence_history import generate,load,OUT,permission,annotated_candidates

class CompetenceHistoryTests(unittest.TestCase):
    def test_snapshot(self):
        r=load(OUT)
        self.assertEqual(r["original_paths_added"],45)
        self.assertEqual(r["original_paths_total"],304)
        self.assertEqual(r["extended_candidate_counts"],{"cnc":664,"presidencia":665,"defensoria":665})
        self.assertEqual(r["termination_route_counts"],{"2018-Q2":2,"2018-CC":13})
        self.assertEqual(sum(len(x["targets"]) for x in r["amendments"]),16)
        self.assertEqual(sum(x["explicit_referendum_route"] for x in r["own_clauses"]),1)
        self.assertTrue(all(x["reviewed_end"] is None for x in r["amendments"]))
        self.assertFalse(r["certified_legal_error"])
        self.assertFalse(r["coverage_complete"])
    @unittest.skipUnless(all(Path("data/raw", name+".pdf").exists() and
                             Path("data/normalized", cache+".json").exists()
                             for name,cache in (("cnc","cnc-geometric"),("presidencia","presidencia"),("defensoria","defensoria"))),
                         "local source and cache not exported")
    def test_reproduce(self):self.assertEqual(generate(),load(OUT))
    def test_authorization(self):
        for a in ("plan","build","maintain"):
            for x in ("unknown","granted","denied"):
                result=permission(a,x)
                self.assertEqual(result=="express_condition_met",a in ("build","maintain") and x=="granted")
        with self.assertRaises(ValueError):permission("build",True)
    def test_annotated_not_ordinary(self):
        pages=["PREÁMBULO\nArt. 1.- texto\n1. texto\n2.- texto\n"
          "DISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\nArt. 1.- texto\nDISPOSICIÓN FINAL"]
        r=annotated_candidates("synthetic",pages,"h")
        self.assertEqual(len(r),1)
        self.assertEqual(r[0]["number"],2)
        self.assertEqual(r[0]["root"],"EC.CRE.2008.ART.1")
