import unittest

from rc5.runtime import analyze_prose
from rc6.review import Document
from rc6.workplace import analyze_workplace


class WorkplaceIntegration(unittest.TestCase):
    def test_raw_prose_kept_and_ambiguous_reference_protected(self):
        packet = {"language": "english", "source": "Use the packet from Tuesday for the reviewer handoff.", "context": {}}
        docs = [Document(i, i, ("packet",), "Tuesday", provenance="source:" + i) for i in ("clean", "annotated")]
        out = analyze_workplace(packet, docs, session="test", snapshot="t1")
        self.assertEqual(out["route"], "rc6_reference_review")
        self.assertEqual(out["rc5_report"], analyze_prose(packet))
        self.assertEqual(out["reference_review"]["status"], "needs_confirmation")
        self.assertFalse(out["reference_review"]["authorized"])

    def test_unsupported_prose_keeps_exact_report(self):
        packet = {"language": "english", "source": "Can Maya draft a new note while we wait for approval?", "context": {}}
        out = analyze_workplace(packet, [], session="test", snapshot="t1")
        self.assertEqual(out["route"], "rc5")
        self.assertEqual(out["rc5_report"], analyze_prose(packet))

    def test_distinguishes_two_versions_with_same_feature(self):
        packet = {"language": "english", "source": "Please pull the version with the new table and replace the copy in review.", "context": {}}
        docs = [Document(str(i), label, ("version",), features=("new table",), provenance=f"source:{i}")
                for i, label in enumerate(("Corrected units", "Earlier units"))]
        out = analyze_workplace(packet, docs, session="test", snapshot="t2")
        self.assertEqual(out["rc5_report"]["mode"], "ordinary_prose")
        self.assertEqual(out["route"], "rc6_reference_review")
        self.assertEqual(out["reference_review"]["status"], "needs_confirmation")
        self.assertFalse(out["reference_review"]["executed"])
