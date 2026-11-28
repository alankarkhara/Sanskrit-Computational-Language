import unittest
from grammar.sorted_execution import ManySorted,Sig,SRule,SortError,Term,Var,sandhi_model
from grammar.chain063 import produce,verify
from scl import compile_source

class Sorted063(unittest.TestCase):
 def test_reject_mismatched_sorts(self):
  s=ManySorted({'n':Sig((),'N'),'p':Sig((),'P')},{'x':'N','y':'P'}, {},[])
  self.assertIsNone(s.unify(Var('x'),Var('y')))
  self.assertIsNone(s.unify(Term('n'),Term('p')))
 def test_occurs_check(self):
  s=ManySorted({'f':Sig(('N',),'N')},{'x':'N'},{},[])
  self.assertIsNone(s.unify(Var('x'),Term('f',(Var('x'),))))
 def test_sort_substitution(self):
  s=ManySorted({'n':Sig((),'N'),'f':Sig(('N',),'N')},{'x':'N'},{},[])
  e=s.unify(Var('x'),Term('f',(Term('n'),)))
  self.assertEqual(s.apply(Var('x'),e),Term('f',(Term('n'),)))
 def test_reject_non_preserving(self):
  with self.assertRaises(SortError):ManySorted({'n':Sig((),'N'),'p':Sig((),'P')},{},{},[SRule('bad',Term('n'),Term('p'))])
 def test_sandhi_exception(self):
  m=sandhi_model();result=m.transitions(Term('junction',(Term('i'),Term('i'))))
  self.assertEqual([x[0] for x in result],['6.1.101'])
 def test_sandhi_regular(self):
  m=sandhi_model();result=m.transitions(Term('junction',(Term('i'),Term('a'))))
  self.assertEqual([x[0] for x in result],['6.1.77'])
 def test_critical_pairs(self):
  r=sandhi_model().critical_pairs()
  self.assertEqual(r['status'],'exhaustive-finite-domains')
  self.assertEqual(r['pairs'],[])
 def test_certificate(self):
  src='darśaya(1 + 2);'
  c=lambda s:compile_source(s,rewrite_policy='certified')
  cert=produce(src,c)
  self.assertTrue(verify(src,c,cert))
  self.assertFalse(verify(src+' ',c,cert))
  cert['payload']['rule']='forged'
  self.assertFalse(verify(src,c,cert))
 def test_bad_inheritance(self):
  with self.assertRaises(SortError):ManySorted({'a':Sig((),'A')},{},{},[SRule('r',Term('a'),Term('a'),inherited=('x',))])

if __name__=='__main__':unittest.main()

class VerbalConditions063(unittest.TestCase):
 def test_first_person_applicability(self):
  from grammar.sorted_execution import verbal_condition_model
  from grammar.structured_rules import Term
  m=verbal_condition_model()
  assert len(m.transitions(Term('stem',(Term('thematic'),Term('mi')))))==1
  assert not m.transitions(Term('stem',(Term('thematic'),Term('ti'))))
  assert not m.transitions(Term('stem',(Term('athematic'),Term('mi'))))
 def test_verbal_pair_coverage(self):
  from grammar.sorted_execution import verbal_condition_model
  assert verbal_condition_model().critical_pairs()['status']=='exhaustive-finite-domains'
