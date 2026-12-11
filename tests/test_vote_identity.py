import itertools
import unittest
from scripts.vote_identity import audit

class VoteIdentityTests(unittest.TestCase):
    def test_controls(self):
        for groups,want in (([[1],[2]],"passed"),([[1],[1]],"unknown"),
            ([[1]],"unknown"),([[1],[3]],"unknown"),([[1,2]],"failed"),
            ([[1,1]],"unknown"),([[1],[]],"unknown")):
            self.assertEqual(audit(True,True,True,[1,2],groups),want)
        self.assertEqual(audit(True,True,False,[1,2,3],[[1,2]]),"failed")
        self.assertEqual(audit(True,True,False,[1,2],[[1],[2]]),"unknown")
        self.assertEqual(audit(True,True,True,[1,1],[[1]]),"unknown")
        self.assertEqual(audit(True,True,True,[True],[[1]]),"unknown")
        with self.assertRaises(ValueError):
            audit(1,True,True,[1],[[1]])
    def test_oracle(self):
        groups=[list(g) for n in range(3) for g in itertools.product(range(1,4),repeat=n)]
        count=0
        for n in range(3):
            for trace in itertools.product(groups,repeat=n):
                for flags in itertools.product((False,True),repeat=3):
                    a,r,c=flags
                    counts={i:sum(g.count(i) for g in trace) for i in (1,2,3)}
                    valid=all(g for g in trace) and counts[3]==0 and max(counts.values())<=1
                    want="unknown"
                    if a and r and valid:
                        if any(len(g)==2 for g in trace): want="failed"
                        elif c and counts[1]==counts[2]==1: want="passed"
                    self.assertEqual(audit(a,r,c,[1,2],list(trace)),want)
                    count+=1
        self.assertEqual(count,1464)
