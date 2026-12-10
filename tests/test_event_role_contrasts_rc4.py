"""Test four case/role distinctions against near neighbors and no-effects controls."""
import json
from copy import deepcopy
from itertools import permutations
from pathlib import Path
import unittest
from unittest.mock import patch

from grammar.causal_roles_rc4 import analyze_cause, verify_report
from grammar.event_role_contrasts_rc4 import _ENABLED


FIXTURES = {
    "2.3.66": ("agent_and_object_of_one_nominalized_event", (
        ("rocate me odanasya bhojanaṃ devadattena",
         {"nominalized_agent":"devadatta","nominalized_object":"odana","matrix_experiencer":"asmad"}),
        ("sādhu khalu payasaḥ pānaṃ yajñadattena",{"nominalized_agent":"yajñadatta","nominalized_object":"payas"}),
        ("devadattena odanasya bhojanam",{"nominalized_agent":"devadatta","nominalized_object":"odana"}),
    )),
    "2.3.19": ("companion_in_text", (
        ("putreṇa sahāgataḥ pitā",{"principal_arriver":"pitṛ","companion":"putra"}),
        ("putreṇa sārdham āgataḥ pitā",{"principal_arriver":"pitṛ","companion":"putra"}),
        ("sītā rāmeṇa saha āgatā",{"principal_arriver":"sītā","companion":"rāma"}),
    )),
    "1.4.27": ("prevention_in_text", (
        ("yavebhyo gā vārayati kṣetre",{"prevented_participant":"go","protected_from_contact":"yava","locus":"kṣetra"}),
        ("rāmaḥ yavebhyaḥ gāṃ vārayati",{"controller":"rāma","prevented_participant":"go","protected_from_contact":"yava"}),
        ("devadattaḥ yavebhyaḥ gāḥ nivartayati",{"controller":"devadatta","prevented_participant":"go",
                                                "protected_from_contact":"yava"}),
    )),
    "2.3.42": ("comparison_in_text", (
        ("māthurāḥ pāṭaliputrakebhyaḥ āḍhyatarāḥ",{"compared_group":"māthura","comparison_baseline":"pāṭaliputraka"}),
        ("māthurāḥ pāṭaliputrakebhyaḥ sukumāratarāḥ",{"compared_group":"māthura","comparison_baseline":"pāṭaliputraka"}),
        ("pāṭaliputrakāḥ māthurebhyaḥ āḍhyatarāḥ",{"compared_group":"pāṭaliputraka","comparison_baseline":"māthura"}),
    )),
}
CONTROLS={
    "odanasya pākaḥ brāhmaṇānāṃ ca prādurbhāvaḥ":"separate_nominalized_events_in_text",
    "bhavataḥ śāyikā":"agent_genitive",
    "apāṃ sraṣṭā":"object_genitive",
    "rāmaḥ pustakam dīpena paṭhati":"no_causative_claim_identified",
    "rāmaḥ grāmāt gacchati":"no_causative_claim_identified",
    "rāmaḥ corāt bibheti":"fear_relation_in_text",
    "himavato gaṅgā prabhavati":"site_of_first_appearance_in_text",
    "rocate me odanasya bhojanaṃ devadattasya":"rejected",
    "rāmaḥ dīpena saha āgataḥ":"rejected",
    "rāmaḥ grāmāt gāṃ vārayati":"rejected",
    "māthurāḥ grāmāt āḍhyatarāḥ":"rejected",
}


def observe(text):
    try:
        report=analyze_cause(text)
    except ValueError:
        return dict(kind="rejected")
    row,=report["readings"]
    assert verify_report(report) and report["state"]=="review_only" and not report["executable_candidates"]
    assert not any(report[flag] for flag in ("event_truth_verified","causal_link_verified",
                                             "causal_mechanism_inferred","authority_inferred"))
    return dict(kind=row["relation"]["kind"],report=report)


