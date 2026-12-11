import unittest
from scripts.population_boundaries import RULES,raw,partition,generate,OUT
from scripts.history_ledger import load

class PopulationBoundariesTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        self.assertEqual([x["start"] for x in r["partition"]["156"] if x["status"]=="unlisted"],[50000])
        self.assertEqual([x["end"] for x in r["partition"]["156"] if x["status"]=="unlisted"],[50001])
        self.assertEqual([x["start"] for x in r["partition"]["152"] if x["status"]=="unlisted"],[1000000])
        self.assertEqual(raw(RULES["156"],400002),[15,13,11,9,7])
        self.assertEqual(raw(RULES["150_152_split"],13),[])
        self.assertEqual(raw(RULES["158"],50000),[5])
        self.assertEqual(raw(RULES["158"],50001),[7])
        self.assertTrue(r["borbon"]["matches_all_tie_policies"])
        self.assertFalse(r["certified_legal_error"])
    def test_partition_oracle(self):
        for name,rules in RULES.items():
            segments=partition(rules)
            points={0,1,10000000}
            for lo,hi,_ in rules:
                for x in (lo,hi):
                    if x is not None:points.update(y for y in range(x-2,x+3) if y>=0)
            for n in points:
                hits=[s for s in segments if s["start"]<=n and (s["end"] is None or n<=s["end"])]
                self.assertEqual(len(hits),1)
                expected=[v for lo,hi,v in rules if n>=lo and (hi is None or n<=hi)]
                self.assertEqual(hits[0]["literal_outputs"],expected)
                if name=="156":
                    self.assertEqual(not expected,n in (50000,50001))
                    self.assertEqual(len(expected)>1,n>100001)
                elif name=="152":
                    self.assertEqual(not expected,n==1000000)
                    self.assertEqual(len(expected)>1,n>2000000)
    def test_invalid(self):
        for n in (-1,True,1.5):
            with self.assertRaises(ValueError):raw(RULES["156"],n)
        with self.assertRaises(ValueError):partition([(3,2,5)])
