from itertools import product
import unittest
from scripts.preventive_procedure import tally_gate,threshold,sensitivity,integrated,generate,OUT
from scripts.history_ledger import load

class PreventiveProcedureTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        a,b=r["amendment"],r["ratification"]
        self.assertEqual(a["listed_branch_sensitivity"],"all_pass")
        self.assertEqual(a["timing"]["listed_branch_sensitivity"],"mixed")
        self.assertEqual(a["timing"]["window"],[366,395])
        self.assertEqual([x["elapsed"] for x in a["timing"]["scenarios"]],[576,392])
        self.assertEqual(a["grouping_conditional"],"passed")
        self.assertEqual(b["listed_branch_sensitivity"],"mixed")
        self.assertEqual(b["constitutional_grouping"],"not_evaluated_out_of_scope")
        self.assertEqual(b["dates"]["calendar_elapsed"],20)
        self.assertEqual([x["changed_range"] for x in b["threshold_changes"]],[[70,91],[70,91]])
        for x in (a,b):
            self.assertFalse(x["universe_complete"])
            self.assertEqual(x["robust_legal_sensitivity"],"unresolved")
            self.assertEqual(x["combined_legal_gate"],"unknown")
            self.assertFalse(x["reconsideration"]["approved"])
            t=x["reconsideration"]
            self.assertEqual(sum(t[k] for k in ("yes","no","blank","abstention")),t["registered"])
        self.assertFalse(r["certified_legal_error"])

    def test_tally_oracle(self):
        rules=("two_thirds","strict_majority","rounded_half_plus_one")
        count=0
        for n,y,no,blank,abst,reg in product(range(5),range(4),range(3),range(2),range(2),range(5)):
            t=dict(yes=y,no=no,blank=blank,abstention=abst,registered=reg)
            for r,reviewed in product(rules,(False,True)):
                condition={"two_thirds":3*y>=2*n,"strict_majority":2*y>n,
                           "rounded_half_plus_one":2*y>=n+2}[r]
                expected="unknown" if not reviewed or n==0 or reg>n or y+no+blank+abst!=reg else (
                    "passed" if condition else "failed")
                self.assertEqual(tally_gate(reviewed,r,n,t),expected)
                count+=1
        self.assertEqual(count,7200)

    def test_sensitivity_oracle(self):
        gates=("unknown","passed","failed")
        for n in range(5):
            for xs in product(gates,repeat=n):
                for c in (False,True):
                    expected="unresolved" if not c or not xs or "unknown" in xs else (
                        "all_pass" if set(xs)=={"passed"} else "all_fail" if set(xs)=={"failed"} else "mixed")
                    self.assertEqual(sensitivity(c,list(xs)),expected)
        for xs in product(gates,repeat=4):
            self.assertEqual(integrated(*xs),"failed" if "failed" in xs else "unknown" if "unknown" in xs else "passed")
