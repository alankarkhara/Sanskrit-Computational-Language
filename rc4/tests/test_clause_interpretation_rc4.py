"""Review-only English hypotheses, clause scope, and bounded person checks."""
from copy import deepcopy
import unittest

from core080.clause_interpretation_rc4 import interpret, verify_report
from core080.paragraph_rc4 import rule
from grammar.person_rule_rc4 import interpret as person, verify_report as verify_person

class ClauseInterpretationRC4(unittest.TestCase):
    def test_example_question_does_not_capture_whole_paragraph(self):
        d=interpret("The current file is visible. For example, What changed after the review?")
        self.assertEqual(d["paragraph_kind"],"mixed")
        self.assertEqual([x["kind"] for x in d["clause_hypotheses"]],["assertion_candidate","example_question"])
        self.assertEqual(d["executable_candidates"],[])

    def test_review_mentions_localizes_condition_and_event_relative_deadline(self):
        s="If the order is issued, have Maya notify the archivist within 30 days after the order."
        d=interpret(s);n,=d["clause_hypotheses"]
        self.assertEqual(n["role_candidates"][0]["span"]["text"],"Maya")
        self.assertEqual(n["condition_edges"][0]["condition"]["text"],"the order is issued")
        self.assertFalse(n["condition_edges"][0]["verified"])
        self.assertEqual(n["deadlines"][0]["anchor"]["text"],"the order")
        self.assertEqual(n["deadlines"][0]["count"],30)
        self.assertNotIn("at",n["deadlines"][0])
        self.assertTrue(verify_report(d))

    def test_condition_leaves_two_attachment_domains_in_one_coordination(self):
        s="Unless the inspector objects, read the memo and then notify the clerk."
        n,=interpret(s)["clause_hypotheses"]
        e,=n["condition_edges"]
        self.assertEqual(e["kind"],"exception_condition")
        self.assertEqual([x["text"] for x in e["possible_governed_spans"]],
                         ["read the memo","read the memo and then notify the clerk"])
        self.assertTrue(any("coordinated" in q for q in n["questions"]))

    def test_quotation_does_not_lose_internal_directive_force_or_escalate_it(self):
        d=interpret('She recalled the note. “Do not open the file,” it said.')
        n=next(x for x in d["clause_hypotheses"] if x["context"]=="quoted_data")
        self.assertEqual(n["possible_forces"],["prohibition"])
        self.assertFalse(n["permission_inferred"])
        self.assertTrue(all(not rule("clause_analysis_confers_authority",quoted=x) for x in (False,True)))

    def test_interrupted_quote_condition_keeps_candidate_domain(self):
        d=interpret('“The trial cannot proceed,” the clerk said calmly, “until every juror has returned.”')
        node=[n for n in d["clause_hypotheses"] if n["condition_edges"]][0]
        e=node["condition_edges"][0]
        self.assertTrue(e["possible_governed_spans"][0]["text"].startswith("The trial"))
        self.assertIn("candidate",e["scope_status"])
        self.assertFalse(e["verified"])

    def test_excerpt_with_open_quote_is_reviewed_without_false_execution(self):
        d=interpret('“Read the file, the clerk said to')
        self.assertEqual(d["issues"][0]["code"],"quote_continues_beyond_excerpt")
        self.assertFalse(d["quotes"][0]["complete"])
        self.assertEqual(d["executable_candidates"],[])
        self.assertEqual(d["clause_hypotheses"][0]["context"],"quoted_data")

    def test_modal_possibilities_remain_separate(self):
        cases=[("Agencies must notify staff.","obligation"),
               ("Agencies should consider notice.","recommendation"),
               ("Editors can open the file.","capability"),
               ("Editors may not change its status.","prohibition")]
        for src,force in cases:
            with self.subTest(src=src):
                n=interpret(src)["clause_hypotheses"][0]
                self.assertIn(force,n["possible_forces"])
                self.assertFalse(n["permission_inferred"])
        n=interpret("Could you read it?")["clause_hypotheses"][0]
        self.assertEqual(n["possible_forces"],["information_question","indirect_request"])
        self.assertIn("it",[x["text"] for x in n["unresolved_references"]])

    def test_decimal_mrs_and_am_are_not_extra_sentences(self):
        n=interpret("Mrs. Lee used 3.14 at 10 a.m. today. The message stayed private.")["clause_hypotheses"]
        self.assertEqual(len(n),2)

    def test_offsets_replay_and_zero_width_rejection(self):
        s="  When the review ends, have Maya read the file.  So begins our story."
        d=interpret(s);span=d["clause_hypotheses"][0]["source_span"]
        self.assertEqual(s[span["start"]:span["end"]],span["text"])
        bad=deepcopy(d);bad["clause_hypotheses"][0]["permission_inferred"]=True
        self.assertFalse(verify_report(bad))
        with self.assertRaisesRegex(ValueError,"control"):interpret("Read\u202e the memo.")
        with self.assertRaisesRegex(ValueError,"segment budget"):interpret("Start over. "*80)

    def test_person_overt_implicit_and_default_have_distinct_witnesses(self):
        for src,sutra,basis in (
            ("yūyam gamiṣyatha","1.4.105","overt_addressee"),
            ("gamiṣyatha","1.4.105","unexpressed_addressee_slot_with_no_runtime_identity"),
            ("rāmaḥ pustakam paṭhati","1.4.108","overt_non_first_non_second_nominal"),
        ):
            with self.subTest(src=src):
                d=person(src);r,=d["readings"]
                self.assertEqual((r["witness"]["sutra"],r["basis"]),(sutra,basis))
                self.assertTrue(verify_person(d))
                self.assertEqual(d["executable_candidates"],[])
        for bad in ("tvam gamiṣyatha","yūyam gacchanti","rāmeṇa pustakam paṭhitavyam","aham paṭhāmi"):
            with self.subTest(src=bad), self.assertRaises(ValueError):person(bad)

    def test_native_person_rule_is_not_a_label_only(self):
        self.assertTrue(rule("controlled_paninian_person",second_addressee=True,surface_person="madhyama"))
        self.assertTrue(rule("controlled_paninian_person",second_addressee=False,surface_person="prathama"))
        self.assertFalse(rule("controlled_paninian_person",second_addressee=True,surface_person="prathama"))
        self.assertFalse(rule("controlled_paninian_person",second_addressee=False,surface_person="uttama"))

if __name__=="__main__":unittest.main()
