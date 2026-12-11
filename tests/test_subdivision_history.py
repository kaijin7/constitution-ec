import unittest
from scripts.subdivision_history import generate,load,OUT,status
class SubdivisionHistoryTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        self.assertEqual(r["original_paths"],259)
        self.assertFalse(r["coverage_complete"])
        self.assertIsNone(r["legal_boundary"])
        self.assertFalse(r["certified_legal_error"])
        a,b,c,d=r["comparisons"]
        self.assertEqual(a["newly_listed"],[3,4,5])
        self.assertTrue(b["same_complete_labels"])
        self.assertIsNone(b["semantic_equivalence"])
        self.assertEqual(c["newly_listed"],[2])
        self.assertIsNone(c["no_longer_listed"])
        self.assertIsNone(d["same_complete_labels"])
        self.assertIsNone(d["no_longer_listed"])
        for o in r["original_observations"]:
            self.assertIsNone(o["legal_version"])
            self.assertFalse(o["coverage_complete"])
    def test_scope(self):
        g=load(OUT)["groups"]
        r="EC.CRE.2008.ART.179"
        self.assertEqual(status(g,"ro449",r,[],"PAR",3),"absent_in_reviewed_group")
        self.assertEqual(status(g,"ro490",r,[],"PAR",3),"confirmed_label")
        self.assertEqual(status(g,"ro490",r,[],"NUM",1),"absent_in_reviewed_group")
        r="EC.CRE.2008.ART.77"
        self.assertEqual(status(g,"ro490",r,[],"NUM",11),"express_amendment_target")
        self.assertEqual(status(g,"ro490",r,[],"NUM",14),"unknown")
        self.assertEqual(status(g,"ro490",r,[["NUM",9]],"PAR",1),"unknown")
        self.assertEqual(status(g,"ro490",r,[["NUM",9]],"PAR",2),"express_amendment_target")
        self.assertEqual(status(g,"ro449",r,[["NUM",9]],"PAR",2),"absent_in_reviewed_group")
        self.assertEqual(status(g,"ro490",r,[["NUM",7]],"LIT",1),"unknown")
    def test_no_overlap_not_equivalence(self):
        r=load(OUT)
        o=next(x for x in r["original_observations"] if x["target"]=="EC.CRE.2008.ART.181.NUM.1")
        self.assertTrue(any(e["event"]=="2011-Q5" for e in o["related_operations"]))
        a=next(x for x in r["original_observations"] if x["target"]=="EC.CRE.2008.ART.180.NUM.1")
        self.assertTrue(any(e["precision"]=="parent_envelope" for e in a["related_operations"]))
        self.assertIsNone(a["legal_version"])
