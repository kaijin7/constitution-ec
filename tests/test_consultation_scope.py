import itertools
import unittest
from scripts.consultation_scope import scope_gate,eligible,generate,OUT
from scripts.history_ledger import load

class ConsultationScopeTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        self.assertEqual(r["retrospective_extra"],[115])
        self.assertEqual(r["retrospective_scope"],"failed")
        self.assertEqual(r["actual_scope"],"passed")
        self.assertEqual(r["vote_grouping"],"unknown")
        self.assertEqual(r["outcome"],"rejected")
        self.assertTrue(all(not x["eligible"] for x in r["eligibility"]))
        self.assertFalse(r["synthetic_yes_excluded"])
        self.assertFalse(r["certified_legal_error"])
        self.assertEqual(len({s["source"] for s in r["sources"]}),2)
        self.assertTrue(all(x["local_sha256"] is None for x in r["external_sources"]))

    def test_oracle(self):
        lists=[list(xs) for n in range(3) for xs in itertools.product(range(3),repeat=n)]
        count=0
        for a,b,r,n,o,p,e in itertools.product(lists,lists,(False,True),range(3),
            ("accepted","rejected","unresolved"),(False,True),(False,True)):
            valid=all(xs and 0 not in xs and len(xs)==len(set(xs)) for xs in (a,b))
            gate="unknown" if not r or not valid else "passed" if set(b)<=set(a) else "failed"
            self.assertEqual(scope_gate(r,a,b),gate)
            want=gate=="passed" and n in set(b) and o=="accepted" and p and e
            self.assertEqual(eligible(r,a,b,n,o,p,e),want)
            count+=1
        self.assertEqual(count,12168)
