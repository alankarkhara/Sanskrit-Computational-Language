import unittest
from pathlib import Path
from core080.unified094 import Kernel,KernelError,compile_native,verify_native
from core080.clarify092 import ClarificationError
from core080.agents084 import sha
ROOT=Path(__file__).resolve().parents[1]
CONTRACT={'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42',
          'object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','constraints':['no_modify'],'permission':'internal'}
class Unified094(unittest.TestCase):
 def kernel(self,contract=None):return Kernel('task42','User',{'User':'manuṣya','AgentB':'abhikartṛ'},{'doc42':'UTF8Document'},CONTRACT if contract is None else contract)
 def test_approval_then_execution(self):
  k=self.kernel();k.propose();k.approve('User');self.assertEqual(k.state,'approved')
  k.begin('AgentB',{'authorized':True,'executor':'AgentB','allowed_effect':'śuddha','contract_hash':sha(k.session.contract)})
  k.finish('AgentB',{'status':'success','value':6},{'verified':True,'contract_hash':sha(k.session.contract)})
  self.assertEqual(k.state,'completed');self.assertEqual(k.certificate()['state'],'completed')
 def test_cannot_execute_unapproved(self):
  k=self.kernel()
  with self.assertRaises(KernelError):k.begin('AgentB',{'authorized':True})
 def test_cannot_execute_unauthorized(self):
  k=self.kernel();k.propose();k.approve('User')
  for grant in ({},{'authorized':True,'executor':'AgentA','allowed_effect':'śuddha','contract_hash':sha(k.session.contract)}):
   with self.assertRaises(KernelError):k.begin('AgentB',grant)
 def test_reject_incomplete(self):
  k=self.kernel({'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42'})
  self.assertTrue(k.ask('AgentB'))
  with self.assertRaises(ClarificationError):k.propose()
 def test_owner_clarification(self):
  k=self.kernel({'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42'})
  k.ask('AgentB')
  with self.assertRaises(ClarificationError):k.answer('AgentB',{'object_type':'UTF8Document'})
  for key,val in CONTRACT.items():
   if key not in k.session.contract:k.answer('User',{key:val})
  self.assertEqual(k.session.requirements(),[]);k.propose();k.approve('User')
 def test_no_evidence_no_completion(self):
  k=self.kernel();k.propose();k.approve('User')
  k.begin('AgentB',{'authorized':True,'executor':'AgentB','allowed_effect':'śuddha','contract_hash':sha(k.session.contract)})
  with self.assertRaises(KernelError):k.finish('AgentB',{'status':'success'},{'verified':False,'contract_hash':sha(k.session.contract)})
 def test_cancel(self):
  k=self.kernel();k.cancel('User');self.assertEqual(k.state,'cancelled')
  with self.assertRaises(ClarificationError):k.propose()
 def test_native_compatibility(self):
  src=(ROOT/'core080/examples/native_clarification_093.scl').read_text(encoding='utf-8')
  c=compile_native(src);self.assertTrue(verify_native(src,c));self.assertEqual(c['state'],'approved')
  c['state']='completed';self.assertFalse(verify_native(src,c))
if __name__=='__main__':unittest.main()
