import unittest
from morphology.engine import MorphologyEngine
from grammar.ambiguity069 import resolve_nominal
from benchmarks.ambiguity_benchmark import run

class Correctness071(unittest.TestCase):
    def test_instrumental(self):
        e=MorphologyEngine()
        for lemma,form in [('rāma','rāmeṇa'),('deva','devena'),('phala','phalena'),('vana','vanena')]:
            self.assertEqual(e.generate(lemma,'tṛtīyā','ekavacana').surface,form)
            self.assertEqual(len(e.analyze(form)),1)
        self.assertEqual(e.analyze('rāmena'),())
    def test_gate(self):
        self.assertEqual(resolve_nominal('rāmeṇa',require_unique=False)['status'],'UNIQUE')
        self.assertEqual(resolve_nominal('rāmābhyām',require_unique=False)['status'],'AMBIGUOUS')
    def test_original_benchmark(self):
        z=run(1)
        self.assertEqual(z['results']['SCL evidence gate']['correct'],18)
        self.assertEqual(z['results']['Typed constraint parser']['correct'],18)
