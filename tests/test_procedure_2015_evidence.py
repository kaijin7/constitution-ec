import copy
import json
import unittest
from scripts.procedure_2015_evidence import INPUT, OUTPUT, build

class ProcedureEvidence2015Tests(unittest.TestCase):
    def setUp(self):
        self.facts = json.loads(INPUT.read_text(encoding="utf-8"))
    def test_snapshot(self):
        self.assertEqual(build(self.facts), json.loads(OUTPUT.read_text(encoding="utf-8")))
    def test_vote_controls(self):
        r = build(self.facts)
        self.assertEqual((r["approval_threshold"], r["approval_margin"]), (92, 8))
        self.assertTrue(r["approval_threshold_met"])
        self.assertEqual(r["retrospective_grouping"], "failed")
        self.assertFalse(r["legal_effects_certified"])
    def test_reject_mutations(self):
        for key in ("members", "present", "yes", "abstain"):
            f = copy.deepcopy(self.facts)
            f["votes"][0][key] += 1
            with self.assertRaises(ValueError):
                build(f)
        f = copy.deepcopy(self.facts)
        f["proposal_map"][9]["enacted"] = 9
        with self.assertRaises(ValueError):
            build(f)
        f = copy.deepcopy(self.facts)
        f["votes"].reverse()
        with self.assertRaises(ValueError):
            build(f)
