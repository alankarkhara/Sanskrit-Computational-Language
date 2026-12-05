from pathlib import Path
import json
import unittest

from core080.rc3 import verified_report


class ReportTrustTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "sequence_evidence"
        self.record = json.loads((root / "letterA.json").read_text())
        self.context = {k: self.record[k] for k in ("owner_keys", "authority", "policy", "documents")}
        plan = self.record["plan"]
        self.context.update(task_id=plan["give"]["task_id"], source=plan["source"], choice="letterA")

    def test_fixture(self):
        self.assertEqual(verified_report(self.record, **self.context), {
            "verification": "verified", "delivery": "completed", "read": "completed", "document": "letterA"})

    def test_context_substitution(self):
        for key, value in (("authority", self.context["owner_keys"]["Sita"]), ("choice", "letterB"),
                           ("task_id", "another"), ("documents", {"letterA": "Altered."}),
                           ("policy", {"read": [], "deliver": []}), ("owner_keys", {})):
            with self.subTest(key=key):
                self.assertEqual(verified_report(self.record, **{**self.context, key: value}),
                                 {"verification": "failed"})

    def test_truncated_record(self):
        self.assertEqual(verified_report({}, **self.context), {"verification": "failed"})
