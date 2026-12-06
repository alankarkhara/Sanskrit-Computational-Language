from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from core080.clause_interpretation_rc4 import interpret,verify_report
from core080.paragraph_rc4 import rule
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_arguments_controls.json"

class EnglishArgumentsRC4(unittest.TestCase):
    def test_fixture_hash(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "b352914bce16c4b21a29227b146625b03c2bab9d01dc24a02fa6b729056cc71f")

    def test_needs_local_answer_and_support_outside_quotes(self):
        self.assertEqual(rule("argument_question_usage",answer_evidenced=True,supporting_run=True,quoted=False),"argumentative")
        for a,s,q in ((False,True,False),(True,False,False),(True,True,True)):
            self.assertEqual(rule("argument_question_usage",answer_evidenced=a,supporting_run=s,quoted=q),"unresolved")

    def test_paragraph_break_blocks_stance_inference(self):
        r=interpret("Do the scratches prove the key was forced?\n\nI think not. Why is the handle clean? Why does the lock work?")
        self.assertFalse(r["argument_review"]["items"])

    def test_story_quote_does_not_become_author_stance(self):
        r=interpret('“In this handbook is offered not so much a list of answers, as the company of a mentor.”')
        self.assertFalse(r["argument_review"]["items"])

    def test_replay_rejects_forged_truth(self):
        r=interpret("In this handbook is offered not so much a list of answers, as the company of a mentor.")
        bad=deepcopy(r);bad["argument_review"]["items"][0]["claim_verified"]=True
        self.assertFalse(verify_report(bad))

def check(case):
    def run(self):
        d=interpret(case["text"]);r=d["argument_review"]
        self.assertTrue(verify_report(d))
        verify_spans(self,r,case["text"])
        self.assertFalse(r["executable_candidates"]);self.assertFalse(d["executable_candidates"])
        if "absent" in case:
            self.assertFalse(any(c["kind"]==case["absent"] for c in r["items"]))
            return
        c,=[x for x in r["items"] if x["kind"]==case["kind"]]
        self.assertFalse(c["claim_verified"]);self.assertFalse(c["authority_inferred"])
        if c["kind"]=="contrastive_framing":self.assertEqual(c["emphasized"]["text"],case["target"])
        elif c["kind"]=="attribution_with_disagreement":
            self.assertEqual(c["claim_holder"]["text"],case["target"])
            self.assertEqual(len(c["claims"]),case["claims"])
            self.assertEqual(c["author_stance"],"does_not_endorse")
        elif c["kind"]=="synopsis":self.assertEqual(c["force"],"outline_not_full_argument")
        elif c["kind"]=="rhetorical_rejection_chain":
            self.assertEqual(c["author_answer"]["text"],"I think not.")
            self.assertGreaterEqual(len(c["supporting_questions"]),2)
        elif c["kind"]=="rhetorical_conditional_support":
            self.assertEqual(c["premise_world"],"hypothetical_argument_not_verified")
            self.assertIn("probable",c["author_conclusion"]["text"])
        elif c["kind"]=="criticized_examples":
            self.assertEqual(c["author_stance"],"examples_not_endorsed")
            self.assertTrue(c["illustrative_question"]["text"].endswith("?"))
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishArgumentsRC4,"test_"+case["id"].replace("-","_"),check(case))
