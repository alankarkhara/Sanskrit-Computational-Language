import unittest
from copy import deepcopy
from grammar.clause_tam_rc4 import analyze_clause, verify_clause_analysis

class ClauseTAM(unittest.TestCase):
    def test_historical_examples_have_separate_tam(self):
        for word,tense,mood,force in (
          ("paṭhati","present","indicative","statement"),
          ("apaṭhat","past","indicative","statement"),
          ("paṭhiṣyati","future","indicative","statement"),
          ("paṭhatu","unspecified","imperative","directive"),
          ("paṭhet","unspecified","optative","potential")):
            with self.subTest(word=word):
                plan=analyze_clause(f"rāmaḥ pustakam {word}")
                self.assertEqual(plan["status"],"single")
                one=plan["analyses"][0]["finite_verb"]
                self.assertEqual((one["tense"],one["mood"],one["force"]),(tense,mood,force))
                self.assertTrue(verify_clause_analysis(plan))
    def test_declared_lemma_and_verb_expansion(self):
        cfg={"nouns":{"śiṣya":"a_m","patra":"a_n"},
            "verbs":[dict(predicate="paśyati",dhātu="dṛś",present_stem="paśya",imperfect_stem="apaśya",future_stem="drakṣya")],
            "frames":{"paśyati":"paṭhati"}}
        for sentence, number in (
            ("śiṣyaḥ patram paśyati","ekavacana"),
            ("śiṣyau patrāṇi paśyataḥ","dvivacana"),
            ("śiṣyāḥ patrāṇi paśyanti","bahuvacana"),
            ("śiṣyaḥ patram drakṣyati","ekavacana")):
            with self.subTest(sentence=sentence):
                plan=analyze_clause(sentence,cfg)
                binding=plan["analyses"][0]
                self.assertEqual(binding["bindings"]["kartā"]["lemma"],"śiṣya")
                self.assertEqual(binding["bindings"]["karma"]["lemma"],"patra")
                self.assertEqual(binding["finite_verb"]["predicate"],"paśyati")
                self.assertEqual(binding["finite_verb"]["vacana"],number)
                self.assertTrue(verify_clause_analysis(plan,cfg))
        with self.assertRaisesRegex(ValueError,"no complete"):
            analyze_clause("śiṣyau patrāṇi paśyati",cfg)
        with self.assertRaises(ValueError):
            analyze_clause("śiṣyaḥ patram paśyati")
    def test_modal_obligation_is_not_optative_or_directive(self):
        r=analyze_clause("rāmeṇa pustakam paṭhitavyam")
        self.assertEqual(r["force_classes"],["obligation_statement"])
        a=r["analyses"][0]
        self.assertEqual(a["bindings"]["kartā"]["vibhakti"],"tṛtīyā")
        self.assertEqual(a["bindings"]["karma"]["vibhakti"],"prathamā")
        self.assertIsNone(a["finite_verb"]["lakāra"])
        self.assertTrue(verify_clause_analysis(r))
        q=deepcopy(r);q["analyses"][0]["finite_verb"]["force"]="directive"
        self.assertFalse(verify_clause_analysis(q))
    def test_builtin_stems_cannot_reclassify_an_assertion(self):
        cfg={"verbs":[dict(predicate="dadāti",dhātu="paṭh",present_stem="apaṭha")]}
        with self.assertRaisesRegex(ValueError,"built-in predicate"):
            analyze_clause("rāmaḥ pustakam paṭhati",cfg)
    def test_actual_imperfect_imperative_homograph_retained(self):
        result=analyze_clause("rāmau phalam ānayatām")
        self.assertEqual(result["force_classes"],["directive","statement"])
        self.assertTrue(verify_clause_analysis(result))
