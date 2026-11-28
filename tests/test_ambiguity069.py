import unittest,copy
from grammar.ambiguity069 import resolve_nominal,resolve_verbal,verify_sandhi,record,verify
from grammar.assurance067 import AdmissionError

class TestAmbiguity069(unittest.TestCase):
 def test_ambiguity_not_silently_chosen(self):
  r=resolve_nominal('rāmābhyām',require_unique=False)
  self.assertEqual(r['status'],'AMBIGUOUS');self.assertEqual(r['remaining_count'],3)
 def test_fail_closed(self):
  with self.assertRaises(AdmissionError):resolve_nominal('rāmābhyām')
 def test_context_restricts(self):
  r=resolve_nominal('rāmābhyām',{'vibhakti':'tṛtīyā'})
  self.assertEqual(r['status'],'UNIQUE')
  self.assertEqual(r['semantic_karaka'],'NOT_INFERRED_FROM_VIBHAKTI')
 def test_incompatible_context(self):
  r=resolve_nominal('rāmābhyām',{'vacana':'ekavacana'},False)
  self.assertEqual(r['status'],'NO_ANALYSIS')
 def test_invalid_context(self):
  with self.assertRaises(AdmissionError):resolve_nominal('rāmābhyām',{'karaka':'kartā'})
 def test_verbal(self):self.assertEqual(resolve_verbal('bhū',3,'pl')['surface'],'bhavanti')
 def test_wrong_surface(self):
  with self.assertRaises(AdmissionError):resolve_verbal('bhū',3,'pl','bhavati')
 def test_sandhi(self): self.assertEqual(verify_sandhi('i','i')['rule'],'6.1.101')
 def test_cert(self):
  s='darśaya(1);'; req=[{'kind':'nominal','surface':'rāmābhyām','constraints':{'vibhakti':'tṛtīyā'}}, {'kind':'verbal','root':'bhū','person':3,'number':'pl'}]
  c=record(s,req); self.assertTrue(verify(s,req,c))
  altered=copy.deepcopy(c);altered['payload']['claims'][0]['result']['status']='AMBIGUOUS'
  self.assertFalse(verify(s,req,altered))
 def test_source_tamper(self):
  s='darśaya(1);';req=[];self.assertFalse(verify('darśaya(2);',req,record(s,req)))
