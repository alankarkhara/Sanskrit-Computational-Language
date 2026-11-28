import unittest
from grammar.evidence066 import *
class Evidence066Tests(unittest.TestCase):
 def test_derived_categories(self):
  self.assertTrue(infer('1.1.1',PhonologicalState.parse('ā'))['applicable'])
  self.assertFalse(infer('1.1.2',PhonologicalState.parse('ā'))['applicable'])
  self.assertTrue(infer('1.1.7',PhonologicalState.parse('ktra'))['applicable'])
 def test_cannot_assert_contextual_labels(self):
  with self.assertRaises(EvidenceError):infer('1.1.27',PhonologicalState.parse('rāma'))
 def test_cannot_pass_arbitrary_labels(self):
  with self.assertRaises(EvidenceError):infer('1.1.1',{'sound':'ā'})
 def test_sandhi(self):
  self.assertEqual(apply_boundary(BoundaryState.parse('dadhi','indraḥ'))['output'],'dadhīndraḥ')
  self.assertEqual(apply_boundary(BoundaryState.parse('dadhi','atra'))['output'],'dadhyatra')
 def test_attested_affix_scope(self):
  AffixState('tip','tiṅ')
  with self.assertRaises(EvidenceError):AffixState('tip','unknown')
 def test_compiler_ast_certificate(self):
  source='darśaya(sandhi_pramāṇa("dadhi", "indraḥ"));'
  req=[{'left':'dadhi','right':'indraḥ'}]
  c=certificate(source,req);self.assertTrue(verify(source,req,c))
  c['payload']['derivations'][0]['derivation']['output']='tampered'
  self.assertFalse(verify(source,req,c))
 def test_unconnected_evidence_rejected(self):
  with self.assertRaises(EvidenceError):certificate('darśaya("hello");',[{'left':'dadhi','right':'indraḥ'}])
 def test_all_pairs_partition(self):
  r=audit_interactions();self.assertEqual(sum(r['selection_counts'].values()),r['pairs'])
