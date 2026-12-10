from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from core080.clause_interpretation_rc4 import interpret,verify_report
from core080.paragraph_rc4 import rule
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_times_worlds_controls.json"

class EnglishTimesWorldsRC4(unittest.TestCase):
    def test_freeze(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "9785abe1a0e425c1761508137451a36e61148713c782f09b2fe136e2ba90a6e0")

    def test_diary_heading_is_not_an_exact_date(self):
        d=interpret("_4 March._--I stationed a guard at the doorway last night, and told him to keep notes, and gave him instructions that if anything moved he was to call me.")
        c,=d["time_world_review"]["items"]
        self.assertEqual(c["narration_date_mention"]["text"],"4 March")
        self.assertIsNone(c["exact_date"])
        self.assertFalse(c["condition_observed"])

    def test_report_never_claims_condition_observed(self):
        d=interpret("Maya told the guard that if the alarm rang he was to call her.")
        bad=deepcopy(d);bad["time_world_review"]["items"][0]["condition_observed"]=True
        self.assertFalse(verify_report(bad))

    def test_world_selection_native(self):
        for report,scenario,cf,w in ((True,True,False,"reported_conditional"),(False,True,True,"hypothetical"),
                                      (False,False,False,"asserted_in_text"),(False,True,False,"conditional")):
            self.assertEqual(rule("prose_event_world",reported=report,conditional=scenario,counterfactual=cf),w)

def check(case):
    def run(self):
        d=interpret(case["text"]);r=d["time_world_review"]
        self.assertTrue(verify_report(d))
        verify_spans(self,r,case["text"])
        self.assertFalse(r["executable_candidates"])
        self.assertFalse(d["executable_candidates"])
        if "absent" in case:
            self.assertFalse(any(c["kind"]==case["absent"] for c in r["items"]))
            return
        x,=[y for y in r["items"] if y["kind"]==case["kind"]]
        self.assertFalse(x["authority_inferred"])
        self.assertFalse(x["occurrence_verified"])
        if "other" in case:
            y,=[y for y in r["items"] if y["kind"]==case["other"]]
            self.assertEqual(y["calendar_scale"],"century")
            self.assertIsNone(y["event_date"])
        if x["kind"]=="temporal_attitude":
            self.assertEqual(x["theme"]["text"],case["target"])
            self.assertNotEqual(x["earlier"]["evaluation"],x["later"]["evaluation"])
        if x["kind"]=="relative_past":
            self.assertEqual(x["count"],case["elapsed"])
            self.assertEqual(x["anchor_kind"],"narration_time")
            self.assertIsNone(x["anchor_date"]);self.assertIsNone(x["event_date"])
        if x["kind"]=="reported_condition":
            self.assertEqual(x["addressee"]["text"],case["target"])
            self.assertEqual(x["world"],"reported_conditional")
            self.assertFalse(x["condition_observed"])
            self.assertFalse(x["consequent_observed"])
        if x["kind"]=="counterfactual_revision":
            self.assertEqual(x["world"],"hypothetical")
            self.assertFalse(x["present_intent"])
            self.assertEqual(x["antecedent"]["text"] if x["antecedent"] else None,case.get("target"))
        if x["kind"]=="alternative_timing":
            self.assertEqual(x["world"],"hypothetical")
            self.assertEqual([q["kind"] for q in x["branches"]],case["branches"])
            self.assertTrue(all(not q["occurrence_verified"] for q in x["branches"]))
            self.assertIsNone(x["actual_branch"])
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishTimesWorldsRC4,"test_"+case["id"].replace("-","_"),check(case))
