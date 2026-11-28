import unittest
from grammar.verbal_058 import derive,verify,DerivationError
REF={
 'bhū':[['bhavati','bhavataḥ','bhavanti'],['bhavasi','bhavathaḥ','bhavatha'],['bhavāmi','bhavāvaḥ','bhavāmaḥ']],
 'paṭh':[['paṭhati','paṭhataḥ','paṭhanti'],['paṭhasi','paṭhathaḥ','paṭhatha'],['paṭhāmi','paṭhāvaḥ','paṭhāmaḥ']],
 'gam':[['gacchati','gacchataḥ','gacchanti'],['gacchasi','gacchathaḥ','gacchatha'],['gacchāmi','gacchāvaḥ','gacchāmaḥ']]}
class TestVerbal058(unittest.TestCase):
 def test_27_reference_forms(self):
  for r,rows in REF.items():
   for p,row in zip((3,2,1),rows):
    for n,expected in zip(('sg','du','pl'),row):
     with self.subTest(root=r,person=p,number=n):
      self.assertEqual(derive(r,p,n)['payload']['result'],expected)
 def test_all_supported_roots_nine_cells(self):
  for r in ('bhū','paṭh','gam','pac','vad','likh'):
   for p in (3,2,1):
    for n in ('sg','du','pl'): self.assertTrue(verify(derive(r,p,n)))
 def test_certificate_tamper(self):
  c=derive('gam',3,'sg');c['payload']['steps'][5]['after']['root_base']='fake'
  self.assertFalse(verify(c))
 def test_rule_evidence(self):
  steps=derive('gam')['payload']['steps']
  self.assertIn('7.3.77',[x['rule'] for x in steps]);self.assertIn('6.1.73',[x['rule'] for x in steps])
  self.assertIn('7.3.101',[x['rule'] for x in derive('bhū',1,'pl')['payload']['steps']])
 def test_unsupported_features(self):
  for kwargs in ({'lakara':'laṅ'},{'pada':'ātmanepada'},{'voice':'karmaṇi'},{'person':0},{'number':'xxx'},{'root':'as'}):
   with self.subTest(kwargs=kwargs),self.assertRaises(DerivationError): derive(**kwargs)
 def test_nfc(self):
  with self.assertRaises(DerivationError): derive('pat\u0323h')
