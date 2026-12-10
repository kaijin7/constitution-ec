"""History ledger provenance and temporal conservatism."""
import json
from pathlib import Path
import unittest
from scripts.history_ledger import generate,query,related,OUT


class HistoryLedgerTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,json.loads(OUT.read_text(encoding="utf-8")))
        self.assertFalse(r["coverage_complete"])
        rows=r["operations"]
        self.assertEqual(len(rows),67)
        self.assertEqual(len({x["id"] for x in rows}),len(rows))
        for x in rows:
            self.assertIsNone(x["reviewed_start"])
            self.assertIsNone(x["reviewed_end"])
            self.assertEqual(x["application"],"unknown")
            self.assertTrue(x["sources"])
        self.assertEqual({x["target"] for x in rows if x["status"]=="rejected"},
            {"EC.CRE.2008.ART.422","EC.CRE.2008.ART.327"})
        self.assertEqual(len([x for x in rows if x["event"]=="2018-CC"]),13)

    def test_temporal_and_identity(self):
        r=generate()
        x=query(r,"EC.CRE.2008.ART.114")
        self.assertEqual([a["event"] for a in x["observations"]],["2015-ENM","2018-Q2","2018-Q2"])
        self.assertEqual(x["observations"][0]["declared_start"],"2017-05-24")
        self.assertIsNone(x["legal_version"])
        self.assertEqual(x["legal_selection"],"unknown")
        for day,expected in (("2017-05-23","before"),("2017-05-24","on_or_after")):
            p=query(r,"EC.CRE.2008.ART.114",at=day)
            self.assertEqual(p["observations"][0]["relative_to_declared_start"],expected)
            self.assertEqual(p["legal_selection"],"unknown")
        self.assertEqual(x["observations"][-1]["relation"],"effect_on_amending_provision")
        w=query(r,"EC.CRE.2008.ART.229")
        self.assertEqual([a["event"] for a in w["observations"]],["2015-ENM","2018-CC"])
        self.assertEqual(w["observations"][-1]["relation"],"effect_on_amending_provision")
        y=query(r,"EC.ENM.2015-12-21.RO653.ART.2")
        self.assertEqual([a["event"] for a in y["observations"]],["2015-ENM","2018-Q2"])
        z=query(r,"EC.CRE.2008.ART.327")
        self.assertEqual(z["approved_or_enacted_operations"],[])
        self.assertEqual(len(z["observations"]),1)
        self.assertEqual(query(r,"EC.CRE.2008.ART.114","2026-12-09")["observations"],[])
        self.assertFalse(related("EC.CRE.2008.ART.11","EC.CRE.2008.ART.114"))
        self.assertFalse(related("EC.CRE.2008.RT.ART.20","EC.CRE.2008.ART.20"))
        self.assertTrue(related("EC.CRE.2008.ART.86.NUM.3","EC.CRE.2008.ART.86.NUM.3.PAR.2"))
        self.assertFalse(related("EC.CRE.2008.ART.86.NUM.3.PAR.1","EC.CRE.2008.ART.86.NUM.3.PAR.2"))
        with self.assertRaises(ValueError):
            query(r,"EC.CRE.2008.ART.114","2026-12-11")

    def test_selection_oracle(self):
        from datetime import date,timedelta
        from itertools import product
        from scripts.version_selection import Span,select
        epoch=date(2020,1,1)
        days=[epoch+timedelta(days=i) for i in range(4)]
        spans=[Span("v",a,b,k,r) for a,b,k,r in product(days,days,days,(True,False))]
        pairs=0
        # Independent oracle via explicit sets of included dates.
        for i,j in product(range(0,len(spans),3),repeat=2):
            xs=[spans[i],spans[j]]
            for d,k,c in product(days,(days[0],days[-1]),(True,False)):
                if not c or any(not s.reviewed or s.first>=s.last_exclusive or s.known>k for s in xs):
                    expected=("unknown",None)
                else:
                    covered=[s.version for s in xs if d in {t for t in days if s.first<=t<s.last_exclusive}]
                    expected=("none_in_reviewed_set",None) if not covered else (
                        ("unique",covered[0]) if len(covered)==1 else ("overlap",None))
                self.assertEqual(select(c,xs,d,k),expected)
                pairs+=1
        self.assertEqual(pairs,29584)
        self.assertEqual(select(False,[],days[0],days[0]),("unknown",None))
        self.assertEqual(select(True,[],days[0],days[0]),("none_in_reviewed_set",None))
