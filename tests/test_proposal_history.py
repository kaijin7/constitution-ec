from itertools import product
import unittest
from scripts.proposal_history import replay, eligibility, NEXT
from scripts.history_ledger import generate, query, load, OUT

class ProposalHistoryTests(unittest.TestCase):
    def test_snapshot(self):
        r=generate()
        self.assertEqual(r,load(OUT))
        self.assertEqual(len(r["operations"]),67)
        traces=r["proposal_traces"]
        self.assertEqual(len(traces),2)
        self.assertEqual(sum(len(t["events"]) for t in traces),11)
        self.assertEqual([t["final_observed_stage"] for t in traces],["rejected","excluded"])
        self.assertTrue(all(not t["eligible_for_incorporation"] for t in traces))
        self.assertEqual(len({e["id"] for t in traces for e in t["events"]}),11)
        self.assertTrue(all(e["sha256"] is None for t in traces for ev in t["events"]
                            for e in ev["evidence"] if "url" in e))

    def test_temporal_query(self):
        r=generate()
        for n,day,stage in [
            (110,"2024-09-19","initial"),(110,"2024-09-20","requested"),
            (110,"2024-10-28","route_qualified"),(115,"2025-08-07","assembly_approved"),
            (115,"2025-09-11","excluded"),(110,"2025-09-11","authorized"),
            (110,"2025-09-21","called"),(110,"2025-11-16","held"),
            (110,"2025-12-01","rejected"),(115,"2026-12-10","excluded")]:
            x=query(r,f"EC.CRE.2008.ART.{n}",at=day)
            self.assertEqual(x["proposal_history"][0]["observed_stage"],stage)
            self.assertEqual(x["approved_or_enacted_operations"],[])
            self.assertIsNone(x["legal_version"])
        x=query(r,"EC.CRE.2008.ART.110","2026-12-09")
        self.assertEqual(x["proposal_history"],[])
        self.assertEqual(query(r,"EC.CRE.2008.ART.11")["proposal_history"],[])
        self.assertEqual(query(r,"EC.CRE.2008.RT.ART.110")["proposal_history"],[])

    def test_transition_oracle(self):
        # Independent oracle: all prefixes of the three maximal paths.
        base=("requested","route_qualified","assembly_approved")
        paths=[base+("excluded",),base+("authorized","called","held","rejected"),
               base+("authorized","called","held","accepted")]
        allowed={p[:i] for p in paths for i in range(len(p)+1)}
        count=0
        for p in allowed:
            self.assertEqual(replay(list(p)),p[-1] if p else "initial")
            for s in NEXT:
                q=p+(s,)
                self.assertEqual(replay(list(q)),s if q in allowed else None)
                count+=1
        self.assertEqual(count,100)
        for s,flag in product(NEXT,(False,True)):
            self.assertEqual(eligibility(s,flag),s=="accepted" and flag)

    def test_invalid_documentary_projection(self):
        from copy import deepcopy
        from scripts.proposal_history import generate as project
        from scripts.history_ledger import sources
        f=load("research/reform-110-115.json")
        sc=load("results/consultation-scope-2025.json")
        for mutate in (
            lambda x:x["assembly"]["targets"].append(110),
            lambda x:x["result"].update(yes=x["result"]["no"]+1),
            lambda x:x["control"].update(date="2025-08-06"),
        ):
            bad=deepcopy(f);mutate(bad)
            with self.assertRaises(ValueError):
                project(bad,sc,sources(),"2026-12-10")
