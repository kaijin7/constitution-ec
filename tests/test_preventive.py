"""Cross-check the F17 implementation against finite enumerated vote sets."""
from __future__ import annotations

import itertools
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preventive import audit, unique_object


class PreventiveTests(unittest.TestCase):
    def test_differential_oracle(self):
        for old, new, cap in itertools.product(range(13), repeat=3):
            r = audit(dict(comparison_confirmed=True, old_threshold=old,
                           new_threshold=new, available=cap))
            old_set = {v for v in range(cap + 1) if v >= old}
            new_set = {v for v in range(cap + 1) if v >= new}
            gains, losses = new_set - old_set, old_set - new_set
            self.assertFalse(gains and losses)
            expected = "newly_accepted" if gains else "newly_rejected" if losses else "unchanged"
            diff = sorted(gains | losses)
            self.assertEqual(r["change"], expected)
            self.assertEqual(r["changed_count"], len(diff))
            self.assertEqual(r["changed_range"], [diff[0], diff[-1]] if diff else None)
            self.assertEqual(r["old_reachable"], bool(old_set))
            self.assertEqual(r["new_reachable"], bool(new_set))
            self.assertEqual(r["legal_status"], "unresolved")

    def test_unknown_and_bad_input(self):
        base = dict(comparison_confirmed=True, old_threshold=92, new_threshold=70, available=137)
        for key in ("old_threshold", "new_threshold", "available"):
            self.assertEqual(audit(dict(base, **{key: None}))["change"], "unknown")
            for bad in (True, -1, 1.0, "1", [], {}):
                with self.assertRaises(ValueError):
                    audit(dict(base, **{key: bad}))
        self.assertEqual(audit(dict(base, comparison_confirmed=False))["change"], "unknown")
        for bad in (None, 1, "true"):
            with self.assertRaises(ValueError):
                audit(dict(base, comparison_confirmed=bad))
        with self.assertRaises(ValueError):
            audit(dict(base, unexpected=1))
        with self.assertRaises(ValueError):
            json.loads('{"available":1,"available":2}', object_pairs_hook=unique_object)

    def test_documentary_scenario(self):
        p = json.loads(Path("research/preventive-example.json").read_text(encoding="utf-8"))
        r = audit(p)
        self.assertEqual(r["change"], "newly_accepted")
        self.assertEqual(r["changed_range"], [70, 91])
        self.assertEqual(r["changed_count"], 22)
        case = next(r for r in json.loads(Path("results/case-register.json").read_text(encoding="utf-8"))
                    if r["id"] == "EC-CRE-QUANT-CAND-0001")
        self.assertEqual(p["old_threshold"], case["facts"]["reported_old_threshold"])
        self.assertEqual(p["new_threshold"], case["facts"]["reported_new_threshold"])
        self.assertEqual(audit(dict(p, available=69))["change"], "unchanged")
