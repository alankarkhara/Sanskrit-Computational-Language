from hashlib import sha256
from pathlib import Path
import json
import unittest
from core080.clause_interpretation_rc4 import interpret, verify_report
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"clause_discourse_fresh.json"

class DiscourseFreshRC4(unittest.TestCase):
    def test_fixture_frozen(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "16580a354fd60e7a2fca3f3727d7f9e6b9f485189a7d94b2381351d6b6386c8a")

def test_for(case):
    def check(self):
        d=interpret(case["text"])
        verify_spans(self,d,case["text"])
        self.assertTrue(verify_report(d))
        self.assertFalse(d["executable_candidates"])
        self.assertEqual(d["state"],"review_only")
        self.assertTrue(all(not n["permission_inferred"] for n in d["clause_hypotheses"]))
        cs=[c for n in d["clause_hypotheses"] for c in n["cues"]]
        if "absent" in case:
            self.assertFalse(any(c["type"]==case["absent"] for c in cs))
        else:
            cue,=[c for c in cs if c["type"]==case["cue"]]
            self.assertEqual(cue["target"]["text"],case["value"])
            self.assertFalse(cue["verified"])
    return check

for case in json.loads(FIXTURE.read_text()):
    setattr(DiscourseFreshRC4,"test_"+case["id"].replace("-","_"),test_for(case))
