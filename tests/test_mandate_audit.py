import itertools
import unittest
import json
from datetime import date
from scripts.mandate_audit import generate,grouping,timing,OUT

class MandateTests(unittest.TestCase):
    def test_documentary(self):
        r=generate()
        self.assertEqual(r,json.loads(OUT.read_text(encoding="utf-8")))
        self.assertEqual(r["days_after_hypothetical_deadline"],
            {"signed_text":430,"published":466,"general_commencement":651})
        self.assertIsNone(r["notification_reviewed"])
        self.assertIsNone(r["deadline_reviewed"])
        self.assertEqual(r["timing"],"unknown")
        self.assertEqual(r["material_status"],"instrument_found")
        self.assertFalse(r["certified_legal_error"])
        self.assertEqual([x["grouping"] for x in r["controls"]],["failed","passed"])
    def test_oracle(self):
        count=0
        for n in range(5):
            for sizes in itertools.product(range(4),repeat=n):
                for a,r,c in itertools.product((False,True),repeat=3):
                    expected="unknown"
                    if a and r:
                        if set(sizes)&{2,3}: expected="failed"
                        elif c and set(sizes)=={1}: expected="passed"
                    self.assertEqual(grouping(a,r,c,list(sizes)),expected)
                    count+=1
        self.assertEqual(count,2728)
        for r,d,a in itertools.product((False,True),(None,1,2),(None,1,2)):
            self.assertEqual(timing(r,d,a),"unknown" if not r or d is None or a is None else
                             "failed" if a>d else "passed")
        with self.assertRaises(ValueError): grouping(True,True,True,[True])
