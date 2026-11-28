import unittest,copy
from grammar.verbal_expanded import derive,verify,DerivationError
class TestVerbalExpanded(unittest.TestCase):
 def test_bhaviti(self):
  c=derive('bhū');self.assertEqual(c['payload']['result'],'bhavati');self.assertTrue(verify(c));self.assertEqual([x['rule'] for x in c['payload']['steps']][-3:-1],['6.1.78','LINEARIZE'][-2:] if False else ['7.3.84','6.1.78'])
 def test_singular(self):
  for p,suffix in [(3,'ti'),(2,'si'),(1,'mi')]:self.assertEqual(derive('bhū',p)['payload']['result'],'bhava'+suffix)
 def test_consonant(self):
  self.assertEqual(derive('paṭh')['payload']['result'],'paṭhati')
 def test_exception_marked(self):
  c=derive('gam');self.assertEqual(c['payload']['result'],'gacchati');self.assertEqual(c['payload']['lexical_status'],'exception_unproved')
 def test_tamper(self):
  c=derive('bhū');c['payload']['steps'][0]['rule']='fabricated';self.assertFalse(verify(c))
 def test_unsupported(self):
  for kw in ({'lakara':'laṅ'},{'pada':'ātmanepada'},{'number':'dual'}):
   with self.assertRaises(DerivationError):derive('bhū',**kw)
 def test_nfc(self):
  with self.assertRaises(DerivationError):derive('bhū')
