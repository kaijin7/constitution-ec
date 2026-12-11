import json
import unittest
from scripts.mutation_benchmark import OUT, MATRIX, classify, metrics, python_cases

class MutationBenchmarkTests(unittest.TestCase):
    def test_snapshot(self):
        r=json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(r["overall"],metrics(r["rows"]))
        self.assertEqual(len(r["families"]),17)
        self.assertEqual(r["overall"]["cases"],54)
        self.assertEqual(r["overall"]["exact_matches"],54)
        self.assertFalse(r["coverage_complete"])
        for c in r["rows"]:
            self.assertEqual(classify(c["family"],c["actual_result"]),c["actual_class"])
        self.assertEqual({x["id"]:x for x in r["rows"] if x["engine"]=="python"},
                         {x["id"]:x for x in python_cases()})
        m=json.loads(MATRIX.read_text(encoding="utf-8"))
        self.assertEqual(len(m),17)
        self.assertTrue(all(not x["corpus_complete"] for x in m))
    def test_metrics_adversarial(self):
        rows=[dict(expected_class=a,actual_class=b,exact_match=a==b) for a,b in
              [("flag","flag"),("flag","unknown"),("clean","flag"),("clean","clean"),
               ("clean","unknown"),("unknown","flag"),("unknown","unknown")]]
        m=metrics(rows)
        self.assertEqual((m["tp"],m["fp"],m["fn"],m["tn"]),(1,1,1,1))
        self.assertEqual(m["labeled_abstentions"],2)
        self.assertEqual(m["unknown_preserved"],1)
        self.assertEqual(m["precision"],0.5)
        self.assertEqual(m["recall"],0.5)
