"""Check path overlap against an independent prefix-set oracle."""
import itertools
import json
import unittest
from pathlib import Path
from scripts.historical_impact import parse, overlaps, audit, generate, OUT


class PathImpactTests(unittest.TestCase):
    def test_prefix_oracle(self):
        roots=("EC.CRE.2008.ART.77","EC.CRE.2008.RT.ART.77",
               "EC.CRE.2008.ART.78","EC.CRE.2008-10-20.RO449.DT.29")
        suffixes=["",".NUM.1",".NUM.2",".PAR.1",".NUM.1.PAR.1",".NUM.1.LIT.1"]
        targets=[parse(r+s) for r,s in itertools.product(roots,suffixes)]
        for a,b in itertools.product(targets,repeat=2):
            def ancestors(t):
                return {(t.root,t.path[:i]) for i in range(len(t.path)+1)}
            expected=(a.root,a.path) in ancestors(b) or (b.root,b.path) in ancestors(a)
            self.assertEqual(overlaps(a,b),expected)
        for bad in ("77","EC.CRE.2008.ART.0","EC.CRE.2008.ART.77.NUM.0",
                    "EC.CRE.2008.ART.77.1","EC.CRE.2008.ART.77.NUM.1x"):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_envelope_and_siblings(self):
        op=[{"target":"EC.CRE.2008.ART.180","action":"remove_last_paragraph"}]
        r=audit("EC.CRE.2008.ART.1","EC.CRE.2008.ART.180.NUM.3",op,True)
        self.assertEqual(r["status"],"target_only")
        self.assertEqual(r["target_matches"][0]["precision"],"parent_envelope")
        self.assertEqual(audit("x","y",op,False)["status"],"unknown")
        op=[{"target":"EC.CRE.2008.ART.77.NUM.9","action":"insert_after_first_paragraph"}]
        self.assertEqual(audit("EC.CRE.2008.ART.1","EC.CRE.2008.ART.77.NUM.11",op,True)["status"],"none_listed")
        self.assertEqual(audit("EC.CRE.2008.ART.1","EC.CRE.2008.ART.77",op,True)["status"],"target_only")

    def test_historical_report(self):
        r=generate()
        self.assertEqual(r,json.loads(OUT.read_text(encoding="utf-8")))
        self.assertEqual(r["combined"]["status"],"both")
        self.assertEqual([q["status"] for q in r["by_question"]],
                         ["none_listed","none_listed","none_listed","origin_only","target_only"])
        self.assertEqual(r["origin_introduced_by_question"],4)
        self.assertEqual(r["target_replaced_by_question"],5)
        self.assertEqual(r["excluded_editorial_observations"],6)
        self.assertFalse(r["coverage_complete"])
        self.assertIsNone(r["legal_boundary"])
