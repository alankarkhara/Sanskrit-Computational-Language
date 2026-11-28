import unittest
from pathlib import Path
from core080.policy091 import compile_policy,verify_policy,PolicyError
EXAMPLE=Path(__file__).resolve().parents[1]/'core080/examples/paninian_policy_091.scl'
class PaninianPolicyTests(unittest.TestCase):
 def setUp(self): self.s=EXAMPLE.read_text(encoding='utf-8')
 def test_working_inheritance(self):
  c=compile_policy(self.s);self.assertEqual(c['tasks']['child']['constraints'],['no_modify','source_only']);self.assertEqual(c['tasks']['child']['status'],'accepted');self.assertTrue(verify_policy(self.s,c))
 def test_tampering(self):
  c=compile_policy(self.s);c['tasks']['child']['constraints']=[];self.assertFalse(verify_policy(self.s,c))
 def test_determinism(self):self.assertEqual(compile_policy(self.s),compile_policy(self.s))
 def test_authority_denial(self):
  with self.assertRaises(PolicyError):compile_policy(self.s.replace('(kartṛ AgentB) (kriyā saṃkṣip) (prabhāva śuddha)','(kartṛ User) (kriyā saṃkṣip) (prabhāva śuddha)'))
 def test_wrong_object_type(self):
  with self.assertRaises(PolicyError):compile_policy(self.s.replace('(id doc42) (prakāra UTF8Document)','(id doc42) (prakāra Int64)'))
 def test_delegation_owner(self):
  with self.assertRaises(PolicyError):compile_policy(self.s.replace('(ādeśa (id child) (kartṛ AgentA)', '(ādeśa (id child) (kartṛ User)'))
 def test_unapproved_external(self):
  s="""(nīti_saṃvāda (bhāgī User manuṣya) (bhāgī AgentA abhikartṛ)
  (vastu (id doc) (prakāra UTF8Document))
  (adhikāra (kartṛ AgentA) (kriyā prakāśaya) (prabhāva bāhya))
  (ādeśa (id t) (kartṛ User) (pratigrahītṛ AgentA) (kriyā prakāśaya) (lakṣya doc) (prakāra UTF8Document) (pariṇāma DeliveryReceipt) (prabhāva bāhya))
  (pratigraha (viṣaya t) (kartṛ AgentA)))"""
  with self.assertRaises(PolicyError):compile_policy(s)
  s=s.replace('(pratigraha (viṣaya t)', '(anumodana (viṣaya t) (kartṛ User)) (pratigraha (viṣaya t)')
  self.assertEqual(compile_policy(s)['tasks']['t']['status'],'accepted')
 def test_exception_requires_owner(self):
  s=self.s.replace('(pratigraha (viṣaya child)', '(apavāda (viṣaya child) (niyama no_modify) (kartṛ AgentB)) (pratigraha (viṣaya child)')
  with self.assertRaises(PolicyError):compile_policy(s)
  s=s.replace('(niyama no_modify) (kartṛ AgentB)', '(niyama no_modify) (kartṛ User)')
  self.assertEqual(compile_policy(s)['tasks']['child']['exceptions'],['no_modify'])
 def test_conflict_rejects_acceptance(self):
  s=self.s.replace('(pratigraha (viṣaya child) (kartṛ AgentB))',"""(ādeśa (id child2) (kartṛ AgentA) (pratigrahītṛ AgentB) (kriyā saṃkṣip) (lakṣya doc42) (prakāra UTF8Document) (pariṇāma Text) (prabhāva śuddha))
  (vipratiṣedha (prathama child) (dvitīya child2)) (pratigraha (viṣaya child) (kartṛ AgentB))""")
  with self.assertRaises(PolicyError):compile_policy(s)
 def test_missing_participant(self):
  with self.assertRaises(PolicyError):compile_policy(self.s.replace('(bhāgī AgentB abhikartṛ)',''))
 def test_unknown_action(self):
  with self.assertRaises(PolicyError):compile_policy(self.s.replace('(kriyā saṃkṣip) (lakṣya doc42)','(kriyā imaginary) (lakṣya doc42)'))
 def test_parent_acceptance_before_child(self):
  s=self.s.replace('(pratigraha (viṣaya parent) (kartṛ AgentA))','')
  with self.assertRaises(PolicyError):compile_policy(s)
