import unittest
from grammar.typed_conditional import *

class TypedConditionalTests(unittest.TestCase):
 def test_sort(self):
  s=demo_system(); self.assertEqual(s.sort(Term('nominal',(Term('prathamā'),))),'Phrase')
 def test_disjoint_cases_no_conflict(self):
  x=demo_system().conditional_pairs(); self.assertEqual(x['status'],'exhaustive-declared-ground-domains'); self.assertEqual(x['pairs'],[])
 def test_real_conflict_detected(self):
  x=demo_system(True).conditional_pairs(); self.assertTrue(any(y['status']=='divergent' for y in x['pairs']),x)
 def test_case_matching(self):
  s=demo_system(); self.assertEqual(s.steps(Term('nominal',(Term('prathamā'),)))[0][0],'agent')
 def test_wrong_case_not_matched(self):
  s=demo_system(); self.assertEqual(len(s.steps(Term('nominal',(Term('dvitīyā'),)))),1)
 def test_ill_typed_rule_rejected(self):
  s=demo_system(); bad=ConditionalRule('bad',Term('nominal',(Var('x'),)),Term('prathamā'))
  with self.assertRaises(GrammarError):TypedSystem(s.signatures,s.variables,s.domains,[bad])
 def test_rhs_variable_rejected(self):
  s=demo_system(); bad=ConditionalRule('bad',Term('agent'),Var('y'))
  with self.assertRaises(GrammarError):TypedSystem(s.signatures,{'y':'Phrase'},s.domains,[bad])
 def test_unknown_dependency(self):
  s=demo_system(); bad=ConditionalRule('bad',Term('agent'),Term('agent'),requires=('missing',))
  with self.assertRaises(GrammarError):TypedSystem(s.signatures,s.variables,s.domains,[bad])
 def test_bound_status(self):
  s=demo_system(True); self.assertEqual(s.conditional_pairs(max_assignments=0)['status'],'unknown-assignment-bound')
 def test_phase(self):
  s=demo_system(); a=Term('nominal',(Term('prathamā'),)); self.assertEqual(s.steps(a,phase='lexical'),[])
 def test_nonterminal_reachable(self):
  s=demo_system(); self.assertEqual(s.reachable(Term('nominal',(Term('prathamā'),)))['status'],'exhausted')
 def test_invalid_arity(self):
  with self.assertRaises(GrammarError):demo_system().sort(Term('nominal'))
