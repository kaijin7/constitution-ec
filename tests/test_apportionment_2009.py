import json
import unittest
from itertools import product
from scripts.apportionment_2009 import independent,generate,OUT,POLICIES,nearest

class ApportionmentTests(unittest.TestCase):
    def test_tie_independent_witness(self):
        for b,c in POLICIES:self.assertEqual(independent(5,99,1,b,c),(5,1))
    def test_ties_and_control(self):
        self.assertEqual(independent(5,50,50,True,True),(3,3))
        self.assertEqual(independent(5,50,50,False,False),(2,2))
        self.assertEqual(independent(5,50,50,True,False),(3,2))
        self.assertEqual(independent(5,80,20,True,True),(4,1))
    def test_invalid_inputs(self):
        for args in [(4,99,1,True,True),(5,100,0,True,True),(5,0,100,True,True),(5,1,1,1,True)]:
            with self.assertRaises(ValueError):independent(*args)
        with self.assertRaises(ValueError):nearest(0,1,True)
    def test_snapshot_and_oracle(self):
        result=generate()
        self.assertEqual(result,json.loads(OUT.read_text(encoding="utf-8")))
        self.assertEqual(result["scenarios"],118800)
        self.assertEqual(result["actual_cantons_validated"],0)
        self.assertEqual(result["legal_status"],"unresolved")
        for row in result["by_total"].values():
            self.assertEqual(row["exact"]+row["excess"]+row["shortfall"],row["scenarios"])
