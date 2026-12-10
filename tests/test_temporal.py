"""Regresiones de divergencia y verificación documental local."""
import hashlib
import json
import unittest
from pathlib import Path
from fractions import Fraction
from math import ceil


class TemporalTests(unittest.TestCase):
    def test_gap(self) -> None:
        for n in range(10, 501):
            a, b = ceil(Fraction(n, 2) + 1), ceil(Fraction(2 * n, 3))
            self.assertLess(a, b)
            self.assertLessEqual(a, n)
            self.assertEqual([v for v in range(n + 1) if a <= v < b], list(range(a, b)))
        for n, lo, hi in [(137, 70, 91), (151, 77, 100)]:
            self.assertEqual([v for v in range(n+1) if n+2 <= 2*v and 3*v < 2*n], list(range(lo,hi+1)))

    def test_lofl_manifest(self) -> None:
        s = json.loads(Path("data/manifests/lofl2025.json").read_text(encoding="utf-8"))
        self.assertEqual(s["vigencia_al_corte"], "no acreditada")
        self.assertRegex(s["sha256"], r"^[a-f0-9]{64}$")
        p = Path("data/raw/lofl2025.pdf")
        if p.exists():
            with p.open("rb") as stream:
                self.assertEqual(hashlib.file_digest(stream,"sha256").hexdigest(), s["sha256"])
