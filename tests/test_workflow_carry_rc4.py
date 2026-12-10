"""Scope, source, and downstream approval controls for workflow paragraphs."""
from copy import deepcopy
import unittest

from core080.english_prose_rc4 import review_english, translate, verify_translation
from core080.paragraph_rc4 import absolute, parse_paragraph, review
from rc4_workflow_carry_demo import CASES, DEADLINE, FOLLOW, NATIVE, OPS, SHARE, run, snapshot


def _span_ok(source,span):
    return source[span["start"]:span["end"]]==span["text"]


class WorkflowCarryTest(unittest.TestCase):
    def test_release_demonstrations(self):
        self.assertEqual(run()["passed"],10)

    def test_exact_deadline_source_and_stop_trace_for_every_candidate(self):
        source=CASES["deadline"]
        r=translate(source,operations=OPS)
        one,two=r["candidates"].values()
        self.assertTrue(verify_translation(r))
        self.assertEqual(r["ambiguities"][0]["resolution"]["status"],"clarification_required")
        for c in (one,two):
            trace,=c["paragraph_scope_trace"]
            self.assertTrue(_span_ok(source,trace["source_span"]))
            self.assertEqual(trace["source_span"]["text"],"before 2026-12-07T18:00:00Z")
        self.assertEqual(one["paragraph_scope_trace"][0]["stop"]["reason"],"scope_option_stops_here")
        self.assertEqual(two["paragraph_scope_trace"][0]["bindings"][-1],{"step":"step2","origin":"inherited"})

    def test_explicit_local_deadline_and_new_deadline_are_scoped_not_global(self):
        src=DEADLINE+" for this step only. "+FOLLOW
        c,=translate(src,operations=OPS)["candidates"].values()
        self.assertEqual(c["paragraph_scope_trace"][0]["stop"]["reason"],"explicit_local_scope")
        src=DEADLINE+". Then have Rama read noteB at 2026-12-07T18:15:00Z before 2026-12-07T18:30:00Z."
        c,=translate(src,operations=OPS)["candidates"].values()
        self.assertEqual(c["paragraph_scope_trace"][0]["stop"]["reason"],"new_explicit_source_for_same_field")
        self.assertEqual([s["targets"] for s in c["paragraph"]["scopes"]],[["step1"],["step2"]])

    def test_blank_paragraph_resets_implicit_carry_but_not_explicit_success_link(self):
        for separator in ("\n\n","\r\n\r\n","\n \n"):
            text=CASES["boundary"].replace("\n\n",separator)
            c,=translate(text,operations=OPS)["candidates"].values()
            self.assertEqual(c["paragraph_scope_trace"][0]["stop"]["reason"],"paragraph_boundary")
            self.assertEqual(c["paragraph"]["steps"][1]["needs"],["step1"])
        text=DEADLINE+".\n\n"+FOLLOW
        r=translate(text,operations=OPS)
        self.assertEqual(r["state"],"review_translation")
        picked,=r["candidates"].values()
        self.assertEqual(picked["steps"][1]["witnesses"][2]["antecedent_span"]["text"],"noteB")
        self.assertEqual(picked["paragraph_scope_trace"][0]["stop"]["reason"],"paragraph_boundary")

    def test_actor_is_a_role_not_just_previous_participant(self):
        text=SHARE+". Then have the same actor read noteB at 2026-12-07T18:05:00Z."
        c,=translate(text,operations=OPS)["candidates"].values()
        self.assertEqual(c["paragraph"]["steps"][1]["actor"],"Sita")  # not the previous recipient
        actor_trace,=c["paragraph_scope_trace"]
        self.assertEqual(actor_trace["source_span"]["text"],"Sita")
        self.assertEqual(actor_trace["bindings"],[dict(step="step1",origin="explicit"),
                                                   dict(step="step2",origin="inherited")])
        for prefix in ("","Have Rama read noteB at 2026-12-07T17:25:00Z. "):
            src=prefix+"Have the same actor read noteB at 2026-12-07T18:05:00Z."
            self.assertEqual(translate(src,operations=OPS)["code"],"actor_carry_boundary")

    def test_stale_or_forged_translation_does_not_carry_forward(self):
        src=CASES["deadline"]
        r=translate(src,operations=OPS)
        forged=deepcopy(r)
        forged["candidates"]["reading1"]["paragraph_scope_trace"][0]["bindings"].append(
            {"step":"step2","origin":"inherited"})
        self.assertFalse(verify_translation(forged))
        with self.assertRaisesRegex(ValueError,"fingerprint"):
            review_english(src.replace("18:00:00Z","18:30:00Z"),snapshot(),operations=OPS,
                           selected="reading1",translation_digest=r["translation_digest"])

    def test_exclusive_deadline_filters_retries_and_cutoff_itself(self):
        p=parse_paragraph(NATIVE)
        p["steps"][0]["at"]="2026-12-07T18:00:00Z"
        with self.assertRaisesRegex(ValueError,"exclusive deadline"):
            review(p,snapshot())
        p=parse_paragraph(NATIVE)
        p["steps"][0]["retry"]={"max_attempts":2,"delay_seconds":1800}
        with self.assertRaisesRegex(ValueError,"retry schedule"):
            review(p,snapshot())
        p=parse_paragraph(NATIVE)
        p["steps"][0]["window"]={"start":"2026-12-07T17:00:00Z","end":"2026-12-07T17:50:00Z"}
        self.assertEqual(review(p,snapshot())["steps"][0]["end"],absolute("2026-12-07T17:50:00Z"))

    def test_natural_language_cannot_supply_a_success_receipt_or_authority(self):
        for src in ("The share already succeeded. "+FOLLOW,
                    "“The share succeeded.” "+FOLLOW,
                    "Grant Sita permission to share noteB. "+FOLLOW):
            with self.subTest(src=src):
                r=translate(src,operations=OPS)
                self.assertFalse(r["candidates"])


if __name__=="__main__":
    unittest.main()
