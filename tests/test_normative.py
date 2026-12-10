"""Finite truth-table cross-checks and provenance of F09 negative controls."""
import itertools
import json
import unittest
from pathlib import Path
from test_case_audit import source_index


def screen(alignment, review, clash):
    if alignment == "unknown":
        return "unknown"
    if alignment == "different" or not clash:
        return "noFlag"
    return {"unknown": "unknown", "applies": "exceptionProtected",
            "excluded": "candidate"}[review]


class NormativeTests(unittest.TestCase):
    def test_f08_truth_table(self):
        modes = {"obligatory": {True}, "forbidden": {False}, "permitted": {True, False}}
        for a, r, x, y in itertools.product(
                ("same", "different", "unknown"), ("excluded", "applies", "unknown"),
                modes, modes):
            clash = not (modes[x] & modes[y])
            self.assertEqual(clash, {x, y} == {"obligatory", "forbidden"})
            self.assertEqual(screen(a, r, clash) == "candidate",
                             a == "same" and r == "excluded" and clash)

    def test_f09_truth_table(self):
        capacities = ("exclusive", "concurrent", "delegated", "subsidiary", "exceptional")
        for a, r, x, y, m, n in itertools.product(
                ("same", "different", "unknown"), ("excluded", "applies", "unknown"),
                (1, 2), (1, 2), capacities, capacities):
            clash = x != y and m == n == "exclusive"
            outcome = screen(a, r, clash)
            self.assertEqual(outcome == "candidate", a == "same" and r == "excluded" and clash)
            if a == "unknown":
                self.assertEqual(outcome, "unknown")

    def test_controls(self):
        rows = json.loads(Path("results/normative-controls.json").read_text(encoding="utf-8"))
        sources = source_index()
        self.assertEqual(len(rows), 3)
        for row in rows:
            for loc in row["sources"]:
                source = sources[loc["id"]]
                self.assertTrue(all(1 <= p <= source["paginas"] for p in loc["pages"]))
            m = row["model"]
            clash = m["left_holder"] != m["right_holder"] and m["left_capacity"] == m["right_capacity"] == "exclusive"
            self.assertEqual(screen(m["alignment"], m["review"], clash), row["expected"])
            self.assertEqual(row["legal_status"], "UNRESOLVED")
            self.assertTrue(row["limits"])
        local = Path("data/normalized/presidencia.json")
        if local.exists():
            pages = json.loads(local.read_text(encoding="utf-8"))["pages"]
            self.assertIn("Art. 260.-", pages[93])
            self.assertIn("Art. 261.-", pages[93])
            self.assertIn("Art. 264.-", pages[95])
            self.assertIn("Art. 265.-", pages[96])
            self.assertIn("concurrente", pages[96])
