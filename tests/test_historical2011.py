"""Visual overlays and historical voting observations, no legal inference."""
import copy
import json
import unittest
from pathlib import Path
from scripts.geometry_overlay import apply, generate
from test_case_audit import source_index


class HistoricalTests(unittest.TestCase):
    def test_referendum_2011(self):
        r=json.loads(Path("research/referendum-2011.json").read_text(encoding="utf-8"))
        self.assertEqual(r["sha256"],source_index()["ro490"]["sha256"])
        self.assertEqual([x["question"] for x in r["questions"]],list(range(1,6)))
        self.assertEqual(sum(len(x["operations"]) for x in r["questions"]),9)
        self.assertIsNone(r["legal_boundary"])
        for q in r["questions"]:
            self.assertEqual(q["yes"]+q["no"],q["valid"])
            self.assertEqual(q["valid"]+q["blank"]+q["null"],r["total_voters"])
            self.assertGreater(q["yes"],q["no"])
            self.assertTrue(all(1<=p<=source_index()["ro490"]["pages"] for p in q["pages"]))
        c=r["comparison"]
        self.assertIsNone(c["amended"]["rt20_end"])
        self.assertGreater(c["original"]["suspension_dismissal_votes"],c["amended"]["members"])
        self.assertLessEqual(c["original"]["suspension_dismissal_votes"],c["original"]["members"])
        lean=Path("ConstitutionEC/Reform2011.lean").read_text(encoding="utf-8")
        for q in r["questions"]:
            self.assertIn("⟨"+",".join(str(q[k]) for k in ("yes","no","blank","null"))+"⟩",lean)

    def test_overlay_guards(self):
        manifest=[{"id":"cnc","sha256":"c"},{"id":"ro449","sha256":"r"}]
        data={"sha256":"c","pages":["a\nb\nc\nd"]}
        sites=[{"id":"x","page":1,"ro449_pdf":2,"column":1,"lines":[2]}]
        patch={"cnc":"c","ro449":"r","windows":[dict(site="x",page=1,first=2,last=2,
            ro449_page=2,column=1,before=["b"],after=["B","extra"],legal_error=False)]}
        original=copy.deepcopy(data)
        self.assertEqual(apply(data,patch,sites,manifest)["pages"],["a\nB\nextra\nc\nd"])
        self.assertEqual(data,original)
        for field,value in (("before",["wrong"]),("ro449_page",3),("legal_error",True),("first",3)):
            bad=copy.deepcopy(patch)
            bad["windows"][0][field]=value
            with self.assertRaises(ValueError):
                apply(data,bad,sites,manifest)
        with self.assertRaises(ValueError):
            apply(dict(data,sha256="other"),patch,sites,manifest)

    def test_local_overlays(self):
        if not Path("data/normalized/cnc-geometric.json").exists():
            return
        r=generate()
        self.assertEqual(r["patch_sites"],["19-12","35-102"])
        self.assertFalse(r["scope_verified"])
        self.assertIn("menoscabar otros derechos",r["pages"][18])
        self.assertIn("relación a\nlos motivos",r["pages"][34])
        self.assertNotIn("\nv\na,\nlos motivos",r["pages"][34])
