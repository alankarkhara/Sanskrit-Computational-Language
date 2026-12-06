"""Pre-frozen clause relation contrasts and technical scope guards."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest

from core080.clause_interpretation_rc4 import interpret,verify_report
from test_clause_time_grants_rc4 import verify_spans

FIXTURE=Path(__file__).resolve().parents[1]/"rc4_examples"/"english_relations_controls.json"

class EnglishRelationsRC4(unittest.TestCase):
    def test_fixture_hash(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "fa00a934c6f85dab9a4c5c7eedb82b37467d6cb11d4e6127ffad103601f20745")

    def test_nominal_list_binds_to_one_condition(self):
        d=interpret("If the observer sees a flare, lamp or beacon signal, the gate is not closed.")
        r,=d["clause_hypotheses"][0]["condition_edges"]
        self.assertEqual(r["condition"]["text"],"the observer sees a flare, lamp or beacon signal")
        self.assertEqual([x["text"] for x in r["arms"]],["flare","lamp","beacon"])
        self.assertEqual(r["category"]["text"],"signal")
        self.assertEqual(r["possible_governed_spans"][0]["text"],"the gate is not closed")
        self.assertEqual(r["connective"],"any")

    def test_scope_falsification_fails_replay(self):
        d=interpret("If the reader encounters a stop, skip or restart command, pending work is not resumed. This is discouraged. From version 2.4 the checker emits a ReviewWarning for it.")
        bad=deepcopy(d); bad["relation_review"]["items"][0]["version_scope"]="all_conditions"
        self.assertFalse(verify_report(bad))

    def test_inference_is_not_must_obligation(self):
        n,=interpret("It must be the alarm they are hearing.")["clause_hypotheses"]
        self.assertEqual(n["possible_forces"],["epistemic_inference"])
        m,=interpret("They must answer the alarm.")["clause_hypotheses"]
        self.assertEqual(m["possible_forces"],["obligation"])

def check(case):
    def run(self):
        d=interpret(case["text"]);r=d["relation_review"]
        self.assertTrue(verify_report(d))
        verify_spans(self,r,case["text"])
        self.assertFalse(r["executable_candidates"])
        self.assertFalse(d["executable_candidates"])
        if "absent" in case:
            self.assertFalse(any(c["kind"]==case["absent"] for c in r["items"]))
            return
        a,=[x for x in r["items"] if x["kind"]==case["kind"]]
        self.assertFalse(a["authority_inferred"]);self.assertFalse(a["verified"])
        if a["kind"]=="dialogue_inference":
            self.assertEqual(a["speaker"]["text"],case["value"])
            self.assertEqual(a["inference_force"],"epistemic")
            self.assertEqual(a["proposal_force"],"reported_proposal_not_performed")
        elif a["kind"]=="reported_listener_interval":
            self.assertEqual(a["prior_speaker"]["text"],case["value"])
            self.assertEqual(a["duration"]["text"],"from first to last")
        elif a["kind"]=="before_after_intervention":
            self.assertEqual(a["intervention_by"]["text"],case["value"])
            self.assertFalse(a["physical_prison"])
        elif a["kind"]=="append_then_display":
            self.assertEqual(a["method"]["text"],case["value"])
            self.assertEqual(a["procedure_status"],"described_not_run")
        elif a["kind"]=="versioned_alternatives":
            self.assertEqual(a["version_floor"]["text"],case["value"])
            self.assertEqual([x["text"] for x in a["alternatives"]],["stop","skip","restart"])
            self.assertEqual(a["version_scope"],"diagnostic_only_not_condition")
    return run

for case in json.loads(FIXTURE.read_text()):
    setattr(EnglishRelationsRC4,"test_"+case["id"].replace("-","_"),check(case))
