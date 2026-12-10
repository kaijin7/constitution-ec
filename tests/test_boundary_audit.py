from datetime import date,timedelta
from itertools import product
import unittest
from scripts.boundary_audit import Boundary,audit,generate,query,OUT
from scripts.history_ledger import load


class BoundaryTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        self.assertEqual(len(r["boundaries"]),32)
        self.assertEqual(sum(x["grade"]=="declared" for x in r["boundaries"]),17)
        self.assertEqual(sum(x["grade"]=="corroborated" for x in r["boundaries"]),15)
        self.assertTrue(all(x["reviewed_legal_boundary"] is None for x in r["boundaries"]))
        self.assertEqual([x["relative_to_declared_start"] for x in r["controls"]],
                         ["before","on_or_after"])
        self.assertTrue(all(x["legal_result"]=="unknown" for x in r["controls"]))
        self.assertFalse(r["judicial_scope"]["mdt2019_373_ordered_measure"])
        self.assertEqual(r["judicial_scope"]["agreement_validity"],"unresolved")

    def test_oracle(self):
        days=[date(2020,1,1)+timedelta(days=i) for i in range(3)]
        count=0
        for b,k,d,grade,exact,same,coverage,review,before,is_start in product(
            days,days,days,("declared","corroborated","reviewed"),(False,True),
            (False,True),(None,(days[0],days[2]),(days[1],days[1])),
            ("unresolved","exception_applies","exceptions_excluded"),(False,True),(False,True)):
            x=Boundary("a",b,days[1],grade,is_start)
            valid=(is_start==before and grade=="reviewed" and k>=days[1] and exact and same and
                   coverage is not None and d in [i for i in days if coverage[0]<=i<=coverage[1]])
            wrong=d in ([i for i in days if i<b] if before else [i for i in days if i>=b])
            expected="unknown"
            if valid and not wrong:
                expected="no_temporal_flag"
            elif valid and wrong and review!="unresolved":
                expected="candidate" if review=="exceptions_excluded" else "exception_protected"
            self.assertEqual(audit(x,"a" if same else "b",d,k,exact,coverage,review,before),expected)
            count+=1
        self.assertEqual(count,11664)

    def test_query(self):
        r=generate()
        v="EC.ENM.2015-12-21.RO653.ART.8@RO653"
        q=query(r,v,"2018-08-02")
        self.assertEqual([x["kind"] for x in q["observations"]],["start","end"])
        self.assertEqual(q["observations"][1]["relative_to_reported_boundary"],"on_or_after")
        self.assertTrue(all(x["legal_result"]=="unknown" for x in q["observations"]))
        self.assertEqual(query(r,v,"2018-08-02","2026-12-09")["observations"],[])
        self.assertEqual(query(r,v.replace("ART.8","ART.80"),"2018-08-02")["observations"],[])
        with self.assertRaises(ValueError):
            query(r,v,"2026-12-11")
