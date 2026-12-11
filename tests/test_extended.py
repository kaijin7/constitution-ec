"""Independent calendar oracle and span-boundary regressions."""
import csv
from datetime import date
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from corpus import extract
from scan_extended import invalid_date, scan


class ExtendedTests(unittest.TestCase):
    def test_calendar_oracle(self):
        for year in range(1600, 2000):
            for month in range(14):
                for day in range(33):
                    try:
                        date(year, month, day)
                        expected = False
                    except ValueError:
                        expected = True
                    self.assertEqual(invalid_date(year, month, day), expected)
        for y in (0, 1900, 2000, 2100, 2400):
            self.assertEqual(invalid_date(y, 2, 29), y == 0 or y % 400 != 0)

    def test_spans(self):
        pages = ["PREÁMBULO\nArt. 1.- Artículos 2, 3 y 4 de la\nConstitución.\n"
                 "31 de abril de 2024\nNota:\nartículo 2, numeral 1 de esta\nConstitución.\n"
                 "Art. 2.- artículo 3 de\n\nla Constitución\n"
                 "artículo 1 de", "la Constitución\n"
                 "Art. 3.- 29 de febrero de 2000\nartículo 1 numeral 2 literal a) de la Constitución\n"
                 "DISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\n"
                 "Art. 1.- artículo 3 de esta Constitución\nDISPOSICIÓN FINAL"]
        dates, refs = scan("s", "h", pages, extract(pages, "h"))
        self.assertEqual([r["calendar_invalid"] for r in dates], [True, False])
        self.assertEqual([r["articles"] for r in refs], [[2,3,4], [2], [1], [3]])
        self.assertEqual(refs[0]["article_labels_present"], [True, True, False])
        self.assertEqual((refs[0]["first_line"], refs[0]["last_line"], refs[0]["column"]), (2,3,10))
        self.assertEqual(refs[1]["context"], "marked_note")
        self.assertEqual(refs[1]["numerals"], [1])
        self.assertEqual(refs[2]["context"], "unclassified")
        self.assertEqual(refs[2]["literal"], "a")
        self.assertTrue(refs[-1]["nearest_label"].endswith("RT.ART.1"))

    def test_snapshots(self):
        sources = json.loads(Path("data/manifests/cre.json").read_text(encoding="utf-8"))
        fingerprints = {s["id"]: s["sha256"] for s in sources}
        with Path("results/index.csv").open(encoding="utf-8", newline="") as f:
            index = {(r["source"], r["uid"]) for r in csv.DictReader(f)}
        for name in ("date-candidates", "reference-extended"):
            rows = json.loads(Path("results/" + name + ".json").read_text(encoding="utf-8"))
            self.assertTrue(rows)
            for r in rows:
                self.assertEqual(r["sha256"], fingerprints[r["source"]])
                self.assertEqual(r["legal_status"], "unresolved")
                self.assertLessEqual(r["first_line"], r["last_line"])
                self.assertLessEqual(r["last_line"] - r["first_line"], 2)
                if name == "date-candidates":
                    self.assertEqual(r["calendar_invalid"], invalid_date(r["year"], r["month"], r["day"]))
                else:
                    self.assertIn((r["source"], r["nearest_label"]), index)
                    self.assertEqual(r["article_labels_present"], [
                        (r["source"], "EC.CRE.2008.ART." + str(n)) in index for n in r["articles"]])

    def test_lean_date_snapshot(self):
        import re
        rows = json.loads(Path("results/date-candidates.json").read_text(encoding="utf-8"))
        expected = sorted({(r["year"], r["month"], r["day"], r["calendar_invalid"]) for r in rows})
        lean = Path("ConstitutionEC/CalendarSnapshot.lean").read_text(encoding="utf-8")
        actual = [(int(y), int(m), int(d), b == "true") for y, m, d, b in
                  re.findall(r"Calendar.Date.mk (\d+) (\d+) (\d+), (true|false)", lean)]
        self.assertEqual(actual, expected)

    def test_scope_guard(self):
        from scan_extended import constitutional_candidate
        for tail in (" de Colombia", " Política de 1998", " de 1998",
                     " de la República de Colombia", " de la República del Ecuador de 1998",
                     " de la República\n de otro Estado", " Federal", " 1998"):
            self.assertFalse(constitutional_candidate(tail), tail)
        for tail in (" de la República, mismo", " de la República\n en el sentido",
                     " del Ecuador.", " de la República del Ecuador.", " enmendada.",
                     ", tienen", "\nno se aplica", ""):
            self.assertTrue(constitutional_candidate(tail), tail)
        cases = [
            ("artículo 2 de la Constitución.", True),
            ("artículo 2 de la Constitución de Colombia.", False),
            ("artículo 2 de la Constitución Política de 1998.", False),
            ("artículo 2 de la Constitución de la República de Colombia.", False),
            ("artículo 2 de la Constitución de la República del Ecuador de 1998.", False),
            ("artículo 2 de la Constitución de la República del Ecuador.", True),
            ("artículo 2-A de la Constitución.", False),
            ("artículo 2 bis de la Constitución.", False),
            ("artículos 1, 2-A y 3 de la Constitución.", False),
            ("artículo 2 numeral 1-A de la Constitución.", False),
            ("artículo 2 de la Ley Orgánica.", False),
        ]
        for phrase, wanted in cases:
            pages=["PREÁMBULO\nArt. 1.- "+phrase+"\nArt. 2.- texto\n"
                   "DISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\n"
                   "Art. 1.- texto\nDISPOSICIÓN FINAL"]
            _,refs=scan("s","h",pages,extract(pages,"h"))
            self.assertEqual(bool(refs),wanted,phrase)
