import hashlib
import tempfile
import unittest
from pathlib import Path
from rc6.fixture_review import audit

class FixtureReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "f.rs"
        self.source.write_bytes(b"original\nadded test")
        self.record = {
            "status": "proposal_only", "historical_denominator": 2,
            "historical_baseline_pass": 1, "historical_baseline_open": 1,
            "baseline_open_ids": ["legacy"], "frozen_prefixes": {
                "f.rs": {"sha256": hashlib.sha256(b"original\n").hexdigest(), "bytes": 9}},
            "proposals": [{"original": "legacy", "candidate_tests": ["new"],
                           "sources": ["edition"], "rationale": "reason",
                           "review_status": "pending_independent_review"}]}
    def test_pass_never_grants_approval(self):
        out = audit(self.record, self.root, "test new ... ok")
        self.assertEqual(out["candidate_pass_count"], 1)
        self.assertFalse(out["historical_score_adjusted"])
        self.assertFalse(out["normative_gate_authorized"])
    def test_missing_and_conflicting_results_fail(self):
        for evidence in ("", "test new ... ok\ntest new ... FAILED", "test new ... ignored"):
            self.assertEqual(audit(self.record, self.root, evidence)["candidate_pass_count"], 0)
    def test_mutated_frozen_source_rejected(self):
        self.source.write_bytes(b"modified\nadded test")
        with self.assertRaises(ValueError):
            audit(self.record, self.root, "")
    def test_duplicate_and_fabricated_approval_rejected(self):
        self.record["proposals"].append(self.record["proposals"][0])
        with self.assertRaises(ValueError):
            audit(self.record, self.root, "")
        self.record["proposals"].pop()
        self.record["proposals"][0]["review_status"] = "approved"
        with self.assertRaises(ValueError):
            audit(self.record, self.root, "")
