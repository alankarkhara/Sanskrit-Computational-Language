"""Preserve purpose, desire, and prior order as different textual relations."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from core080.paragraph_rc4 import parse_paragraph, review
from grammar.causal_roles_rc4 import analyze_cause, verify_report
from grammar.infinitival_relations_rc4 import _TUM_MODES

PLACE = "rāmaḥ pustakam paṭhitum gacchati"
WISH = "rāmaḥ pustakam paṭhitum icchati"
PRIOR = "pustakam paṭhitvā ; rāmaḥ gacchati"


class InfinitiveReview(unittest.TestCase):
    def one(self, text):
        report=analyze_cause(text)
        self.assertEqual(report["state"],"review_only")
        self.assertEqual(report["executable_candidates"],[])
        self.assertIs(report["authority_inferred"],False)
        self.assertIs(report["causal_link_verified"],False)
        self.assertIs(report["event_truth_verified"],False)
        item,=report["readings"]
        return report,item

    def test_matched_triplet_retains_distinct_relations(self):
        for text,kind,rules in (
            (PLACE,"purpose_in_text",["3.3.10"]),
            (WISH,"desire_in_text",["3.3.157","3.3.158"]),
            (PRIOR,"prior_event_before_main_event",["3.4.21"]),
        ):
            with self.subTest(text=text):
                _,a=self.one(text)
                self.assertEqual(a["relation"]["kind"],kind)
                self.assertEqual([w["sutra"] for w in a["rule_witnesses"]],rules)
                if text!=PRIOR:
                    self.assertEqual(a["relation"]["embedded_occurrence"],"not_established")
                    self.assertIs(a["relation"]["causal_link_claimed"],False)

    def test_word_orders_do_not_change_governor_or_object(self):
        for main,kind in (("gacchati","purpose_in_text"),("icchati","desire_in_text")):
            for words in permutations(("rāmaḥ","pustakam","paṭhitum",main)):
                with self.subTest(words=words):
                    _,a=self.one(" ".join(words))
                    self.assertEqual(a["relation"]["kind"],kind)
                    self.assertEqual(a["bindings"]["embedded_object"]["lemma"],"pustaka")
                    self.assertEqual(a["bindings"]["actor"]["lemma"],"rāma")

    def test_destination_and_gift_recipient_stay_distinct(self):
        _,r=self.one("rāmaḥ grāmam dhanaṃ sītāyai dātuṃ gacchati")
        self.assertEqual(r["relation"]["matrix_action"],"go")
        self.assertEqual(r["relation"]["embedded_action"],"give")
        self.assertEqual({k:v["lemma"] for k,v in r["bindings"].items()},
                         {"actor":"rāma","matrix_goal":"grāma","embedded_object":"dhana",
                          "embedded_recipient":"sītā"})

    def test_first_person_desire_without_actor_identity_inference(self):
        report,a=self.one("ahaṃ grantham paṭhitum icchāmi")
        self.assertEqual(report["status"],"clarification_required")
        self.assertEqual(a["finite_verb"]["puruṣa"],"uttama")
        self.assertEqual(a["bindings"]["actor"]["lemma"],"asmad")
        self.assertIs(a["actor_link"]["identity_verified"],False)
        self.assertEqual(a["missing_roles"],["actor_identity"])

    def test_missing_roles_never_invented(self):
        report,a=self.one("dātum gacchati")
        self.assertEqual(report["status"],"clarification_required")
        self.assertEqual(a["missing_roles"],["actor_identity","embedded_object","embedded_recipient"])
        self.assertEqual(a["bindings"],{})

    def test_explicit_negation_limits_claim(self):
        _,a=self.one("rāmaḥ pustakam paṭhitum na icchati")
        self.assertEqual(a["negation"]["text"],"na")
        self.assertEqual(a["relation"]["matrix_polarity"],"negated_in_text")
        self.assertEqual(a["relation"]["embedded_occurrence"],"not_established")
        for text in ("rāmaḥ na pustakam paṭhitum icchati","rāmaḥ pustakam na paṭhitum icchati"):
            with self.subTest(text=text),self.assertRaisesRegex(ValueError,"scope"):
                analyze_cause(text)

    def test_no_guess_for_unlicensed_or_multiple_governors(self):
        for text in ("rāmaḥ pustakam paṭhitum paṭhati",
                     "rāmaḥ pustakam paṭhitum gacchati icchati",
                     "rāmaḥ pustakam paṭhitum dātum gacchati",
                     "rāmaḥ pustakam paṭhitum bālam gamayati",
                     "ahaṃ grantham paṭhitum icchati",
                     "rāmaḥ grantham paṭhitum sītā gacchati"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                analyze_cause(text)

    def test_governing_rules_ablation_holds_lexicon_and_prior_control_fixed(self):
        with patch.dict(_TUM_MODES,{},clear=True):
            for text in (PLACE,WISH):
                with self.subTest(text=text),self.assertRaisesRegex(ValueError,"enabled frame"):
                    analyze_cause(text)
            self.one(PRIOR)
        self.one(PLACE);self.one(WISH);self.one(PRIOR)

    def test_evidence_uses_original_offsets_and_exact_source(self):
        text="  rāmaḥ  pustakaṃ\t paṭhituṃ gacchati  "
        r,a=self.one(text)
        for span in [a["infinitive"]["span"],a["finite_verb"]["span"],a["bindings"]["embedded_object"]["span"]]:
            self.assertEqual(span["text"],text[span["start"]:span["end"]])
        self.assertTrue(verify_report(r))
        changed=deepcopy(r)
        changed["readings"][0]["relation"]["embedded_occurrence"]="completed"
        self.assertFalse(verify_report(changed))

    def test_infinitival_grammar_does_not_add_workflow_execution(self):
        t=parse_paragraph(f'(pariccheda t (pada p (vākyam "{PLACE}") (kāla "2026-12-07T18:10:00Z")))')
        snap=json.loads(Path("rc4_examples/snapshot_sanskrit.json").read_text())
        with self.assertRaises(ValueError):
            review(t,snap)


if __name__=="__main__":
    unittest.main()
