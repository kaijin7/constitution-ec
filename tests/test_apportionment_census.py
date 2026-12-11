import unittest
from pathlib import Path
from copy import deepcopy
from scripts.ro515_table import VISUAL,OUT as TABLE,RAW,reconcile,extract_pdf
from scripts.apportionment_census import OUT,FACTS,compare_case,generate,grid,clamp,balanced,check_local_census
from scripts.history_ledger import load,sources

class RO515Tests(unittest.TestCase):
    def test_snapshot(self):
        r=load(TABLE);v=load(VISUAL)
        self.assertEqual(len(r["rows"]),221)
        self.assertEqual(len(r["subtotals"]),24)
        self.assertEqual(r["national"],[221,1039,542,1581])
        self.assertEqual(r["zero_rural_rows"],44)
        self.assertEqual(r["one_rural_rows"],27)
        self.assertTrue(all(x["urban"]+x["rural"]==x["printed_total"] for x in r["rows"]))
        self.assertTrue(all(x["allocation_stage"]=="planned" for x in r["rows"]))
        self.assertFalse(r["legal_coverage_complete"])
        for g in v["groups"]:
            rows=[x for x in r["rows"] if x["province"]==g["province"]]
            self.assertEqual([[x["urban"],x["rural"],x["printed_total"]] for x in rows],g["rows"])
    @unittest.skipUnless(RAW.exists(),"local source not exported")
    def test_local_extraction(self):
        r=load(TABLE);v=load(VISUAL)
        raw=extract_pdf(RAW,r["sha256"])
        rows,sub,tot=reconcile(raw,v)
        self.assertEqual(rows,r["rows"])
        self.assertEqual(sub,r["subtotals"])
        self.assertEqual(tot,r["national"])
        for bad in (raw[:-1],raw+[raw[0]]):
            with self.assertRaises(ValueError):reconcile(bad,v)
        changed=deepcopy(raw);changed[0]["cells"][1]+=1
        with self.assertRaises(ValueError):reconcile(changed,v)

class CensusComparisonTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        self.assertEqual(r["retrospective_delta"],[2,-2,0])
        self.assertEqual(r["grid"]["scenarios"],118800)
        self.assertEqual(r["grid"]["changed_allocations"],12688)
        g,m,a=r["comparisons"]
        self.assertEqual([x["official_in_independent"] for x in g["scenarios"]],[False,False])
        self.assertEqual([x["official_in_independent"] for x in m["scenarios"]],[True,False])
        self.assertEqual([x["official_in_independent"] for x in a["scenarios"]],[True,True])
        self.assertTrue(all(s["official_in_conserving"] for c in r["comparisons"] for s in c["scenarios"]))
        self.assertFalse(r["certified_legal_error"])
        self.assertTrue(all(not x["exact_cne_population_input_recovered"] for x in r["comparisons"]))
    def test_invalid_inputs(self):
        f=load(FACTS);r=load(TABLE);s=sources()
        for field,value in (("urban",True),("total",1),("periphery",54410),("planned",[15,1,16]),("canton","Unknown")):
            c=deepcopy(f["cases"][0]);c[field]=value
            with self.assertRaises(ValueError):compare_case(c,r,s)
        for args in ((1,0),(5,-1),(True,1)):
            with self.assertRaises(ValueError):clamp(*args)
    @unittest.skipUnless(Path("data/raw/inec_guayaquil2001.pdf").exists(),"local source not exported")
    def test_local_census(self):check_local_census()
