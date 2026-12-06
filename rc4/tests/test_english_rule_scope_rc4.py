from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from core080.clause_interpretation_rc4 import interpret, verify_report
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_rule_scope_controls.json"

class EnglishRuleScopeRC4(unittest.TestCase):
    def test_fixture_is_frozen(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "b593e78659976e44a1f70e1a97c6a5257f871d75066fac61bd171262381de6a0")

    def test_nested_or_remains_part_of_excluded_qualification(self):
        s="Each team shall appoint, as the captain directs, a number of runners equal to the number of lanes: but no coach, or person holding a job of scheduling or training, shall be appointed a runner."
        r,=interpret(s)["normative_review"]["rules"]
        self.assertEqual([v["text"] for v in r["exclusions"]],
                         ["coach","person holding a job of scheduling or training"])

    def test_scope_replay_rejects_upgrading_authority(self):
        r=interpret("The committee shall have power to inspect the files; and nothing in this policy shall be construed as to prejudice any existing claims.")
        bad=deepcopy(r);bad["normative_review"]["rules"][0]["authority_inferred"]=True
        self.assertFalse(verify_report(bad))

def check(case):
    def run(self):
        s=case["text"]; report=interpret(s); n=report["normative_review"]
        self.assertTrue(verify_report(report))
        verify_spans(self,n,s)
        self.assertFalse(n["executable_candidates"])
        self.assertFalse(report["executable_candidates"])
        if case["expect"] is None:
            self.assertEqual(n["rules"],[])
            return
        x,=n["rules"]
        self.assertEqual(x["kind"],case["expect"])
        self.assertEqual(x["context"],"quoted_data" if case.get("quoted") else "ordinary_text")
        self.assertFalse(x["authority_inferred"])
        self.assertFalse(x["verified"])
        if x["kind"]=="priority":
            self.assertEqual([v["text"] for v in x["preferred_sources"]],case["sources"])
            self.assertEqual(x["displaced_source"]["text"],case["conflict"])
            self.assertEqual(x["bound_participants"]["text"],case["bound"])
            self.assertEqual(x["relation"],"overrides_on_conflict_only")
        if x["kind"]=="necessary_conditions":
            self.assertEqual(len(x["conditions"]),case["conditions"])
            self.assertEqual(x["connective"],"all")
            self.assertFalse(x["sufficient"])
            if "when" in case:self.assertEqual(x["conditions"][-1]["time"]["text"],case["when"])
        if x["kind"]=="power_with_savings":
            self.assertEqual(x["force"],"power_conferred_not_duty")
            if "holder" in case:self.assertEqual(x["holder"]["text"],case["holder"])
            if "saved" in case:self.assertEqual(x["preserved_claims"]["text"],case["saved"])
        if x["kind"]=="duty_with_exclusions":
            self.assertEqual(x["count"]["source"]["text"],case["count"])
            self.assertEqual([v["text"] for v in x["exclusions"]],case["exclusions"])
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishRuleScopeRC4,"test_"+case["id"].replace("-","_"),check(case))
