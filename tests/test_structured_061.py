import unittest
from grammar.structured_rules import *
class StructuredTests(unittest.TestCase):
 def test_nested_critical_pair_join(self):
  x=Var('x'); f=lambda x:Term('f',(x,));g=lambda x:Term('g',(x,))
  rules=[Rule('outer',f(g(x)),g(x)),Rule('inner',g(g(x)),g(x))]
  self.assertTrue(critical_pairs(rules))
  self.assertTrue(all(p['joinable'] for p in check_pairs(rules)))
 def test_divergence(self):
  z=Term('z');a=Term('a');b=Term('b')
  report=check_pairs([Rule('r1',z,a),Rule('r2',z,b)])
  self.assertTrue(any(not p['joinable'] for p in report))
 def test_occurs(self): self.assertIsNone(unify(Var('x'),Term('f',(Var('x'),))))
 def test_repeated_variable(self):
  x=Var('x');pattern=Term('f',(x,x))
  self.assertIsNone(match(pattern,Term('f',(Term('a'),Term('b')))))
 def test_yan(self):self.assertEqual(sandhi('dadhi','atra')['output'],'dadhyatra')
 def test_savarna_overrides(self):
  d=sandhi('dadhi','indraḥ');self.assertEqual(d['output'],'dadhīndraḥ');self.assertIn('6.1.77',d['suppressed'])
 def test_guna(self):self.assertEqual(sandhi('rāma','indraḥ')['output'],'rāmendraḥ')
 def test_vrddhi(self):self.assertEqual(sandhi('rāma','eva')['output'],'rāmaiva')
 def test_no_guess(self):
  with self.assertRaises(DerivationError):sandhi('rāma','phalam')
 def test_certificate(self):
  c=certificate('dadhi','atra');self.assertTrue(verify(c));c['derivation']['output']='wrong';self.assertFalse(verify(c))
if __name__=='__main__':unittest.main()