def evidence():
    results={}
    for rule,(kind,cases) in FIXTURES.items():
        records=[]
        for source,gold_roles in cases:
            with patch.dict(_ENABLED,{rule:False}):
                before=observe(source)
            after=observe(source)
            assert before["kind"]=="rejected" and after["kind"]==kind
            row,=after["report"]["readings"]
            assert {r:b["lemma"] for r,b in row["bindings"].items()}==gold_roles
            assert [w["sutra"] for w in row["rule_witnesses"]]==[rule]
            records.append(dict(source=source,expected_roles=gold_roles,rule_disabled=before,rule_enabled=after))
        results[rule]=records
    control_rows=[]
    for text,kind in CONTROLS.items():
        with patch.dict(_ENABLED,dict.fromkeys(_ENABLED,False)):
            before=observe(text)
        after=observe(text)
        assert before==after and after["kind"]==kind
        control_rows.append(dict(source=text,expected_kind=kind,result=after))
    return dict(cases=results,controls=control_rows,
                counts={rule:dict(disabled=0,enabled=len(rows),total=len(rows)) for rule,rows in results.items()},
                controls_preserved=len(control_rows))


class EventRoleContrastsTest(unittest.TestCase):
    def test_four_bounded_ablations_and_controls(self):
        r=evidence()
        self.assertEqual(r["counts"],{rule:{"disabled":0,"enabled":3,"total":3} for rule in FIXTURES})
        self.assertEqual(r["controls_preserved"],11)

    def test_nominalized_roles_never_attach_to_matrix_or_another_event(self):
        report=analyze_cause("rocate me odanasya bhojanaṃ devadattena")
        row,=report["readings"]
        self.assertEqual(row["bindings"]["matrix_experiencer"]["attached_to"],"matrix_evaluation")
        self.assertEqual(row["bindings"]["nominalized_agent"]["attached_to"],"nominalized_event")
        self.assertEqual(row["bindings"]["nominalized_object"]["attached_to"],"nominalized_event")
        self.assertEqual(report["status"],"clarification_required")
        control,=analyze_cause("odanasya pākaḥ brāhmaṇānāṃ ca prādurbhāvaḥ")["readings"]
        self.assertEqual([(e["action"],e["participant"]["role"]) for e in control["relation"]["events"]],
                         [("cook","object"),("appear","agent")])
        self.assertEqual(control["rule_witnesses"],[])
        with self.assertRaises(ValueError):
            analyze_cause("rocate me devadattena pānaṃ odanasya")

    def test_companion_agreement_boundary_and_exact_spans(self):
        text=" putreṇa  sahāgataḥ pitā "
        report=analyze_cause(text)
        row,=report["readings"]
        for span in (row["predicate_span"],row["comitative_marker_span"],
                     *(v["span"] for v in row["bindings"].values())):
            self.assertEqual(span["text"],text[span["start"]:span["end"]])
        self.assertEqual(row["normalized_joined_predicate"],["saha","āgataḥ"])
        self.assertFalse(row["relation"]["independent_joint_action_inferred"])
        forged=deepcopy(report)
        forged["readings"][0]["bindings"]["companion"]["lemma"]="dīpa"
        self.assertFalse(verify_report(forged))
        for text in ("sītā rāmeṇa saha āgataḥ","putreṇa pitā sahāgataḥ","rāmaḥ sītā saha āgataḥ"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                analyze_cause(text)

    def test_risk_prevention_and_locus_do_not_establish_departure(self):
        report=analyze_cause("yavebhyo gā vārayati kṣetre")
        row,=report["readings"]
        self.assertEqual([(r,b["lemma"]) for r,b in row["bindings"].items()],
                         [("prevented_participant","go"),("protected_from_contact","yava"),("locus","kṣetra")])
        self.assertEqual(row["relation"]["actual_departure"],"not_established")
        self.assertEqual(row["relation"]["successful_prevention"],"not_established")
        self.assertEqual(row["missing_roles"],["controller"])
        with self.assertRaises(ValueError):
            analyze_cause("gā yavebhyo vārayati")

    def test_comparison_word_order_does_not_pick_baseline(self):
        for tokens in permutations(("māthurāḥ","pāṭaliputrakebhyaḥ","āḍhyatarāḥ")):
            row,=analyze_cause(" ".join(tokens))["readings"]
            self.assertEqual(row["bindings"]["comparison_baseline"]["lemma"],"pāṭaliputraka")
            self.assertEqual(row["relation"]["direction"],"greater")
            self.assertFalse(row["relation"]["origin_inferred"])
        with self.assertRaises(ValueError):
            analyze_cause("māthurāḥ māthurebhyaḥ āḍhyatarāḥ")


if __name__=="__main__":
    import sys
    if len(sys.argv)==2 and sys.argv[1].endswith(".json"):
        Path(sys.argv[1]).write_text(json.dumps(evidence(),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    else:
        unittest.main()
