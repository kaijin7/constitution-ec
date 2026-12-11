import unittest
from scripts.verify import audit_output


class AuditOutputTests(unittest.TestCase):
    def test_standard_and_wrapped(self):
        audit_output(["A","B","C"], "'A' depends on axioms: [propext,\n Classical.choice,\n Quot.sound]\n"
                     "'B' does not depend on any axioms\n"
                     "'C' depends on axioms: [propext]\n")

    def test_rejects_unapproved_or_incomplete(self):
        for output in (
            "'A' depends on axioms: [propext,\n sorryAx]\n",
            "'A' depends on axioms: [propext,\n extra]\n",
            "'A' depends on axioms: [propext,]\n",
            "'A' depends on axioms: [propext,propext]\n",
            "'A' depends on axioms: [propext\n",
            "'A' does not depend on any axioms\n'A' does not depend on any axioms\n",
            "'B' does not depend on any axioms\n",
        ):
            with self.subTest(output=output), self.assertRaises(SystemExit):
                audit_output(["A"],output)
