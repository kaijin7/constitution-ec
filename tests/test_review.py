"""Corroboration metadata and separate review of extracted candidates."""
import hashlib
import json
import unittest
from pathlib import Path


class ReviewTests(unittest.TestCase):
    def test_review_scope(self):
        candidates = json.loads(Path("results/reference-candidates.json").read_text(encoding="utf-8"))
        reviews = json.loads(Path("results/reference-candidate-review.json").read_text(encoding="utf-8"))
        key = lambda r: (r["source"], r["page"], r["line"])
        self.assertEqual(len(candidates), len(reviews))
        self.assertEqual({key(r) for r in candidates}, {key(r) for r in reviews})
        self.assertEqual(sum(r["kind"] == "editorial_note" for r in reviews), 5)
        accepted = {key(r) for r in reviews if r["kind"] == "normative_reference"}
        edges = {(r["nearest_label"], r["proposed_target"]) for r in candidates if key(r) in accepted}
        self.assertEqual(edges, {("EC.CRE.2008.RT.ART.20", "EC.CRE.2008.ART.179")})
        self.assertTrue(all(r["legal_status"] == "unresolved" for r in reviews))

    def test_corroboration(self):
        m = json.loads(Path("data/manifests/2018-corroboration.json").read_text(encoding="utf-8"))
        self.assertRegex(m["sha256"], r"^[0-9a-f]{64}$")
        p = Path("data/raw") / (m["id"] + ".pdf")
        if p.exists():
            with p.open("rb") as f:
                self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), m["sha256"])
        events = json.loads(Path("research/version-events.json").read_text(encoding="utf-8"))
        self.assertIsNone(next(r for r in events if r["id"] == "E2018-CC")["commencement"])
