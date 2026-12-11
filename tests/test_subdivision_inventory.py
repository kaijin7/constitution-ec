import unittest
from scripts.subdivision_inventory import load,OUT,FACTS,classify,uid,generate,apply_patches
from pathlib import Path

class SubdivisionInventoryTests(unittest.TestCase):
    def test_snapshot(self):
        r=load(OUT)
        self.assertEqual(r["roots"],474)
        self.assertEqual(r["raw_disagreements"],12)
        self.assertEqual(r["projected_disagreements"],0)
        self.assertEqual(r["source_counts"],{"cnc":{"raw":652,"projected":664},
            "presidencia":{"raw":663,"projected":664},"defensoria":{"raw":663,"projected":664}})
        self.assertEqual(len(r["reviewed_additions"]),14)
        g=r["original_review"]
        self.assertEqual((g["top_level_groups"],g["top_level_labels"],g["nested_groups"],g["nested_labels"]),(20,232,4,24))
        self.assertFalse(r["coverage_complete"])
        self.assertTrue(all(not x["complete_for_consolidations"] for x in r["rows"]))
    def test_exact_group_only(self):
        g=load(OUT)["original_review"]["groups"]
        self.assertEqual(classify(g,"ro449",uid(76),[["NUM",7]],"LIT",13),"confirmed")
        self.assertEqual(classify(g,"ro449",uid(76),[["NUM",7]],"LIT",14),"absent")
        for source,root,parent,kind,n in (
            ("ro449",uid(76),[["NUM",6]],"LIT",14),
            ("ro490",uid(76),[["NUM",7]],"LIT",14),
            ("ro449",uid(76),[["NUM",7]],"PAR",14),
            ("ro449",uid(76),[["NUM",7],["LIT",1]],"LIT",14),
            ("ro449",uid(76),[["NUM",7]],"LIT",0),
            ("ro449",uid(76),[["NUM",7]],"LIT",True)):
            self.assertEqual(classify(g,source,root,parent,kind,n),"unknown")
        self.assertEqual(classify(g,"ro449",uid(219),[],"NUM",13),"confirmed")
        self.assertEqual(classify(g,"ro449",uid(219),[],"NUM",14),"absent")
        self.assertEqual(classify(g,"ro449",uid(220),[],"NUM",1),"unknown")
    def test_patch_fail_closed(self):
        f=load(FACTS);p=f["patches"][0]
        groups=load(OUT)["original_review"]["groups"]
        for origin,context,line in ((uid(48),"unclassified","II. text"),
             (uid(47),"marked_note","II. text"),(uid(47),"unclassified","III. text")):
            with self.assertRaises(ValueError):
                apply_patches("cnc",{uid(47):[]},{(15,55):(origin,context,line)},[p],groups)
        with self.assertRaises(ValueError):
            apply_patches("cnc",{uid(47):[dict(number=11)]},{(15,55):(uid(47),"unclassified","II. text")},[p],groups)
    @unittest.skipUnless(Path("data/normalized/cnc-geometric.json").exists(),"local cache not exported")
    def test_reproduce_local(self):self.assertEqual(generate(),load(OUT))
