"""Clarifications narrow intent without approving or rewriting a workflow."""
from copy import deepcopy
import unittest

from core080.workflow_clarification_rc4 import confirm, dialogue, verify_dialogue, group_paragraphs
from rc4_workflow_clarification_demo import MULTI, OBJECT, TRIGGER, run, reply
from rc4_workflow_carry_demo import OPS, SHARE, snapshot


class ClarificationTests(unittest.TestCase):
    def test_release_cases(self):
        self.assertEqual(run()["passed"],9)

    def test_scope_order_and_option_difference_are_source_bound(self):
        initial=dialogue(MULTI,operations=OPS)
        q=initial["question"]
        self.assertEqual(q["kind"],"deadline_scope")
        self.assertEqual([o["remaining_meanings"] for o in q["options"]],[2,2])
        conflict,=q["options"][1]["conflicts"]
        self.assertEqual((conflict["step"],conflict["at"],conflict["cutoff"]),
                         ("step2","2026-12-07T18:15:00Z","2026-12-07T18:00:00Z"))
        next_=dialogue(MULTI,operations=OPS,answers=[reply(initial,"option1")])
        self.assertEqual(next_["question"]["kind"],"success_trigger")
        self.assertIn("failure",next_["question"]["options"][0]["description"])

    def test_conflict_stops_followup_but_does_not_reinterpret_answer(self):
        initial=dialogue(OBJECT,operations=OPS)
        dead=dialogue(OBJECT,operations=OPS,answers=[reply(initial,"option2")])
        self.assertEqual(dead["remaining_meanings"],2)
        self.assertEqual(dead["status"],"revise_time_conflict")
        self.assertEqual(len(dead["history"]),1)
        self.assertIsInstance(dead["question"],str)
        self.assertEqual(dead["executable_candidates"],[])

    def test_reject_stale_out_of_order_and_out_of_menu(self):
        initial=dialogue(MULTI,operations=OPS)
        narrowed=dialogue(MULTI,operations=OPS,answers=[reply(initial,"option1")])
        for answers in ([reply(initial,"option99")],[reply(narrowed,"option1")],
                        [reply(initial,"option1"),reply(initial,"option1")]):
            with self.subTest(answers=answers),self.assertRaises(ValueError):
                dialogue(MULTI,operations=OPS,answers=answers)
        with self.assertRaises(ValueError):
            dialogue(MULTI.replace("18:00:00Z","18:10:00Z"),operations=OPS,answers=[reply(initial,"option1")])

    def test_reference_and_outcome_differences_cannot_merge_even_with_same_wording(self):
        base=dict(schema="scl.paragraph/1",task="same",scopes=[],steps=[
            dict(id="step1",actor="Sita",recipient="Rama",object="noteA",after=[])])
        for key,value in (("object","noteB"),("deadline","2026-12-07T18:00:00Z"),
                          ("guard",dict(fact="safe",is_=True)),("needs",["other"]),
                          ("recipient","Sita"),("expected_effect","transfer")):
            other=deepcopy(base)
            other["steps"][0][key]=value
            self.assertEqual(len(group_paragraphs({"a":{"paragraph":base},"b":{"paragraph":other}})),2,key)

    def test_unique_text_still_needs_current_explicit_fingerprint(self):
        source=TRIGGER.rstrip(".")+" succeeds."
        final=dialogue(source,operations=OPS)
        self.assertEqual(final["status"],"confirm_interpretation")
        self.assertEqual(final["paragraph"]["steps"][1]["needs"],["step1"])
        changed=deepcopy(final)
        changed["paragraph"]["steps"][1]["needs"]=[]
        self.assertFalse(verify_dialogue(changed))
        with self.assertRaises(ValueError):
            confirm(source,snapshot(),operations=OPS,dialogue_digest="stale")
        r=confirm(source,snapshot(),operations=OPS,dialogue_digest=final["dialogue_digest"])
        self.assertEqual(r["workflow"]["review"]["state"],"ready")
        self.assertFalse(r["dialogue"]["authority_inferred"])

    def test_backward_share_reference_needs_one_explicit_same_paragraph_anchor(self):
        read="Then have Rama read noteB at 2026-12-07T18:15:00Z after the share."
        for src in (SHARE+".\n\n"+read,
                    SHARE+". Have Sita share noteA with Rama at 2026-12-07T17:35:00Z. "+read):
            with self.subTest(src=src):
                r=dialogue(src,operations=OPS)
                self.assertEqual(r["status"],"clarify_source")
                self.assertIn("Which earlier share",r["question"])

    def test_relative_from_actual_success_is_not_fabricated(self):
        source=SHARE+". Then have Rama read it 45 minutes after the share."
        r=dialogue(source,operations=OPS)
        self.assertEqual(r["status"],"clarify_source")
        self.assertEqual(r["remaining_meanings"],0)
        self.assertIn("trusted completion-time event",r["question"])


if __name__=="__main__":
    unittest.main()
