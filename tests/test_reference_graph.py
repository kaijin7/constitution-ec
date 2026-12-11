import json
from pathlib import Path
import unittest
from scripts.reference_discovery import scan,OUT as DISCOVERY
from scripts.reference_graph import generate,OUT
from scripts.history_ledger import load

class ReferenceGraphTests(unittest.TestCase):
    def test_lexical_guards(self):
        pages=["PREÁMBULO\nArt. 1.- artículo 2-A de la Constitución.\n"
               "artículo 3 bis de la Constitución.\n"
               "artículo 2 de la Constitución de Colombia.\n"
               "artículo 2 de la Constitución.\n"
               "inciso anterior; este artículo.\n"
               "artículo 27 de la Ley Orgánica de Régimen Municipal.\n"
               "artículo 10 de la Ley Orgánica del Control del Gasto Electoral y de la Propaganda Electoral.\n"
               "Art. 2.- artículo 1 de la Ley Orgánica.\n"
               "DISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\nArt. 1.- texto\nDISPOSICIÓN FINAL"]
        rows=scan("synthetic","h",pages,"physical")
        self.assertEqual([r["kind"] for r in rows],["suffix_unresolved","suffix_unresolved",
          "qualified_unresolved","constitutional_explicit","relative_unresolved","relative_unresolved",
          "named_external","named_external","external_unresolved"])
        self.assertEqual([r["suffix"] for r in rows[:2]],["-a","bis"])
        self.assertTrue(all(not r["reviewed"] for r in rows))
        self.assertTrue(all(r["legal_status"]=="unresolved" for r in rows))
    def test_discovery_snapshot(self):
        d=load(DISCOVERY)
        self.assertEqual(len(d["rows"]),84)
        self.assertEqual(d["by_source"],{"cnc":2,"presidencia":41,"defensoria":41})
        self.assertEqual(d["by_context"],{"unclassified":40,"marked_note":44})
        self.assertFalse(d["coverage_complete"])
        self.assertEqual(len([r for r in d["rows"] if r["kind"]=="relative_unresolved"]),6)
    def test_graph_snapshot(self):
        g=generate()
        self.assertEqual(g,load(OUT))
        self.assertEqual(len(g["edges"]),4)
        self.assertEqual([len(r["candidates"]) for r in g["edges"]],[3,3,2,2])
        self.assertEqual(g["edges"][3]["target"]["uid"],"EC.CRE.2008.ART.179.PAR.1")
        self.assertFalse(g["coverage_complete"])
        for r in g["edges"]:
            self.assertFalse(r["certified_legal_error"])
            self.assertEqual(r["f02"],"unknown")
            self.assertEqual(r["f03"],"unknown")
            if r["target"]["kind"]=="external":
                self.assertEqual(r["f01"],"unknown")
                self.assertIsNone(r["later_repeal"]["legal_cessation"])
                self.assertFalse(r["target"]["version_reviewed"])
                self.assertEqual(r["target_document_status"],"article_present_in_textual_copy")
        self.assertEqual(g["edges"][1]["later_repeal"]["source"]["source"],"ro578")
        self.assertEqual(g["edges"][1]["later_repeal"]["general_commencement_corroborated"],"2009-07-01")
        self.assertIsNone(g["edges"][1]["later_repeal"]["retained_scope_end"])

    def test_instrument_edges(self):
        g=generate()
        self.assertEqual(len(g["instrument_edges"]),2)
        self.assertEqual([r["origin"] for r in g["instrument_edges"]],
                         ["EC.CRE.2008.RT.ART.8","EC.CRE.2008.RT.ART.15"])
        for r in g["instrument_edges"]:
            self.assertIsNone(r["exact_target_article"])
            self.assertIsNone(r["target"]["article"])
            self.assertEqual(len(r["candidates"]),3)
            self.assertEqual(r["f02"],"unknown")
        self.assertEqual(g["instrument_edges"][0]["topical_leads"][0]["articles"],[40,41,42])
        self.assertEqual(g["instrument_edges"][1]["topical_leads"],[])
