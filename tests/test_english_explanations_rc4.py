from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import unittest
from core080.clause_interpretation_rc4 import interpret,verify_report
from core080.paragraph_rc4 import rule
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_explanations_controls.json"

class EnglishExplanationsRC4(unittest.TestCase):
    def test_fixture_frozen(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "94cd40b18830b6fce4f222ec0d86a4e9325f02b696cfe43fcf07dcd09961d175")

    def test_scl_explanation_keeps_likelihood_separate_from_cause(self):
        def k(p=False,h=False,f=False,c=False):
            return rule("explanatory_claim_kind",purpose=p,hedged=h,figurative=f,causal_cue=c)
        self.assertEqual([k(True),k(h=True,c=True),k(f=True,c=True),k(c=True),k()],
                         ["objective","qualified_explanation","analogy_or_association",
                          "asserted_causal_relation","separate_claim"])

    def test_forged_equality_fails_replay(self):
        d=interpret("The platform is caught in a mechanical interaction between the lift and the spring. This creates vertical loads, like a wave, but which cause the platform to rise by up to 10 feet (100 meters).")
        bad=deepcopy(d);bad["explanation_review"]["items"][0]["magnitude"]["same_exact_value"]=True
        self.assertFalse(verify_report(bad))

    def test_integer_trailing_zeros_do_not_make_exact_value(self):
        d=interpret("The platform is caught in a mechanical interaction between the lift and the spring. This creates vertical loads, like a wave, but which cause the platform to rise by up to 330 feet (100 meters).")
        q=d["explanation_review"]["items"][0]["magnitude"]
        self.assertEqual(q["metre_values"],["12573/125","100"])
        self.assertEqual(q["comparison"],"rounding_compatible")
        self.assertFalse(q["same_exact_value"])

def check(case):
    def run(self):
        d=interpret(case["text"]);r=d["explanation_review"]
        self.assertTrue(verify_report(d))
        verify_spans(self,r,case["text"])
        self.assertFalse(r["executable_candidates"])
        self.assertFalse(d["executable_candidates"])
        if "absent" in case:
            self.assertFalse(any(c["kind"]==case["absent"] for c in r["items"]))
            return
        a,=[c for c in r["items"] if c["kind"]==case["kind"]]
        self.assertFalse(a["claim_verified"]);self.assertFalse(a["authority_inferred"])
        if a["kind"]=="association_without_causal_warrant":
            self.assertEqual(a["causal_claim_status"],"connection_may_be_absent")
            self.assertFalse(a["analogy"]["literal_identity_asserted"])
        if a["kind"]=="reason_with_scoped_exception":
            self.assertEqual(a["exception_source"]["text"],case["except"])
            self.assertEqual(a["scope"],"exception_limits_reason_only")
        if a["kind"]=="prior_belief_shapes_uptake":
            self.assertEqual(a["direction"],"existing_prejudice_contributes_to_story_reception")
            self.assertFalse(a["narrative_verifies_story"])
        if a["kind"]=="causal_chain_with_magnitude":
            self.assertEqual(a["magnitude"]["comparison"],case["pair"])
            self.assertEqual(a["magnitude"]["same_exact_value"],case["pair"]=="exact")
            self.assertFalse(a["comparison_is_identity"])
        if a["kind"]=="purpose_likelihood_and_comparison":
            self.assertEqual(a["objective_kind"],"objective")
            self.assertEqual(a["explanation"]["kind"],"qualified_explanation")
            self.assertEqual(a["comparative_usefulness_kind"],"separate_claim")
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishExplanationsRC4,"test_"+case["id"].replace("-","_"),check(case))
