"""Fixed-vocabulary rule gains, source alignment and causal precision."""
from copy import deepcopy
from itertools import permutations
import unittest

from grammar.causal_roles_rc4 import analyze_cause, verify_report
from rc4_origin_background_check import run


class OriginBackgroundTests(unittest.TestCase):
    def one(self, text):
        report=analyze_cause(text)
        row,=report["readings"]
        return report,row

    def test_exact_ablation_matrix(self):
        self.assertEqual(run()["summary"], {
            "1.4.29":{"off":0,"on":2,"total":2},"1.4.30":{"off":0,"on":2,"total":2},
            "1.4.31":{"off":0,"on":2,"total":2},"2.3.38":{"off":0,"on":6,"total":6},
            "controls":{"preserved":12,"total":12}})

    def test_exact_spans_bound_sandhi_and_replay(self):
        for text,role,original,norm in (
            ("  upādhyāyād   adhīte  ","instruction_source","upādhyāyād","upādhyāyāt"),
            (" śṛṅgāc  charo jāyate ","product","charo","śaraḥ"),
            ("himavato gaṅgā  prabhavati","appearance_site","himavato","himavataḥ"),
        ):
            with self.subTest(text=text):
                report,row=self.one(text)
                for span in (row["finite_verb_span"],*(v["span"] for v in row["bindings"].values())):
                    self.assertEqual(span["text"],text[span["start"]:span["end"]])
                entry=row["bindings"][role]
                self.assertEqual((entry["span"]["text"],entry["morphology_input"]),(original,norm))
                self.assertTrue(verify_report(report))
                forged=deepcopy(report)
                forged["readings"][0]["bindings"][role]["span"]["text"]=norm
                self.assertFalse(verify_report(forged))
        for text in ("upādhyāyād rāmaḥ adhīte","śṛṅgāc śaraḥ jāyate","gaṅgā himavato prabhavati"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                analyze_cause(text)

    def test_typed_material_and_first_appearance_remain_distinct(self):
        for text,role in (("śṛṅgāt śaraḥ jāyate","source_material"),
                          ("himavataḥ gaṅgā prabhavati","appearance_site")):
            report,row=self.one(text)
            self.assertIn(role,row["bindings"])
            self.assertEqual(row["relation"]["producer"],"not_established")
            self.assertNotIn("producer",row["bindings"])
            self.assertFalse(report["causal_link_verified"])
        _,row=self.one("himavato gaṅgā prabhavati")
        self.assertEqual(set(row["bindings"]["appearance_site"]["lexical_case_candidates"]),{"pañcamī","ṣaṣṭhī"})

    def test_case_alternation_keeps_distinct_main_and_background_participants(self):
        for background,participle,case in (("putrasya","rudataḥ","ṣaṣṭhī"),("putre","rudati","saptamī")):
            for tokens in permutations(("rāmaḥ",background,participle,"prāvrājīt")):
                with self.subTest(tokens=tokens):
                    report,row=self.one(" ".join(tokens))
                    self.assertEqual(report["status"],"reviewable")
                    self.assertEqual(row["bindings"]["main_actor"]["lemma"],"rāma")
                    self.assertEqual((row["bindings"]["background_actor"]["lemma"],
                                      row["bindings"]["background_actor"]["case"]),("putra",case))
                    self.assertEqual(row["relation"]["background_span"]["text"],participle)
                    self.assertEqual(row["relation"]["background_as_cause"],"not_established")

    def test_unexpressed_or_pronominal_participant_is_not_invented(self):
        for text,missing in (("upādhyāyād adhīte",["learner"]),
                             ("saḥ upādhyāyād adhīte",["learner"]),
                             ("naṭasya gāthām śṛṇoti",["listener"]),
                             ("rudataḥ prāvrājīt",["main_actor","background_actor"])):
            with self.subTest(text=text):
                report,row=self.one(text)
                self.assertEqual(report["status"],"clarification_required")
                self.assertEqual([q["role"] for q in row["questions"]],missing)
                self.assertEqual(report["executable_candidates"],[])

    def test_mixed_negated_or_underconstrained_frames_are_not_reclassified(self):
        for text in ("upādhyāyāt adhīte śṛṇoti","rāmaḥ upādhyāyāt na adhīte",
                     "naṭasya śṛṇoti","rāmaḥ putrasya rudataḥ krośataḥ prāvrājīt",
                     "rāmaḥ prāvrājīt","rāmaḥ śṛṅgāt jāyate","himavataḥ prabhavati"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                analyze_cause(text)


if __name__=="__main__":
    unittest.main()
