"""Paired Sanskrit causative, prior-time, instrument, and source controls."""
import copy
from itertools import permutations
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from grammar.causal_roles_rc4 import _CAUSEE_CASES, _HETAU_PROFILES, analyze_cause, verify_report
from core080.paragraph_rc4 import parse_paragraph, review


class CausalRoleTests(unittest.TestCase):
    def one(self,text):
        r=analyze_cause(text)
        self.assertEqual(r["state"],"review_only")
        for flag in ("event_truth_verified","causal_link_verified","causal_mechanism_inferred","authority_inferred"):
            self.assertIs(r[flag],False)
        self.assertEqual(r["executable_candidates"],[])
        row,=r["readings"]
        return r,row

    def test_motion_word_order(self):
        for p in permutations(("rāmaḥ","bālam","grāmam","gamayati")):
            with self.subTest(p=p):
                r,a=self.one(" ".join(p))
                self.assertEqual(r["construction"],"causative")
                self.assertEqual({k:v["lemma"] for k,v in a["bindings"].items()},
                                 {"causer":"rāma","causee":"bāla","goal":"grāma"})
                self.assertEqual(a["relation"]["caused_action"],"go")
                self.assertEqual({v["sutra"] for v in a["rule_witnesses"]},
                                 {"3.1.26","1.4.55","1.4.52"})

    def test_recitation_word_order(self):
        for p in permutations(("sītā","māṇavakaṃ","vedaṃ","pāṭhayati")):
            with self.subTest(p=p):
                _,a=self.one(" ".join(p))
                self.assertEqual(a["relation"]["caused_action"],"recite")
                self.assertEqual({k:v["lemma"] for k,v in a["bindings"].items()},
                                 {"causer":"sītā","causee":"māṇavaka","recited_content":"veda"})

    def test_syncretism_never_uses_order_as_tiebreaker(self):
        r=analyze_cause("rāmau bālau gamayataḥ")
        self.assertEqual(r["status"],"multiple_readings")
        self.assertEqual({(a["bindings"]["causer"]["lemma"],a["bindings"]["causee"]["lemma"])
                          for a in r["readings"]},{("rāma","bāla"),("bāla","rāma")})

    def test_causer_agreement_does_not_constrain_causee_number(self):
        _,a=self.one("rāmau bālam grāmam gamayataḥ")
        self.assertEqual((a["bindings"]["causer"]["number"],a["bindings"]["causee"]["number"]),
                         ("dvivacana","ekavacana"))
        with self.assertRaisesRegex(ValueError,"role reading"):
            analyze_cause("rāmaḥ bālam gamayataḥ")

    def test_negation_is_not_positive_causation(self):
        _,a=self.one("rāmaḥ bālam na gamayati")
        self.assertEqual(a["relation"]["polarity"],"negated_in_text")
        self.assertEqual(a["negation"]["text"],"na")
        with self.assertRaisesRegex(ValueError,"directly before"):
            analyze_cause("na rāmaḥ bālam gamayati")

    def test_missing_causee_or_causer_asks(self):
        for text,role in (("rāmaḥ gamayati","causee"),("bālam gamayati","causer"),
                          ("rāmaḥ bālam pāṭhayati","recited_content")):
            with self.subTest(text=text):
                r,a=self.one(text)
                self.assertEqual(r["status"],"clarification_required")
                self.assertEqual([q["role"] for q in a["questions"]],[role])
                self.assertNotIn(role,a["bindings"])

    def test_instrument_source_and_order_do_not_become_causal_claims(self):
        for text,kind,rule in (
            ("rāmaḥ pustakam dīpena paṭhati","instrument","1.4.42"),
            ("rāmaḥ grāmāt gacchati","source","1.4.24"),
        ):
            with self.subTest(text=text):
                _,a=self.one(text)
                self.assertEqual(a["relation"]["kind"],"no_causative_claim_identified")
                x,=a["means_or_source_roles"]
                self.assertEqual((x["kind"],x["witness"]["sutra"]),(kind,rule))
        _,a=self.one("pustakam paṭhitvā ; rāmaḥ gacchati")
        self.assertEqual(a["relation"]["kind"],"prior_event_before_main_event")

    def test_unsupported_constructions_do_not_fallback(self):
        for text in ('"rāmaḥ bālam gamayati"',"mā rāmaḥ bālam gamayati",
                     "rāmaḥ bālena gamayati","rāmaḥ bālam gamayatu",
                     "rāmaḥ bālam pāṭhayati gamayati","rāmaḥ bālam pustakam pāṭhayati"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                analyze_cause(text)

    def test_offsets_provenance_and_replay(self):
        text="  sītā   māṇavakaṃ vedaṃ  pāṭhayati  "
        r,a=self.one(text)
        for span in [a["finite_verb"]["span"],*(v["span"] for v in a["bindings"].values())]:
            self.assertEqual(span["text"],text[span["start"]:span["end"]])
        self.assertTrue(verify_report(r))
        changed=copy.deepcopy(r)
        changed["causal_link_verified"]=True
        self.assertFalse(verify_report(changed))

    def test_documented_kr_pair_has_one_role_projection(self):
        # Khimji §3.3 ex. 4, normalized to citation-style IAST.
        variants=(("svāmī bhṛtyaṃ kaṭaṃ kārayati","dvitīyā"),
                  ("svāmī bhṛtyena kaṭaṃ kārayati","tṛtīyā"))
        for text,case in variants:
            with self.subTest(text=text):
                _,a=self.one(text)
                self.assertEqual({k:v["lemma"] for k,v in a["bindings"].items()},
                                 {"causer":"svāmin","causee":"bhṛtya","made_object":"kaṭa"})
                self.assertEqual(a["relation"]["causee"]["case"],case)
                self.assertEqual(a["relation"]["caused_action"],"make")
                ids={w["sutra"] for w in a["rule_witnesses"]}
                self.assertIn("1.4.53",ids)
                self.assertNotIn("1.4.52",ids)
                self.assertEqual("2.3.18" in ids,case=="tṛtīyā")

    def test_case_only_ablation_holds_words_and_frame_fixed(self):
        # Remove only the extra instrumental option; all new vocabulary remains.
        with patch.dict(_CAUSEE_CASES,{"making_mat":frozenset({"dvitīyā"})}):
            self.one("svāmī bhṛtyaṃ kaṭaṃ kārayati")
            with self.assertRaisesRegex(ValueError,"role reading"):
                analyze_cause("svāmī bhṛtyena kaṭaṃ kārayati")
        self.one("svāmī bhṛtyena kaṭaṃ kārayati")

    def test_plain_action_and_tool_controls_do_not_become_causees(self):
        r,a=self.one("bhṛtyaḥ kaṭaṃ karoti")
        self.assertEqual(r["construction"],"ordinary_clause")
        self.assertEqual(a["relation"]["kind"],"no_causative_claim_identified")
        self.assertEqual(a["grammatical_evidence"]["bindings"]["kartā"]["lemma"],"bhṛtya")
        self.assertEqual(a["grammatical_evidence"]["bindings"]["karma"]["source_span"]["text"],"kaṭaṃ")
        for bad in ("svāmī dīpena kaṭaṃ kārayati","rāmaḥ bālena grāmam gamayati"):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                analyze_cause(bad)

    def test_documented_hetau_purpose_never_verifies_event_truth(self):
        r,a=self.one("saḥ adhyayanena vasati")
        self.assertEqual((r["status"],a["relation"]["kind"]),
                         ("clarification_required","purpose_expressed_in_text"))
        self.assertEqual(a["relation"]["purpose"]["lemma"],"adhyayana")
        self.assertEqual(a["relation"]["actor"]["identity"],"unresolved_pronominal_antecedent")
        self.assertEqual([x["sutra"] for x in a["rule_witnesses"]],["2.3.23"])

    def test_hetau_ablation_holds_vocabulary_case_and_order_variants_fixed(self):
        # All permutations are variations of one fixture, not independent prose.
        cases=[" ".join(w) for w in permutations(("saḥ","adhyayanena","vasati"))]
        with patch.dict(_HETAU_PROFILES,{"vasati":frozenset()}):
            for text in cases:
                with self.subTest(off=text),self.assertRaises(ValueError):
                    analyze_cause(text)
        for text in cases:
            with self.subTest(on=text):
                _,a=self.one(text)
                self.assertEqual(a["relation"]["kind"],"purpose_expressed_in_text")

    def test_hetau_does_not_turn_other_instrumentals_into_purpose(self):
        for on in (False,True):
            with patch.dict(_HETAU_PROFILES,{"vasati":frozenset({"adhyayana"}) if on else frozenset()}):
                for text,relation in (
                    ("rāmaḥ pustakam dīpena paṭhati","no_causative_claim_identified"),
                    ("svāmī bhṛtyena kaṭaṃ kārayati","grammatical_causative"),
                    ("pustakam paṭhitvā ; rāmaḥ gacchati","prior_event_before_main_event"),
                ):
                    with self.subTest(on=on,text=text):
                        _,a=self.one(text)
                        self.assertEqual(a["relation"]["kind"],relation)
                for text in ("saḥ dīpena vasati","saḥ adhyayanam vasati","saḥ adhyayanena na vasati"):
                    with self.subTest(on=on,text=text),self.assertRaises(ValueError):
                        analyze_cause(text)

    def test_report_does_not_add_workflow_actions(self):
        snap=json.loads(Path("rc4_examples/snapshot_sanskrit.json").read_text())
        task=parse_paragraph('(pariccheda t (pada p (vākyam "rāmaḥ bālam gamayati") (kāla "2026-12-07T18:10:00Z")))')
        with self.assertRaises(ValueError):
            review(task,snap)


if __name__=="__main__":
    unittest.main()
