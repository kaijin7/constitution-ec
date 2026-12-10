"""Exhaustive three-node graphs and unknown-coverage tests."""
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from dependency_audit import audit


class DependencyTests(unittest.TestCase):
    def test_all_three_node_graphs(self):
        subsets = [set(s) for k in range(4) for s in itertools.combinations(range(3), k)]
        for deps in itertools.product(subsets, repeat=3):
            graph = {n: sorted(d) for n,d in enumerate(deps)}
            for seed in subsets:
                # Independent oracle: intersection of every closed superset of seeds.
                closed = [s for s in subsets if seed <= s and
                          all(not deps[n] <= s or n in s for n in range(3))]
                expected = set.intersection(*closed)
                r = audit(graph, sorted(seed), True)
                self.assertEqual(set(r["reachable"]), expected)
                self.assertEqual(set(r["blocked"]), set(range(3)) - expected)
                for n,d in r["witness"].items():
                    self.assertIn(d, graph[n])
                    self.assertIn(d, r["blocked"])
                self.assertEqual(r["legal_status"], "unresolved")

    def test_unknown_and_bad_inputs(self):
        graph = {0:[1],1:[0],2:[1]}
        self.assertEqual(audit(graph, [], False)["status"], "unknown")
        self.assertEqual(audit(graph, [], True)["blocked"], [0,1,2])
        self.assertEqual(audit(graph, [0], True)["blocked"], [])
        self.assertEqual(audit({}, [], True)["reachable"], [])
        for g, s, c in [({0:[1]},[],True),({0:[0,0]},[],True),({0:[]},[0,0],True),
                       ({True:[]},[],True),({0:[]},[],1),({0:[]},[True],True)]:
            with self.assertRaises(ValueError):
                audit(g,s,c)
