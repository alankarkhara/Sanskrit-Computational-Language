import unittest,hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.unified094 import Kernel,KernelError,execute_signed_document
from core080.grounded089 import compile_source,issue_grant,authenticated_request,pubkey

class SignedBridge(unittest.TestCase):
 def setup_case(self):
  doc=b'one two three';h=hashlib.sha256(doc).hexdigest()
  src=f'''(kārya_pramāṇa (vastu (id doc42) (prakāra UTF8Document) (sha256 {h}))
    (ādeśa (id task42) (kartṛ User) (pratigrahītṛ AgentB) (kriyā gaṇaya_śabdān)
    (lakṣya doc42) (pariṇāma Int64) (prabhāva śuddha) (anumati antarika)))'''
  c={'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42','object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','constraints':['source_only','no_modify'],'permission':'internal'}
  k=Kernel('task42','User',{'User':'manuṣya','AgentB':'abhikartṛ'},{'doc42':'UTF8Document'},c)
  k.propose();k.approve('User')
  root=Ed25519PrivateKey.generate();req=Ed25519PrivateKey.generate();ex=Ed25519PrivateKey.generate()
  grant=issue_grant(root,pubkey(ex),compile_source(src),100)
  env=authenticated_request(src,doc,req,grant,'nonce-example-094')
  return k,src,doc,env,ex,pubkey(root)
 def test_signed_execution(self):
  k,src,doc,env,ex,root=self.setup_case()
  result=execute_signed_document(k,src,doc,env,ex,root,50,set())
  self.assertEqual(result['body']['result']['value'],3);self.assertEqual(k.state,'completed')
 def test_reject_tampered_request(self):
  k,src,doc,env,ex,root=self.setup_case()
  env['signature']='INVALID'
  with self.assertRaises(Exception):execute_signed_document(k,src,doc,env,ex,root,50,set())
  self.assertEqual(k.state,'approved')
 def test_reject_expired_authorization(self):
  k,src,doc,env,ex,root=self.setup_case()
  with self.assertRaises(Exception):execute_signed_document(k,src,doc,env,ex,root,101,set())
 def test_reject_changed_approved_task(self):
  k,src,doc,env,ex,root=self.setup_case()
  k.session.contract['object_id']='other_doc'
  with self.assertRaises(KernelError):execute_signed_document(k,src,doc,env,ex,root,50,set())
if __name__=='__main__':unittest.main()
