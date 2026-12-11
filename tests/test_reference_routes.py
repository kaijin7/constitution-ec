from itertools import product
import unittest
from scripts.reference_routes import scan,OUT
from scripts.history_ledger import load

def synthetic(body):
    return scan("synthetic","h",["PREÁMBULO\nArt. 1.- "+body+
      "\nArt. 2.- texto\nDISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\n"
      "Art. 1.- texto\nDISPOSICIÓN FINAL"],"physical")

class ReferenceRouteTests(unittest.TestCase):
    def test_complete_lists(self):
        examples=[
            ("artículos 114 y 144 segundo inciso de la Constitución.",[114,144],[[],[{"kind":"PAR","value":2}]]),
            ("Arts. 416, num. 12; 289; 290; y, 291 de la Constitución.",[416,289,290,291],
             [[{"kind":"NUM","value":12}],[],[],[]]),
            ("artículos 1, 2 y 3 de esta Constitución.",[1,2,3],[[],[],[]]),
        ]
        for text,articles,paths in examples:
            rows=synthetic(text)
            self.assertEqual(len(rows),1,text)
            r=rows[0]
            self.assertEqual(r["kind"],"qualified_article_list",text)
            self.assertEqual([x["article"] for x in r["targets"]],articles)
            self.assertEqual([x["path"] for x in r["targets"]],paths)
            self.assertFalse(r["resolved"])
    def test_reject_partial(self):
        for text in ("artículos 1, 2.1 y 3 de la Constitución.",
                     "artículos 1 al 3 de la Constitución.",
                     "artículos 1, x y 3 de la Constitución.",
                     "artículos 1 y 2 de la Ley Orgánica.",
                     "artículos 1 y 2, numeral a) de la Constitución."):
            rows=synthetic(text)
            self.assertEqual(rows[0]["kind"],"unparsed_article_list",text)
            self.assertEqual(rows[0]["targets"],[],text)
        self.assertEqual(synthetic("artículos que se reformarán.")[0]["kind"],"generic_article_mention")
        row=synthetic("artículos 2 bis y 3 de la Constitución de Colombia.")[0]
        self.assertEqual(row["targets"][0]["suffix"],"bis")
        self.assertEqual(row["qualifier"],"qualified_unresolved")
        self.assertFalse(row["resolved"])
    def test_subdivisions_and_instrument(self):
        for text,kind,value in (("inciso segundo del artículo 408 de la Constitución.","PAR",2),
           ("segundo inciso del artículo 408 de la Constitución.","PAR",2),
           ("numeral 6 del artículo 120 de la Constitución.","NUM",6),
           ("literal a) del artículo 2 de la Constitución.","LIT","a")):
            r=synthetic(text)[0]
            self.assertEqual(r["kind"],"prefixed_subdivision")
            self.assertEqual(r["targets"][0]["path"],[{"kind":kind,"value":value}])
        for text in ("literal segundo del artículo 2 de la Constitución.",
                     "numeral a) del artículo 2 de la Constitución.",
                     "inciso a) del artículo 2 de la Constitución."):
            self.assertEqual(synthetic(text)[0]["kind"],"unparsed_subdivision",text)
        r=synthetic("Ley Orgánica de Elecciones")[0]
        self.assertEqual(r["kind"],"instrument_mention")
        self.assertEqual(r["targets"],[])
        self.assertFalse(r["resolved"])
    def test_snapshot(self):
        r=load(OUT)
        self.assertEqual(r["by_kind"],{"generic_article_mention":6,"instrument_mention":6,
            "qualified_article_list":18,"prefixed_subdivision":2})
        self.assertEqual(r["by_context"],{"unclassified":12,"marked_note":20})
        self.assertEqual(len(r["rows"]),32)
        self.assertTrue(all(not row["resolved"] for row in r["rows"]))
        typed=[row for row in r["rows"] if row["kind"] in ("qualified_article_list","prefixed_subdivision")]
        self.assertTrue(all(row["context"]=="marked_note" for row in typed))
        self.assertEqual(sum(len(row["targets"]) for row in typed),54)
