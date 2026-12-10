"""Test the deadline question renderer against protected engine output."""
from copy import deepcopy
import json
import unittest

from rc5.clarification_display import render_question
from rc5.e436_semantics import digest
from rc5.e446_hybrid import analyze, review_for_display, resume, confirm, handoff, receive
from rc5.test_integrated import packet, CK, CP, SK, SP


SOURCE = (
    "Have Rama share book with Sita at 2027-04-22T10:00:00Z before "
    "2027-04-22T11:00:00Z. Then have Sita read it at 2027-04-22T11:00:00Z."
)


class ClarificationDisplayTests(unittest.TestCase):
    def setUp(self):
        self.report = analyze(packet(SOURCE))
        self.preview = self.report["clarification_preview"]
        self.candidates = self.report["whole_review"]["review"]["candidates"]
        self.original = self.preview["question_text"]

    def test_exact_cutoff_scope_from_english_entry_point(self):
        original_report = deepcopy(self.report)
        report_digest = digest(self.report)
        self.assertEqual(
            render_question(self.preview, self.candidates),
            "Does the 2027-04-22T11:00:00Z cutoff apply only to sharing (step 1), "
            "or to both sharing (step 1) and reading (step 2)?",
        )
        self.assertEqual(self.report, original_report)
        self.assertEqual(digest(self.report), report_digest)
        self.assertFalse(self.report["authorized"])
        self.assertFalse(self.report["executed"])
        scopes = {
            len(candidate["semantic"][0]["deadline"]["scope"]):
            candidate["reviews"][1]["blockers"] for candidate in self.candidates
        }
        self.assertNotIn("scheduled_time_conflicts_with_deadline", scopes[1])
        self.assertIn("scheduled_time_conflicts_with_deadline", scopes[2])

    def test_display_entry_point_does_not_mutate_legacy_proof(self):
        p = packet(SOURCE)
        protected = analyze(p)
        signed_wire = handoff(p, "case", "head", SK)
        q = resume(p, "case", [], digest([]), CP)
        choice = next(o["answer"] for o in q["options"] if len(json.loads(o["answer"])["scope"]) == 1)
        signed_answer = confirm(p, "case", [], digest([]), CP, choice, CK)
        output = review_for_display(p)
        self.assertEqual(output["protected_report"], protected)
        self.assertIn("or to both sharing (step 1) and reading (step 2)", output["display_question"])
        self.assertEqual(receive(signed_wire, p["context"], "case", "head", SP, digest(SOURCE)), protected)
        q = resume(p, "case", [signed_answer], digest([signed_answer]), CP)
        self.assertEqual(q["status"], "unique_candidate")
        self.assertFalse(q["authorized"])
        self.assertFalse(q["executed"])

    def test_generic_fallback_and_option_order(self):
        self.assertEqual(
            render_question(self.preview),
            "Does the 2027-04-22T11:00:00Z cutoff apply only to step 1, "
            "or to both step 1 and step 2?",
        )
        reverse = deepcopy(self.preview)
        reverse["options"].reverse()
        self.assertEqual(
            render_question(reverse, self.candidates),
            render_question(self.preview, self.candidates),
        )
        disagree = deepcopy(self.candidates)
        disagree[0]["semantic"][1]["predicate"] = "unknown"
        self.assertIn("both sharing (step 1) and step 2", render_question(self.preview, disagree))

    def test_distinct_deadlines_keep_prior_question(self):
        for key, new in (("value", "2027-04-22T12:00:00Z"), ("zone", "UTC")):
            changed = deepcopy(self.preview)
            option = changed["options"][0]
            answer = json.loads(option["answer"])
            answer[key] = new
            option["answer"] = json.dumps(answer)
            self.assertEqual(render_question(changed, self.candidates), self.original)

    def test_invalid_options_keep_prior_question(self):
        for answer in (
            "{",
            "[]",
            '{"precision":"instant","scope":["step1","step1"],"value":"2027-04-22T11:00:00Z","zone":null}',
            '{"precision":"instant","scope":["step1","step2"],"scope":["step1"],"value":"2027-04-22T11:00:00Z","zone":null}',
        ):
            changed = deepcopy(self.preview)
            changed["options"][0]["answer"] = answer
            self.assertEqual(render_question(changed, self.candidates), self.original)
        changed = deepcopy(self.preview)
        changed["options"] = changed["options"][:1] * 2
        self.assertEqual(render_question(changed), self.original)
        self.assertIsNone(render_question(None))

    def test_real_legacy_question_unchanged(self):
        legacy = analyze(packet("Have Rama send book to Sita at 2027-04-22T10:00:00Z."))
        preview = legacy["clarification_preview"]
        self.assertEqual(preview["field"], "step1.predicate")
        self.assertEqual(render_question(preview), preview["question_text"])


if __name__ == "__main__":
    unittest.main()
