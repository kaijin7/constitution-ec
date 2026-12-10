"""Documentary history and Lean literal cross-checks."""
import hashlib
import json
import unittest
from datetime import date
from pathlib import Path


class VersionTests(unittest.TestCase):
    def test_sources_and_dates(self):
        sources = json.loads(Path("data/manifests/history-2011-2025.json").read_text(encoding="utf-8"))
        rows = json.loads(Path("research/version-events.json").read_text(encoding="utf-8"))
        by_id = {s["id"]: s for s in sources}
        self.assertEqual(len(by_id), 5)
        for s in sources:
            self.assertRegex(s["sha256"], r"^[a-f0-9]{64}$")
            p = Path("data/raw") / (s["id"] + ".pdf")
            if p.exists():
                with p.open("rb") as f:
                    self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), s["sha256"])
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        for row in rows:
            source = by_id[row["source"]]
            self.assertEqual(row["publication"], source["published"])
            for key in ("publication", "decision", "commencement", "effect_end", "knowledge"):
                if row[key] is not None:
                    date.fromisoformat(row[key])
            self.assertTrue(all(1 <= p <= source["pages"] for p in row["pages"]))
            self.assertIsNone(row["effect_end"])

    def test_lean_literals(self):
        rows = {r["id"]: r for r in json.loads(Path("research/version-events.json").read_text(encoding="utf-8"))}
        lean = Path("ConstitutionEC/Versions.lean").read_text(encoding="utf-8")
        for name, rid in (("deferred2015", "E2015-DEFERRED"), ("road2021", "E2021-272")):
            r = rows[rid]
            pub = r["publication"].replace("-", "")
            start = r["commencement"].replace("-", "")
            self.assertRegex(lean, rf"def {name} : Temporal\.Event := ⟨{pub}, some {start}⟩")
        r = rows["E2025-CJ"]
        articles = ", ".join(p.rsplit(".", 1)[1] for p in r["provisions"])
        self.assertIn(f"def invalidatedCJ : List Nat := [{articles}]", lean)
        self.assertIsNone(r["commencement"])
        self.assertIsNone(rows["E2018-CC"]["commencement"])
