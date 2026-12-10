"""Evidence checks for finite inflection to clause role binding."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import unittest

from grammar.inflection_clause_bridge_rc4 import review_clause, verify_report
from core080.paragraph_rc4 import parse_paragraph, review


class InflectedClauseTest(unittest.TestCase):
    def setUp(self):
        self.registry=json.loads(Path("rc4_examples/inflection_matrix.json").read_text(encoding="utf-8"))

    def review(self, text):
        return review_clause(text,self.registry)

    def projection(self, report):
        self.assertEqual(report["status"],"single_supported_reading")
        row,=report["readings"]
        return row["operation"], {k:(v["lemma"],v["vacana"]) for k,v in row["roles"].items()}

    def test_singular_dual_plural_active_passive_permutations(self):
        fixtures=(
            ("ekavacana",("rāmaḥ","pustakam","paṭhati"),("rāmeṇa","pustakaṃ","paṭhyate")),
            ("dvivacana",("rāmau","pustake","paṭhataḥ"),("rāmābhyām","pustake","paṭhyete")),
            ("bahuvacana",("rāmāḥ","pustakāni","paṭhanti"),("rāmaiḥ","pustakāni","paṭhyante")),
        )
        for number,active,passive in fixtures:
            for frame in (active,passive):
                for order in permutations(frame):
                    with self.subTest(order=order):
                        self.assertEqual(self.projection(self.review(" ".join(order))),("read",
                                         {"kartā":("rāma",number),"karma":("pustaka",number)}))

    def test_passive_agrees_with_patient_even_if_agent_number_differs(self):
        r=self.review("rāmeṇa pustakāni paṭhyante")["readings"][0]
        self.assertEqual(r["grammatical_controller"],"karma")
        self.assertEqual(r["roles"]["kartā"]["vacana"],"ekavacana")
        self.assertEqual(r["roles"]["karma"]["vacana"],"bahuvacana")
        self.assertEqual(self.review("rāmaiḥ pustakāni paṭhyate")["status"],"unsupported")

    def test_first_and_second_person_forms_need_matching_pronouns(self):
        for text, person, number, clause_system in (
            ("aham pustakam paṭhāmi","uttama","ekavacana","laṭ"),
            ("āvām pustakam apaṭhāva","uttama","dvivacana","laṅ"),
            ("yūyam pustakam paṭhiṣyatha","madhyama","bahuvacana","lṛṭ"),
        ):
            r,=self.review(text)["readings"]
            self.assertEqual((r["roles"]["kartā"]["puruṣa"],r["roles"]["kartā"]["vacana"],r["verb"]["system"]),
                             (person,number,clause_system))
        self.assertEqual(self.review("tvam pustakam paṭhāmi")["status"],"unsupported")

    def test_mood_and_lexical_collision_survives(self):
        r=self.review("aham bhavāni")
        self.assertEqual(r["status"],"multiple_or_partially_covered")
        self.assertEqual({v["verb"]["system"] for v in r["readings"]},{"leṭ","loṭ"})

    def test_case_syncretism_is_not_resolved_by_word_order(self):
        r=self.review("rāmau bālau ninyatuḥ")
        self.assertEqual(r["status"],"multiple_or_partially_covered")
        self.assertEqual({(v["roles"]["kartā"]["lemma"],v["roles"]["karma"]["lemma"])
                          for v in r["readings"]},{("rāma","bāla"),("bāla","rāma")})

    def test_person_agreement_can_reduce_same_surface_options(self):
        bare=self.review("bālam ninye")
        self.assertEqual({r["verb"]["puruṣa"] for r in bare["readings"]},{"uttama","prathama"})
        specified=self.review("aham bālam ninye")
        self.assertEqual({r["verb"]["puruṣa"] for r in specified["readings"]},{"uttama"})
        self.assertTrue(specified["excluded_readings"])

    def test_missing_roles_are_localized_and_not_fabricated(self):
        r,=self.review("pustakaṃ paṭhyate")["readings"]
        self.assertEqual(r["unexpressed_roles"],["kartā"])
        self.assertNotIn("kartā",r["roles"])
        r,=self.review("rāmaḥ patram dātā")["readings"]
        self.assertEqual(r["unexpressed_roles"],["sampradāna"])
        self.assertNotIn("sampradāna",r["roles"])

    def test_exact_spans_and_normalized_form(self):
        text="  pustakaṃ\t rāmeṇa  paṭhyate  "
        r,=self.review(text)["readings"]
        for span in [r["verb"]["span"],*(v["span"] for v in r["roles"].values())]:
            self.assertEqual(span["text"],text[span["start"]:span["end"]])

    def test_periphrastic_give_retains_both_arguments(self):
        r,=self.review("patram sītāyai rāmaḥ dātā")["readings"]
        self.assertEqual(r["verb"]["system"],"luṭ")
        self.assertEqual({k:v["lemma"] for k,v in r["roles"].items()},
                         {"kartā":"rāma","karma":"patra","sampradāna":"sītā"})

    def test_explicit_multiword_form_retains_provenance_and_span(self):
        entry=next(x for x in self.registry["verbs"] if x["root"]=="paṭh")
        entry["exact"]=[dict(system="liṭ",voice="active",person="uttama",number="ekavacana",
                             surface="paṭhām āsa",reference="test-only declaration")]
        row,=self.review("aham pustakam paṭhām  āsa")["readings"]
        self.assertEqual(row["verb"]["span"]["text"],"paṭhām  āsa")
        self.assertEqual(row["verb"]["witness"]["basis"],"user_supplied_unverified_cell")

    def test_no_patient_no_second_predicate_no_unsupported_instrument_agent(self):
        self.assertEqual(self.review("rāmaḥ paṭhati")["status"],"unsupported")
        self.assertEqual(self.review("pustakaṃ dīpena paṭhyate")["status"],"unsupported")
        with self.assertRaisesRegex(ValueError,"one supported finite span"):
            self.review("rāmaḥ pustakam paṭhati paṭhyate")

    def test_digest_binds_source_registry_and_readings(self):
        r=self.review("rāmaḥ pustakam paṭhati")
        self.assertTrue(verify_report(r,self.registry))
        changed=deepcopy(r)
        changed["readings"][0]["roles"]["kartā"]["lemma"]="sītā"
        self.assertFalse(verify_report(changed,self.registry))
        self.assertFalse(verify_report(r,{**self.registry,"verbs":list(reversed(self.registry["verbs"]))}))

    def test_review_not_authority_and_does_not_change_workflow_semantics(self):
        r=self.review("rāmābhyām pustake paṭhyete")
        self.assertEqual(r["state"],"review_only")
        self.assertEqual(r["executable_candidates"],[])
        self.assertIs(r["authority_inferred"],False)
        snap=json.loads(Path("rc4_examples/snapshot_sanskrit.json").read_text())
        t=parse_paragraph('(pariccheda t (pada p (vākyam "rāmābhyām pustake paṭhyete") (kāla "2026-12-07T18:10:00Z")))')
        with self.assertRaises(ValueError):
            review(t,snap)


if __name__=="__main__":
    unittest.main()
