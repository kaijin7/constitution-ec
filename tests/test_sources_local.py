import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.check_sources import audit


class InventoryTest(unittest.TestCase):
    def test_synthetic_inventory(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifests").mkdir()
            (root / "raw").mkdir()
            sample = b"%PDF-synthetic"
            row = dict(id="a", sha256=hashlib.sha256(sample).hexdigest())
            manifest = root / "manifests/a.json"
            manifest.write_text(json.dumps(row), encoding="utf-8")
            with self.assertRaises(ValueError):
                audit(root)
            pdf = root / "raw/a.pdf"
            pdf.write_bytes(sample)
            self.assertEqual(audit(root), 1)
            pdf.write_bytes(sample + b"!")
            with self.assertRaises(ValueError):
                audit(root)
            pdf.write_bytes(sample)
            manifest.write_text(json.dumps([row, row]), encoding="utf-8")
            with self.assertRaises(ValueError):
                audit(root)
