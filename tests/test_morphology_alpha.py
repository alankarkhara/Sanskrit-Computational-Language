import unittest
from morphology.engine import MorphologyEngine, MorphologyError, CASES, NUMBERS, LEXICON
from scl import run, SCLError
class MorphologyTests(unittest.TestCase):
    def setUp(self): self.m=MorphologyEngine()
    def test_roundtrip_every_cell(self):
        for lemma in LEXICON:
            for case in CASES:
                for number in NUMBERS:
                    a=self.m.generate(lemma,case,number)
                    self.assertIn(a,self.m.analyze(a.surface))
                    self.assertIsNone(a.semantic_karaka)
                    self.assertTrue(a.derivation[0]['rule_id'])
    def test_syncretism(self):
        forms=self.m.analyze('rāmābhyām')
        self.assertEqual({x.vibhakti for x in forms},{'tṛtīyā','caturthī','pañcamī'})
        self.assertTrue(all(x.vacana=='dvivacana' for x in forms))
    def test_neuter_syncretism(self):
        forms=self.m.analyze('phalam')
        self.assertEqual({x.vibhakti for x in forms},{'prathamā','dvitīyā','sambodhana'})
    def test_nfc(self):
        self.assertEqual(self.m.analyze('ra\u0304mam'),self.m.analyze('rāmam'))
    def test_unknown_form(self):self.assertEqual(self.m.analyze('xzy'),())
    def test_unknown_lemma(self):
        with self.assertRaises(MorphologyError):self.m.generate('unknown','prathamā','ekavacana')
    def test_trace_and_registry(self):
        a=self.m.generate('sītā','saptamī','ekavacana')
        self.assertEqual(a.surface,'sītāyām')
        self.assertIn(a.derivation[0]['rule_id'],self.m.rule_registry())
    def test_scl_integrated_functions(self):
        out=[]
        run('darśaya(rūpam("rāma","tṛtīyā","dvivacana"));darśaya(rūpasaṅkhyā("rāmābhyām"));',output=lambda *a:out.append(a))
        self.assertEqual(out,[('rāmābhyām',),(3,)])
    def test_bad_arity(self):
        with self.assertRaises(SCLError): run('darśaya(rūpam("rāma"));')
    def test_preserves_original_rama_api(self):
        out=[];run('darśaya(vibhakti("rāmeṇa"));',output=lambda *a:out.append(a))
        self.assertEqual(out,[('tṛtīyā',)])
