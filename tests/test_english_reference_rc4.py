from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from core080.clause_interpretation_rc4 import interpret,verify_report
from core080.paragraph_rc4 import rule
from grammar.voice_person_rc4 import interpret as sanskrit
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_reference_controls.json"

class EnglishReferenceRC4(unittest.TestCase):
    def test_frozen_controls(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "5637f908ffe1cf9346950f743c27a8e87b1764248f6ed1dd8e9632b2ddd4ebe8")

    def test_structurally_shared_role_frame(self):
        sa=sanskrit("rāmaḥ pustakaṃ paṭhati")["readings"][0]["role_frame"]
        en=interpret("The book was read by Rama.")["reference_review"]["events"][0]
        self.assertLessEqual(sa.keys(),en.keys())
        self.assertEqual(sa["predicate"],en["predicate"])
        self.assertFalse(en["authority_inferred"])

    def test_mixed_known_novel_context_keeps_scope(self):
        r=interpret("Maya told Priya she could sign.\n\nOnly Priya could sign.")["reference_review"]
        self.assertEqual(len(r["clarifications"]),1)

    def test_replay_rejects_question_selection(self):
        r=interpret("Maya told Priya she could sign.")
        forged=deepcopy(r)
        forged["reference_review"]["clarifications"]=[]
        self.assertFalse(verify_report(forged))

    def test_same_name_is_not_same_identity(self):
        r=interpret("Maya told Maya she could sign.")["reference_review"]
        self.assertEqual(r["state"],"context_missing")
        self.assertFalse(r["clarifications"])

    def test_ordered_projection_is_not_completed_fact(self):
        r=interpret("The rover could travel farther. After it completed its tests, and ESA extended the project, the mission team realized that the rover would reach the crater.")["reference_review"]
        self.assertEqual(len(r["event_relations"]),2)
        self.assertEqual(r["events"][0]["kartā"]["text"],"The rover")
        self.assertEqual(r["events"][-1]["mode"],"reported_projection_not_actual")
        self.assertFalse(r["events"][-1]["event_occurrence_verified"])

    def test_native_question_requires_candidates(self):
        self.assertEqual(rule("reference_review_status",quoted=False,recognized=True,
                              candidates=0,resolving_cues=0),"context_missing")
        self.assertEqual(rule("reference_review_status",quoted=False,recognized=False,
                              candidates=0,resolving_cues=0),"unsupported")

def check(case):
    def run(self):
        whole=interpret(case["text"])
        d=whole["reference_review"]
        self.assertTrue(verify_report(whole))
        verify_spans(self,d,case["text"])
        self.assertFalse(whole["executable_candidates"])
        self.assertFalse(d["executable_candidates"])
        self.assertEqual(d["state"],case["state"])
        self.assertTrue(all(not e["authority_inferred"] and not e["event_occurrence_verified"] for e in d["events"]))
        if "actor" in case:self.assertEqual(d["events"][-1]["kartā"]["text"],case["actor"])
        if "patient" in case:self.assertEqual(d["events"][-1]["karma"]["text"],case["patient"])
        if "basis" in case:self.assertTrue(any(x["basis"]==case["basis"] for x in d["references"]))
        if "choices" in case:
            q,=d["clarifications"]
            self.assertEqual([c["text"] for c in q["candidates"]],case["choices"])
            self.assertIn("Who could sign",q["question"])
        else:self.assertFalse(d["clarifications"])
        if case.get("reported_options"):self.assertEqual(d["references"][0]["state"],"reported_ambiguity")
        if case.get("agent_unknown"):self.assertIsNone(d["events"][-1]["kartā"])
        if case.get("ordered"):self.assertEqual(d["event_relations"][0]["relation"],"before")
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishReferenceRC4,"test_control_"+case["id"].replace("-","_"),check(case))
