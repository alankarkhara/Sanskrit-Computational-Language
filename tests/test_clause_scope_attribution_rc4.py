from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest

from core080.clause_interpretation_rc4 import interpret, verify_report
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"clause_scope_fresh.json"

class ScopeAttributionRC4(unittest.TestCase):
    def test_fixture_frozen(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "24b250e6d3d3721a0433dc43aa18a3c949b5deca6d05def4b216743fb250d636")

    def test_coordinated_commands_remain_in_the_consequent(self):
        d=interpret("If it rains, close the gate, or call the ranger, whichever is easier.")
        e,=d["clause_hypotheses"][0]["condition_edges"]
        self.assertEqual(e["condition"]["text"],"it rains")
        self.assertIsNone(e["connective"])
        self.assertIn("close the gate",e["possible_governed_spans"][-1]["text"])

    def test_cannot_forge_attribution(self):
        d=interpret('Mira said to Alan: “Do not move the crate.”')
        bad=deepcopy(d)
        hit=next(a for n in bad["clause_hypotheses"] for a in n["attributions"])
        hit["verified"]=True
        self.assertFalse(verify_report(bad))

def test_for(case):
    def check(self):
        d=interpret(case["text"])
        self.assertTrue(verify_report(d))
        self.assertFalse(d["executable_candidates"])
        self.assertEqual(d["state"],"review_only")
        verify_spans(self,d,case["text"])
        nodes=d["clause_hypotheses"]
        self.assertTrue(all(not n["permission_inferred"] for n in nodes))
        if "segments" in case:self.assertEqual(len(nodes),case["segments"])
        edges=[e for n in nodes for e in n["condition_edges"]]
        if "condition" in case:
            edge,=edges
            self.assertEqual([x["text"] for x in edge["arms"]] or [edge["condition"]["text"]],
                             case["condition"])
            self.assertEqual(edge["connective"],case.get("join"))
            if "main" in case:
                self.assertEqual(edge["possible_governed_spans"][0]["text"],case["main"])
        if case.get("ambiguous"):
            self.assertEqual(edges,[])
            self.assertTrue(any(c["type"]=="condition_attachment_uncertain"
                               for n in nodes for c in n["cues"]))
        attrs=[(n,a) for n in nodes for a in n["attributions"]]
        if case.get("no_attribution"):self.assertEqual(attrs,[])
        if "force" in case:
            eligible=[n for n in nodes if not case.get("quoted") or n["context"]=="quoted_data"]
            self.assertTrue(any(case["force"] in n["possible_forces"] for n in eligible))
            if case.get("no_duty"):
                self.assertTrue(all("obligation" not in n["possible_forces"] for n in eligible))
        if any(x in case for x in ("speaker","addressee","addressee_conflict","stance")):
            (n,a),=attrs
            self.assertFalse(a["verified"])
            if case.get("quoted"):self.assertEqual(n["context"],"quoted_data")
            if "speaker" in case:self.assertEqual(a["speaker"]["text"],case["speaker"])
            if "addressee" in case:
                self.assertEqual({x["text"] for x in a["addressee_candidates"]},{case["addressee"]})
            if case.get("addressee_conflict"):
                self.assertTrue(a["addressee_conflict"])
                self.assertTrue(n["questions"])
            if "stance" in case:
                self.assertEqual(a["kind"],case["stance"])
                self.assertEqual(a["speaker"]["text"],case["holder"])
                self.assertEqual(a["proposition"]["text"],case["claim"])
    return check

for case in json.loads(FIXTURE.read_text()):
    setattr(ScopeAttributionRC4,"test_"+case["id"].replace("-","_"),test_for(case))
