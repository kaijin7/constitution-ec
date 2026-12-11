from datetime import date,timedelta
from fractions import Fraction
from itertools import product
import unittest
from scripts.electoral_transition import trigger,linear,council,generate,OUT
from scripts.history_ledger import load

class ElectoralTransitionTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        c=r["commencement"]
        self.assertEqual(c["general_start_corroborated"],"2009-07-01")
        self.assertEqual(c["publication_to_start_days"],65)
        self.assertIsNone(c["retained_scope_end"])
        self.assertIsNone(c["individual_legal_boundary"])
        self.assertFalse(c["original_proclamation_recovered"])
        self.assertEqual(len(r["destinations"]),2)
        self.assertTrue(all(x["article_present"] and not x["exact_historical_version_reviewed"] for x in r["destinations"]))
        self.assertEqual(r["mandate"]["hypothetical_deadline"],"2009-02-17")
        self.assertEqual(r["mandate"]["legal_timing"],"unknown")
        self.assertIsNone(r["mandate"]["approval_date_reviewed"])
        self.assertEqual([x["days_from_hypothetical_deadline"] for x in r["mandate"]["chronology"]],
                         [-34,-7,-6,-5,49,51,51,69,134])
        self.assertEqual([x["delta_cents"] for x in r["comparison"]["pairs"]],[-15,3,-15,-15,0])
        self.assertEqual(r["comparison"]["council_scaled_old"],900)
        self.assertEqual(r["comparison"]["council_scaled_transition"],900)
        self.assertNotEqual(r["comparison"]["synthetic_floor"]["old_scaled"],r["comparison"]["synthetic_floor"]["transition_scaled"])
        self.assertFalse(r["certified_legal_error"])
    def test_trigger(self):
        base=date(2009,1,1)
        days=[base+timedelta(days=n) for n in range(5)]
        for p,e in product(days,[None,*days]):
            expected=None if e is None or e<p else e
            self.assertEqual(trigger(p,e),expected)
    def test_exact_coefficients_and_floor(self):
        count=0
        for n,f in product(range(0,201),range(0,10001,1000)):
            a,b=council(30,30,n,f),council(15,60,n,f)
            self.assertEqual(Fraction(a,100),Fraction(3,10)*max(30*n,f))
            self.assertEqual(Fraction(b,100),Fraction(3,5)*max(15*n,f))
            self.assertGreaterEqual(b,a)
            if f<=15*n:self.assertEqual(a,b)
            self.assertEqual(council(30,30,n),council(15,60,n))
            count+=1
        self.assertEqual(count,2211)
        for args in ((True,30,1),(30,101,1),(30,30,-1),(30,30,1,-1)):
            with self.assertRaises(ValueError):council(*args)
