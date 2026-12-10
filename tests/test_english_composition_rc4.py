"""Frozen contrast fixtures and quote/role replay checks."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import unittest
from core080.clause_interpretation_rc4 import interpret,verify_report
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_composition_controls.json"

class EnglishCompositionRC4(unittest.TestCase):
    def test_fixture_hash(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "5185654d232eede1ad8e6f841ba095ae8c4b4945bc952100a84633e1b4ef2d0a")

    def test_when_is_not_a_speaker(self):
        d=interpret('When Lina entered, Omar went up to her and said, “Wait.”')
        a,=[x for n in d["clause_hypotheses"] for x in n["attributions"]]
        self.assertEqual(a["speaker"]["text"],"Omar")

    def test_associated_claim_is_not_runtime_fact(self):
        d=interpret("There is strong evidence the moon has an ocean that may be a place to look for life.")
        a=deepcopy(d);a["composition_review"]["items"][0]["life_confirmed"]=True
        self.assertFalse(verify_report(a))

    def test_rounded_journey_not_fact(self):
        d=interpret("The spacecraft is traveling 1.8 billion miles (2.9 billion kilometers) to reach the outpost in April 2030.")
        a,=d["composition_review"]["items"]
        self.assertEqual(a["magnitude"]["kilometre_values"],["2896819200","2900000000"])
        self.assertEqual(a["date_status"],"expected_arrival_not_achieved")

def check(case):
    def run(self):
        d=interpret(case["text"]);r=d["composition_review"]
        self.assertTrue(verify_report(d))
        verify_spans(self,r,case["text"])
        self.assertFalse(d["executable_candidates"]);self.assertFalse(r["executable_candidates"])
        if "absent" in case:
            self.assertFalse(any(a["kind"]==case["absent"] for a in r["items"]))
            return
        item,=[a for a in r["items"] if a["kind"]==case["kind"]]
        self.assertFalse(item["verified"]);self.assertFalse(item["authority_inferred"])
        if "actor" in case:self.assertEqual(item["speaker"]["text"],case["actor"])
        if "other" in case:self.assertTrue(any(a["kind"]==case["other"] for a in r["items"]))
        if item["kind"]=="appearance_and_speech":self.assertEqual(item["appearance_status"],"suggested_not_asserted")
        if item["kind"]=="attributed_opinion":self.assertFalse(item["nested_labels_are_claims"])
        if item["kind"]=="property_contrast": self.assertNotEqual(item["subject_environment"],item["contrasted_requirement"])
        if item["kind"]=="figurative_evaluation":self.assertFalse(item["literal_identity_asserted"])
        if item["kind"]=="counterfactual_with_reason":self.assertFalse(item["condition_asserted"])
        if item["kind"]=="proposed_method_with_alternative_amounts":
            self.assertFalse(item["performed"]);self.assertFalse(item["same_unit_conversion"])
        if item["kind"]=="hedged_evidence":self.assertFalse(item["life_confirmed"])
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishCompositionRC4,"test_"+case["id"].replace("-","_"),check(case))
