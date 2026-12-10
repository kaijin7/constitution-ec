"""Traceability of distinct documentary, mathematical and legal claims."""
import itertools
import json
import re
import unittest
from datetime import date
from pathlib import Path


def source_index():
    result = {}
    for path in sorted(Path("data/manifests").glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for row in payload if isinstance(payload, list) else [payload]:
            if "id" not in row:
                continue
            if row["id"] in result:
                raise ValueError("Duplicate source ID")
            result[row["id"]] = row
    return result


class CaseAuditTests(unittest.TestCase):
    def test_registry_integrity(self):
        registry = json.loads(Path("results/case-register.json").read_text(encoding="utf-8"))
        sources = source_index()
        self.assertEqual(len({r["id"] for r in registry}), len(registry))
        self.assertEqual(len(registry), 7)
        names = set()
        for path in Path("ConstitutionEC").glob("*.lean"):
            src = path.read_text(encoding="utf-8")
            ns, = re.findall(r"^namespace ([\w.]+)$", src, re.M)
            names.update(ns + "." + n for n in re.findall(r"^theorem (\w+)", src, re.M))
        for row in registry:
            self.assertFalse(row["certified_legal_error"])
            self.assertEqual(row["legal_status"], "UNRESOLVED")
            self.assertTrue(row["missing"])
            self.assertTrue(row["sources"])
            self.assertTrue(set(row["proofs"]) <= names)
            for locator in row["sources"]:
                source = sources[locator["id"]]
                self.assertRegex(source["sha256"], r"^[a-f0-9]{64}$")
                pages = source.get("paginas", source.get("pages"))
                self.assertTrue(locator["pages"])
                self.assertTrue(all(1 <= p <= pages for p in locator["pages"]))
        self.assertEqual(sum(r["classification"] == "PROBABLE" for r in registry), 1)
        self.assertEqual(sum(r["classification"] == "OFFICIALLY_ESTABLISHED" for r in registry), 1)

    def test_observations(self):
        registry = {r["id"]: r["facts"] for r in json.loads(Path("results/case-register.json").read_text(encoding="utf-8"))}
        vote = registry["EC-CRE-QUANT-CAND-0001"]
        self.assertLessEqual(vote["reported_new_threshold"], vote["recorded_yes"])
        self.assertLess(vote["recorded_yes"], vote["reported_old_threshold"])
        obs = registry["EC-CRE-TIME-OBS-0001"]
        self.assertEqual((date.fromisoformat(obs["voted"]) - date.fromisoformat(obs["received"])).days,
                         obs["elapsed_calendar_days"])
        self.assertIsNone(obs["second_comparable_obligation"])
        self.assertIsNone(registry["EC-CRE-REF-PILOT-0001"]["cessation"])
        self.assertIsNone(registry["EC-CRE-REF-PILOT-0001"]["inception"])
        lean = Path("ConstitutionEC/Art138Application.lean").read_text(encoding="utf-8")
        self.assertIn("def yesVotes : Nat := " + str(vote["recorded_yes"]), lean)
        self.assertIn("def received : Nat := 15", lean)
        self.assertIn("def voted : Nat := 35", lean)

    def test_window_oracle(self):
        # Independent finite brute-force oracle, including empty/reversed windows.
        universe = list(itertools.product(range(4), repeat=2))
        for n in range(4):
            for windows in itertools.product(universe, repeat=n):
                lower = max((a for a, _ in windows), default=0)
                fast = any(b < lower for _, b in windows)
                expected = not any(all(a <= t <= b for a,b in windows) for t in range(4))
                self.assertEqual(fast, expected)

    def test_suspension(self):
        row = next(r for r in json.loads(Path("results/case-register.json").read_text(encoding="utf-8"))
                   if r["id"] == "EC-CRE-SUSPENSION-OBS-0001")
        f = row["facts"]
        start, stop, resume, finish, deadline = (date.fromisoformat(f[k]) for k in
            ("first", "stop", "resume", "second", "reported_deadline"))
        self.assertEqual((finish-start).days, f["elapsed"])
        self.assertEqual((resume-stop).days, f["pause"])
        self.assertEqual((stop-start).days + (finish-resume).days, f["active"])
        self.assertEqual((deadline-finish).days, f["reported_margin"])
        self.assertIsNone(f["legal_authority"])
        import hashlib
        m = source_index()["acta930"]
        p = Path("data/raw/acta930.pdf")
        if p.exists():
            with p.open("rb") as stream:
                self.assertEqual(hashlib.file_digest(stream, "sha256").hexdigest(), m["sha256"])

    def test_reform_observation(self):
        row = next(r for r in json.loads(Path("results/case-register.json").read_text(encoding="utf-8"))
                   if r["id"] == "EC-CRE-REFORM-OBS-0001")
        f = row["facts"]
        self.assertGreaterEqual(3*f["initiative_signatures"], f["initiative_members"])
        self.assertLess(3*(f["initiative_signatures"]-1), f["initiative_members"])
        self.assertEqual(f["yes"]+f["no"]+f["blank"]+f["abstention"], f["registered"])
        self.assertIsNone(f["approval_members"])
        self.assertIsNone(f["normalized_timing"])
        lean = Path("ConstitutionEC/ReformProcedure.lean").read_text(encoding="utf-8")
        self.assertIn("fractionGate 1 3 (some 137) (some 46)", lean)
        self.assertIn("fractionGate 2 3 (some 137) (some 94)", lean)
