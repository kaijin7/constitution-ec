"""Regresiones aritméticas independientes y trazabilidad de evidencia del art. 138."""
import hashlib
import json
import math
import unittest
from fractions import Fraction
from pathlib import Path


class Art138Tests(unittest.TestCase):
    def test_rounding(self) -> None:
        for n in range(1, 501):
            expected = math.ceil(Fraction(n, 2) + 1)
            self.assertEqual((n + 3) // 2, expected)
            self.assertEqual(expected - (n // 2 + 1), n % 2)
            for v in range(n + 2):
                self.assertEqual(expected <= v, n + 2 <= 2 * v)
            if n >= 4:
                self.assertLessEqual(expected, math.ceil(Fraction(2 * n, 3)))
        self.assertGreater(math.ceil(Fraction(3, 2) + 1), math.ceil(Fraction(6, 3)))

    def test_evidence_hashes(self) -> None:
        manifest = json.loads(Path("data/manifests/art138-evidence.json").read_text(encoding="utf-8"))
        self.assertEqual({s["id"] for s in manifest}, {"ro326", "ro584", "acta931", "dictamen4-20"})
        for source in manifest:
            self.assertRegex(source["sha256"], r"^[a-f0-9]{64}$")
            local = Path("data/raw") / (source["id"] + ".pdf")
            if local.exists():
                with local.open("rb") as stream:
                    self.assertEqual(hashlib.file_digest(stream, "sha256").hexdigest(), source["sha256"])
