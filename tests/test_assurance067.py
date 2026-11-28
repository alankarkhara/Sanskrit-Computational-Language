import unittest
from dataclasses import asdict
from grammar.assurance067 import nominal,verbal,check_interactions,certificate,verify,AdmissionError

class TestAssurance067(unittest.TestCase):
 def test_nominal(self):self.assertEqual(nominal('rāmābhyām','rāma','tṛtīyā','dvivacana').vibhakti,'tṛtīyā')
 def test_ambiguity_retained(self):
  self.assertNotEqual(nominal('rāmābhyām','rāma','tṛtīyā','dvivacana'),nominal('rāmābhyām','rāma','caturthī','dvivacana'))
 def test_false_nominal(self):
  with self.assertRaises(AdmissionError):nominal('rāmaḥ','rāma','dvitīyā','ekavacana')
 def test_verbal(self):self.assertEqual(verbal('bhū',3,'pl','bhavanti').surface,'bhavanti')
 def test_false_verbal(self):
  with self.assertRaises(AdmissionError):verbal('bhū',3,'pl','bhavati')
 def test_unsupported(self):
  with self.assertRaises(AdmissionError):verbal('as',3,'sg','asti')
 def test_interactions(self):
  a=check_interactions();self.assertEqual(sum(a['counts'].values()),169);self.assertGreater(a['exception_overlap_count'],0)
 def test_auxiliary_chain(self):
  source='darśaya(1);';requests=[{'kind':'nominal','surface':'rāmaḥ','lemma':'rāma','case':'prathamā','number':'ekavacana'}]
  c=certificate(source,requests);self.assertTrue(verify(source,requests,c));c['payload']['claims'][0]['evidence']['lemma']='deva';self.assertFalse(verify(source,requests,c))
 def test_unknown_schema(self):
  with self.assertRaises(AdmissionError):certificate('darśaya(1);',[{'kind':'bogus'}])
 def test_nfc(self):
  with self.assertRaises(AdmissionError):nominal('ra\u0304maḥ','rāma','prathamā','ekavacana')
