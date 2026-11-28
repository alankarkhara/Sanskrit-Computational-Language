import unittest,copy
from grammar.rule_execution import Rule,Node,System,RuleError,verify_certificate,demonstration
class RuleExecutionTests(unittest.TestCase):
 def test_branch_join(self):
  c=demonstration()['joinable'];self.assertTrue(c['payload']['analysis']['confluent_from_start']);self.assertTrue(verify_certificate(c))
 def test_divergence(self):
  c=demonstration()['divergent'];self.assertFalse(c['payload']['analysis']['confluent_from_start']);self.assertEqual(len(c['payload']['analysis']['normal_forms']),2)
 def test_exception(self):
  c=demonstration()['exception'];self.assertEqual(c['payload']['analysis']['normal_forms'][0]['text'],'C')
 def test_inherited_precondition(self):
  s=System([Rule('r','stem','A','B',inherits=('sandhi',))]);self.assertEqual(s.candidates(Node('A')),())
  self.assertEqual(len(s.candidates(Node('A',context=('sandhi',)))),1)
 def test_phase_block(self):
  s=System([Rule('r','sandhi','A','B')]);self.assertEqual(s.analyze(Node('A'))['normal_forms'][0]['text'],'B')
 def test_override_cycle(self):
  with self.assertRaises(RuleError):System([Rule('a','stem','A','B',overrides=('b',)),Rule('b','stem','A','C',overrides=('a',))])
 def test_inherit_cycle(self):
  with self.assertRaises(RuleError):System([Rule('a','stem','A','B',inherits=('b',)),Rule('b','stem','B','C',inherits=('a',))])
 def test_bad_name(self):
  with self.assertRaises(RuleError):System([Rule('a','stem','A','B',inherits=('unknown',))])
 def test_cycle_is_not_termination(self):
  s=System([Rule('a','stem','A','B'),Rule('b','stem','B','A')]);self.assertFalse(s.analyze(Node('A'))['terminating_from_start'])
 def test_bound_fail_closed(self):
  with self.assertRaises(RuleError):System([Rule('r','stem','A','B')]).explore(Node('A'),max_states=1)
 def test_tampering(self):
  c=demonstration()['joinable'];c['payload']['analysis']['confluent_from_start']=False
  self.assertFalse(verify_certificate(c))
 def test_rehashed_forgery(self):
  from grammar.rule_execution import _digest
  c=demonstration()['joinable'];c['payload']['analysis']['confluent_from_start']=False;c['sha256']=_digest(c['payload'])
  self.assertFalse(verify_certificate(c))
