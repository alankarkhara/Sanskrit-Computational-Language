"""Edge probes for the website guide; these run the pinned local RC4 engine."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rc4"))
from core080.workflow_clarification_rc4 import confirm, dialogue
from rc4_workflow_carry_demo import snapshot
from rc4_workflow_clarification_demo import MULTI, OBJECT, OPS, SHARE, reply

class EngineGuideTests(unittest.TestCase):
    def ask(self, text, answers=None):
        return dialogue(text, operations=OPS, answers=answers)

    def choose(self, text, first="option2"):
        start = self.ask(text)
        return self.ask(text, [reply(start,first)])

    def test_deadline_is_exclusive_at_equality(self):
        result = self.choose(MULTI.replace("18:15:00Z","18:00:00Z"))
        self.assertEqual(result["status"], "revise_time_conflict")
        self.assertEqual(result["conflicts"][0]["at"], result["conflicts"][0]["cutoff"])

    def test_one_second_before_cutoff_preserves_success_question(self):
        result = self.choose(MULTI.replace("18:15:00Z","17:59:59Z"))
        self.assertEqual(result["question"]["kind"], "success_trigger")

    def test_lone_antecedent_does_not_invent_object_ambiguity(self):
        result = self.choose(OBJECT.replace("noteA and noteB","noteA"), "option1")
        self.assertEqual(result["status"], "confirm_interpretation")
        self.assertEqual(result["remaining_meanings"], 1)

    def test_no_trusted_anchor_no_invented_read_time(self):
        result=self.ask(SHARE+". Then have Rama read it 45 minutes after the share.")
        self.assertEqual(result["status"],"clarify_source")
        self.assertIn("trusted completion-time event",result["question"])
        self.assertEqual(result["executable_candidates"],[])

    def test_multiple_shares_require_which_step(self):
        source=SHARE+". Have Sita share noteA with Rama at 2026-12-07T17:35:00Z. Then have Rama read it at 2026-12-07T18:15:00Z after the share."
        result=self.ask(source)
        self.assertEqual(result["status"],"clarify_source")
        self.assertIn("Which earlier share",result["question"])

    def test_safely_refuse_unsupported_natural_prose(self):
        for text in ("Please take another look when it seems appropriate.", MULTI.replace("share.","share…")):
            with self.subTest(text=text):
                result=self.ask(text)
                self.assertEqual(result["status"],"unsupported")
                self.assertEqual(result["executable_candidates"],[])

    def test_unambiguous_control_still_needs_confirmation(self):
        source=MULTI.replace("18:00:00Z.","18:00:00Z for this step only.").replace("after the share.","after step 1 succeeds.")
        report=self.ask(source)
        self.assertEqual(report["status"],"confirm_interpretation")
        self.assertFalse(report["authority_inferred"])
        with self.assertRaises(ValueError):
            confirm(source,snapshot(),operations=OPS,dialogue_digest="wrong")
        result=confirm(source,snapshot(),operations=OPS,dialogue_digest=report["dialogue_digest"])
        self.assertEqual(result["workflow"]["review"]["state"], "ready")
        self.assertFalse(result["dialogue"]["authority_inferred"])

    def test_prior_answer_does_not_transfer_to_reworded_source(self):
        original=self.ask(MULTI)
        with self.assertRaises(ValueError):
            self.ask(MULTI.replace("18:00:00Z","18:10:00Z"),[reply(original,"option1")])

if __name__ == "__main__":
    unittest.main(verbosity=2)
