import copy,unittest
from grammar.verbal_059 import derive,verify,validate_transition,DerivationError,State,RULE_MODEL
from grammar.verbal_058 import derive as old_derive
class TestRules059(unittest.TestCase):
 def test_all_54_compatibility(self):
  for root in ('bhū','paṭh','gam','pac','vad','likh'):
   for person in (1,2,3):
    for number in ('sg','du','pl'):
     with self.subTest(root=root,person=person,number=number):
      c=derive(root,person,number)
      self.assertEqual(c['payload']['result'],old_derive(root,person,number)['payload']['result'])
      self.assertTrue(verify(c))
 def test_no_unsourced_boundary(self):
  c=derive('bhū',3,'pl'); rules=[s['rule'] for s in c['payload']['steps']]
  self.assertIn('6.1.97',rules);self.assertNotIn('BOUNDARY_A',rules)
 def test_inheritance_record(self):
  self.assertEqual(RULE_MODEL['6.1.97']['inherits'],['6.1.84','6.1.72'])
 def test_unsupported_preconditions(self):
  s=State('bhū',2,'sg','laṭ','kartari','parasmaipada','vikaraṇa_it_lopa','bhav','a','si','',(),())
  with self.assertRaises(DerivationError): validate_transition(s,'vowel_boundary','6.1.97',{'vikaraṇa':''})
 def test_cert_tamper(self):
  c=derive('bhū',3,'pl');c['payload']['steps'][-2]['rule']='BOUNDARY_A'
  self.assertFalse(verify(c))
 def test_wrong_inheritance(self):
  c=derive('bhū',3,'pl');c['payload']['rule_model']['6.1.97']['inherits']=[]
  self.assertFalse(verify(c))
 def test_incorrect_final_visarga(self):
  c=derive('gam',1,'pl');c['payload']['result']='gacchāmas'
  self.assertFalse(verify(c))
