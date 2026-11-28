import unittest
from benchmarks.ambiguity_benchmark import run
class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=run(2)
    def test_agreement(self):
        self.assertEqual(self.r['results']['SCL evidence gate']['predictions'],self.r['results']['Typed constraint parser']['predictions'])
    def test_reference_correctness(self):
        self.assertEqual(self.r['results']['SCL evidence gate']['correct'],18)  # fixed in 0.7.1
    def test_first_match_misses_ambiguity(self):
        self.assertGreater(self.r['results']['First-match parser']['missed_ambiguities'],0)
    def test_false_acceptance(self):
        self.assertEqual(self.r['results']['SCL evidence gate']['false_unique_acceptances'],0)
