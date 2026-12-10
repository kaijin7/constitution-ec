"""Documentary evidence of referendum and scoped judicial decision."""
import json
import re
import unittest
from datetime import date
from pathlib import Path
from test_case_audit import source_index


class Election2018Tests(unittest.TestCase):
    def test_milestones_and_targets(self):
        r = json.loads(Path("research/referendum-2018.json").read_text(encoding="utf-8"))
        dates = [date.fromisoformat(r[k]) for k in ("election","proclamation","results_publication","annex_publication")]
        self.assertEqual(sorted(set(dates)),dates)
        self.assertIsNone(r["legal_boundary"])
        self.assertIsNone(r["notification_2018"])
        self.assertEqual(r["legal_status"],"UNRESOLVED")
        self.assertEqual({(x["group"],x["number"]) for x in r["affected_2015"]},
                         {("article",2),("article",4),("transitional",2)})
        v = source_index()["ro180"]["pregunta_2"]
        self.assertEqual(r["votes"],{"yes":v["si"],"no":v["no"]})
        s = Path("ConstitutionEC/Election2018.lean").read_text(encoding="utf-8")
        self.assertIn("⟨"+", ".join(d.strftime("%Y%m%d") for d in dates)+", none⟩",s)

    def test_judicial_scope(self):
        r = json.loads(Path("research/referendum-2018.json").read_text(encoding="utf-8"))
        sources = source_index()
        for loc in r["local_sources"]:
            self.assertTrue(all(1<=p<=sources[loc["id"]]["paginas"] for p in loc["pages"]))
        self.assertTrue(all(s["local_sha256"] is None for s in r["external_sources"]))
        j = r["judicial_scope"]
        self.assertEqual(j["admitted"],["electoral93Second"])
        self.assertEqual(len(j["outside_merits"]),3)
        self.assertFalse(set(j["admitted"]) & set(j["outside_merits"]))
        self.assertEqual(j["outcome"],"dismissed_on_arguments")
        self.assertIsNone(j["universal_validity"])
        self.assertEqual(sources["auto16_22"]["decision"],j["admission"])
        self.assertEqual(sources["ro448ec"]["decision"],j["decision"])
        self.assertEqual(sources["ro448ec"]["publicacion"],j["publication"])
