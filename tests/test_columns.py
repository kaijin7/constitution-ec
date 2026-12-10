"""Geometric pilot: conservation and bounded documentary controls."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from column_audit import Chunk, FOOTER, columns, group
from corpus import CNC


class ColumnTests(unittest.TestCase):
    def test_group_fragments(self):
        a = [Chunk(0,40,200,"Art."),Chunk(1,56,200," 1.-"),
             Chunk(2,40,190,"line"),Chunk(3,290,200,"right")]
        rows = group(a)
        self.assertEqual([r.text for r in rows],["Art. 1.-","line","right"])
        self.assertEqual([c.id for r in rows for c in r.chunks],list(range(4)))

    def test_column_order_and_low_content(self):
        # Right column first in content stream; low body line must survive.
        chunks = [Chunk(0,100,50,FOOTER)]
        for x in (290,40):
            for y in range(270,79,-10):
                chunks.append(Chunk(len(chunks),x,y,f"{x}-{y}"))
        ordered,profile = columns(chunks)
        self.assertEqual(profile["body_chunks"],40)
        self.assertEqual(profile["footer_chunks"],1)
        self.assertEqual([r.text for c,r in ordered if c==1][-1],"40-80")
        self.assertEqual(ordered[20][1].text,"290-270")
        self.assertEqual(profile["baseline_collisions"],0)
        with self.assertRaises(ValueError):
            columns([Chunk(0,100,50,"unknown footer"),*chunks[1:]])
        with self.assertRaises(ValueError):
            columns([*chunks,Chunk(1,40,90,"duplicate id")])

    def test_snapshot_and_reviews(self):
        report=json.loads(Path("results/column-profile.json").read_text(encoding="utf-8"))
        reviews=json.loads(Path("results/column-review.json").read_text(encoding="utf-8"))
        previous=json.loads(Path("results/text-repeat-review.json").read_text(encoding="utf-8"))
        self.assertEqual(report["sha256"],CNC)
        self.assertEqual([p["page"] for p in report["pages"]],list(range(8,80)))
        self.assertEqual(report["label_count"],474)
        self.assertTrue(report["same_label_page_sequence"])
        self.assertFalse(report["scope_verified"])
        self.assertEqual(len(reviews),len(previous))
        for p in report["pages"]:
            self.assertEqual(p["chunks"],p["body_chunks"]+p["footer_chunks"])
            self.assertEqual(p["geometric_ambiguity"],bool(p["near_split"] or p["baseline_collisions"]))
        self.assertEqual(sum(p["geometric_ambiguity"] for p in report["pages"]),19)
        self.assertEqual(sum(p["chunks"] for p in report["pages"]),8088)
        expected={(r["page"],r["line"]):r["actual_uid"].rsplit(".NUM.",1)[0] for r in previous}
        for r in reviews:
            self.assertEqual(r["expected_parent"],expected[r["old_page"],r["old_line"]])
            self.assertEqual(r["parent_candidate"],r["expected_parent"])
            self.assertTrue(r["new_parent_matches"])
        corrected=next(r for r in reviews if r["page"]==22)
        self.assertTrue(corrected["old_parent"].endswith(".82"))
        self.assertTrue(corrected["parent_candidate"].endswith(".77"))
        self.assertEqual(corrected["column"],1)
        self.assertEqual(report["numeral_candidates"],652)
        self.assertEqual(report["numeral_candidates_ambiguous_pages"],165)
