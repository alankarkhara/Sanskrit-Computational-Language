"""Deterministic adversarial and metamorphic regression checks, v0.7.4."""
import unittest, copy, unicodedata
from morphology.engine import MorphologyEngine, CASES, NUMBERS, LEXICON
from grammar.ambiguity069 import resolve_nominal, record, verify
from grammar.assurance067 import AdmissionError
from grammar.evidence066 import tokenize, EvidenceError, BoundaryState, apply_boundary, infer, PhonologicalState
from grammar.native064 import derive

class Adversarial074(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.m=MorphologyEngine()
    def test_all_nominal_generation_reanalysis(self):
        for lemma in LEXICON:
            for case in CASES:
                for number in NUMBERS:
                    with self.subTest(lemma=lemma,case=case,number=number):
                        a=self.m.generate(lemma,case,number)
                        analyses=self.m.analyze(a.surface)
                        self.assertIn((lemma,case,number),[(x.lemma,x.vibhakti,x.vacana) for x in analyses])
    def test_nominal_analyzer_does_not_drop_homographs(self):
        for surface, expected in self.m._index.items():
            with self.subTest(surface=surface):
                obtained=self.m.analyze(surface)
                self.assertEqual([(x.lemma,x.vibhakti,x.vacana) for x in obtained],
                  [(x.lemma,x.vibhakti,x.vacana) for x in expected])
                decision=resolve_nominal(surface,require_unique=False)
                self.assertEqual(decision['remaining_count'],len(expected))
                self.assertEqual(decision['status'],'AMBIGUOUS' if len(expected)>1 else 'UNIQUE')
    def test_constraints_reduce_not_increase(self):
        for surface in self.m._index:
            base=resolve_nominal(surface,require_unique=False)
            for candidate in base['candidates']:
                part=resolve_nominal(surface,{'vibhakti':candidate['vibhakti']},False)
                full=resolve_nominal(surface,{'vibhakti':candidate['vibhakti'],'vacana':candidate['vacana'],'lemma':candidate['lemma']},False)
                self.assertLessEqual(full['remaining_count'],part['remaining_count'])
                self.assertLessEqual(part['remaining_count'],base['remaining_count'])
                self.assertGreaterEqual(full['remaining_count'],1)
    def test_certificate_tamper_each_layer(self):
        source='darśaya(1);'
        requests=[{'kind':'nominal','surface':'rāmābhyām','constraints':{'vibhakti':'tṛtīyā'}},
                  {'kind':'sandhi','left':'dadhi','right':'indraḥ'}]
        original=record(source,requests)
        self.assertTrue(verify(source,requests,original))
        changes=[('sha256','fake'),('payload.source_digest','bad'),('payload.native_ir_digest','bad'),
                ('payload.claims.0.digest','bad'),('payload.claims.0.result.status','AMBIGUOUS'),
                ('payload.claims.1.result.output','wrong')]
        for path,value in changes:
            with self.subTest(path=path):
                bad=copy.deepcopy(original); cursor=bad
                for segment in path.split('.')[:-1]:cursor=cursor[int(segment)] if segment.isdigit() else cursor[segment]
                cursor[path.split('.')[-1]]=value
                self.assertFalse(verify(source,requests,bad))
        self.assertFalse(verify(source,requests[:-1],original))
        self.assertFalse(verify('darśaya(2);',requests,original))
    def test_normalization_and_malformed_phonemes(self):
        for bad in ('', 'A', 'a\u0304', '123','☃'):
            with self.subTest(bad=repr(bad)), self.assertRaises(EvidenceError):tokenize(bad)
        with self.assertRaises(AdmissionError):resolve_nominal('ra\u0304maḥ',require_unique=False)
    def test_phonological_no_unlicensed_rule(self):
        for left,right in [('dadhi','atra'),('dadhi','indraḥ'),('madhu','atra'),('i','i')]:
            result=apply_boundary(BoundaryState.parse(left,right))
            self.assertEqual(result['output'],derive(left,right)['output'])
            self.assertIn(result['rule'],('6.1.77','6.1.101'))
    def test_derived_rule_rejects_non_evidence(self):
        with self.assertRaises(EvidenceError):infer('1.1.1','ā')
        with self.assertRaises(EvidenceError):infer('1.1.999',PhonologicalState.parse('ā'))
    def test_constraints_do_not_infer_karaka(self):
        for surface in ('rāmābhyām','rāmeṇa','devābhyām'):
            decision=resolve_nominal(surface,require_unique=False)
            self.assertEqual(decision['semantic_karaka'],'NOT_INFERRED_FROM_VIBHAKTI')

if __name__=='__main__':unittest.main()
