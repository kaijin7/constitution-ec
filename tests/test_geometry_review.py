import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from geometry_review import controls, verify_windows


class ReviewTests(unittest.TestCase):
    def test_domains(self):
        sites = json.loads(Path("results/geometry-sites.json").read_text(encoding="utf-8"))
        profiles = json.loads(Path("results/column-profile.json").read_text(encoding="utf-8"))["pages"]
        review = json.loads(Path("research/geometry-review.json").read_text(encoding="utf-8"))
        self.assertEqual({s["page"] for s in sites if "control" in s["flags"]},
                         set(controls(profiles)))
        self.assertEqual({s["page"] for s in sites if "control" not in s["flags"]},
                         {p["page"] for p in profiles if p["geometric_ambiguity"]})
        self.assertEqual(len(review["windows"]), 27)
        self.assertCountEqual([i for w in review["windows"] for i in w["sites"]],
                              [s["id"] for s in sites])
        local = Path("data/normalized/cnc-geometric.json")
        if local.exists():
            verify_windows(sites, review, json.loads(local.read_text(encoding="utf-8"))["pages"])

    def test_shift_and_wrong_edition(self):
        review = json.loads(Path("research/geometry-review.json").read_text(encoding="utf-8"))
        site = dict(id="1-3", page=1, chunks=[1, 0, 2], column=2, ro449_pdf=2,
                    lines=[1, 2, 3], flags=["baseline"])
        w = dict(sites=["1-3"], cnc_chunks=[1, 0, 2], ro449_pdf=2, column=2,
                 kind="glyph", visual_anchor="entre")
        review["windows"] = [w]
        verify_windows([site], review, ["r\nent\ne"])
        for change in (dict(column=1), dict(ro449_pdf=3), dict(visual_anchor="entra")):
            with self.assertRaises(ValueError):
                verify_windows([site], dict(review, windows=[dict(w, **change)]), ["r\nent\ne"])
        with self.assertRaises(ValueError):
            verify_windows([site], dict(review, cnc="wrong"), ["r\nent\ne"])
