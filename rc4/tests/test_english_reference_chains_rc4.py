from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from core080.clause_interpretation_rc4 import interpret,verify_report
from core080.paragraph_rc4 import rule
from test_clause_time_grants_rc4 import verify_spans

FILE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_reference_chain_controls.json"

class EnglishReferenceChainsRC4(unittest.TestCase):
    def test_fixture_hash(self):
        self.assertEqual(sha256(FILE.read_bytes()).hexdigest(),
                         "7e56433401c7d20bce786fe19e8572db4f8909ccc2e4ba0d7fc9f72d9f42cc93")

    def test_native_refuses_multiple_or_conflicting_evidence(self):
        for args in ((False,True,1,False),(True,False,1,False),(True,True,2,False),(True,True,1,True)):
            self.assertFalse(rule("anchored_reference_candidate",**dict(zip(
                 ("evidenced","same_scope","matching","conflict"),args))))

    def test_replay_rejects_forged_event_authority(self):
        a=interpret("I helped Arun in finding his letters, after he had sorted them.")
        b=deepcopy(a);b["reference_chain_review"]["events"][0]["authority_inferred"]=True
        self.assertFalse(verify_report(b))

    def test_new_character_blocks_later_pronoun_binding(self):
        d=interpret("I saw the figure of a visitor. I watched as the shape came nearer and realized that it was the courier. Maria arrived. He approached.")
        q,=d["reference_chain_review"]["chains"]
        self.assertFalse(any(p["text"]=="He" for p in q["mentions"]))

    def test_unfinished_quote_has_no_addressee_candidate(self):
        d=interpret('He turned to Nadia, and said to her: “Hold the card, and tap the bell, and only once.')
        self.assertFalse(d["reference_chain_review"]["chains"])

def check(case):
    def run(self):
        d=interpret(case["text"]);r=d["reference_chain_review"]
        self.assertTrue(verify_report(d))
        verify_spans(self,r,case["text"])
        self.assertFalse(r["executable_candidates"])
        self.assertFalse(d["executable_candidates"])
        if "absent" in case:
            self.assertFalse(any(c["kind"]==case["absent"] for c in r["chains"]))
            self.assertFalse(r["focus"])
            return
        c,=[x for x in r["chains"] if x["kind"]==case["kind"]]
        self.assertEqual(c["referent"]["text"],case["target"])
        self.assertFalse(c["verified"])
        self.assertFalse(c["authority_inferred"])
        if "focused" in case:
            f,=r["focus"]
            self.assertEqual((f["event"]["text"],f["quantifier"]),(case["focused"],"exactly_once"))
            self.assertFalse(f["authority_inferred"])
        if case.get("no_focus"):self.assertFalse(r["focus"])
        if c["kind"]=="recognition_chain":
            self.assertEqual(c["observer"]["text"],"I")
            self.assertIn("He",[m["text"] for m in c["mentions"]])
        if c["kind"]=="contrastive_topic":
            self.assertEqual(c["contrast"]["participant"]["text"],"Mr. Lee")
            self.assertIn("worked us hard",c["contrast"]["work_contrast"]["text"])
        if c["kind"]=="assisted_prior_event":
            old,new=r["events"]
            self.assertEqual(new["helper"]["text"],"I")
            self.assertEqual(old["kartā"]["text"],case["target"])
            self.assertEqual(old["karma"],new["karma"])
            before,=r["event_relations"]
            self.assertEqual((before["earlier"],before["later"]),(old["trigger"],new["trigger"]))
    return run

for case in json.loads(FILE.read_text()):
    setattr(EnglishReferenceChainsRC4,"test_"+case["id"].replace("-","_"),check(case))
