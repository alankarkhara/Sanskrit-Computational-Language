import unittest
from benchmarks.sentence072 import SENTENCES, reference, scl, rule_cases, classify
class Sentence072Tests(unittest.TestCase):
 def test_curated_reference(self):
  self.assertEqual(len(SENTENCES),28)
 def test_no_false_accept(self):
  for s in SENTENCES:self.assertFalse(scl(s)-reference(s),s)
 def test_no_false_reject(self):
  for s in SENTENCES:self.assertFalse(reference(s)-scl(s),s)
 def test_nonpositional_assignment(self):
  self.assertEqual(scl('rāmau phalam paṭhati'),{((0,'karma'),(1,'kartā'))})
 def test_mismatch_rejection(self):
  self.assertEqual(scl('rāmau gacchati'),set())
 def test_rule_interactions(self):
  for name,(sys,start,expected) in rule_cases().items():self.assertEqual(classify(sys.analyze(start)),expected,name)
if __name__=='__main__':unittest.main()
