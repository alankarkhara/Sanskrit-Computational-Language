import unittest
from benchmarks.external073 import run_audit, competing_rules
class ExternalRuleAuditTests(unittest.TestCase):
 def test_published_examples(self):
  r=run_audit();self.assertEqual(r['passed'],r['total'])
 def test_real_overlap_suppressed(self):
  c=competing_rules('dadhi','indraḥ')
  self.assertEqual({x['sutra'] for x in c},{'6.1.77','6.1.101'})
  self.assertEqual([x['sutra'] for x in c if x['eligible_after_exception']],['6.1.101'])
 def test_nonhomogeneous_only_yan(self):
  self.assertEqual([x['sutra'] for x in competing_rules('dadhi','atra')],['6.1.77'])
 def test_provenance_not_overclaimed(self):
  self.assertEqual(run_audit()['externally_annotated_sentence_corpus']['status'],'NOT_EVALUATED')
if __name__=='__main__': unittest.main()
