import unittest, hashlib, copy
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey as Key
from core080.grounded089 import *
DOC=b'alpha beta\ngamma'
def source(data=DOC):
 return '(kārya_pramāṇa (vastu (id doc42) (prakāra UTF8Document) (sha256 '+hashlib.sha256(data).hexdigest()+')) (ādeśa (id job4) (kartṛ AgentA) (pratigrahītṛ AgentB) (kriyā gaṇaya_śabdān) (lakṣya doc42) (pariṇāma Int64) (prabhāva śuddha) (anumati antarika)))'
class SecureTests(unittest.TestCase):
 def setUp(self):
  self.root=Key.generate();self.a=Key.generate();self.b=Key.generate();self.src=source()
  self.grant=issue_grant(self.root,pubkey(self.b),compile_source(self.src),100)
  self.req=authenticated_request(self.src,DOC,self.a,self.grant,'unique-nonce-1234')
  self.seen=set();self.res=execute_request(self.req,self.b,pubkey(self.root),10,self.seen)
 def test_success(self):
  self.assertEqual(self.res['body']['result']['value'],3);self.assertTrue(verify_result(self.src,DOC,self.req,self.res,pubkey(self.root),10))
 def test_changed_doc(self):self.assertFalse(verify_result(self.src,b'alpha beta',self.req,self.res,pubkey(self.root),10))
 def test_changed_result(self):
  r=copy.deepcopy(self.res);r['body']['result']['value']=9
  self.assertFalse(verify_result(self.src,DOC,self.req,r,pubkey(self.root),10))
 def test_wrong_authority(self):self.assertFalse(verify_result(self.src,DOC,self.req,self.res,pubkey(Key.generate()),10))
 def test_expiry(self):self.assertFalse(verify_result(self.src,DOC,self.req,self.res,pubkey(self.root),101))
 def test_replay(self):
  with self.assertRaises(ContractError):execute_request(self.req,self.b,pubkey(self.root),10,self.seen)
 def test_wrong_executor(self):
  with self.assertRaises(ContractError):execute_request(self.req,Key.generate(),pubkey(self.root),10,set())
 def test_tamper_grant(self):
  req=copy.deepcopy(self.req);req['payload']['grant']['grant']['expires_at']=999
  with self.assertRaises(ContractError):execute_request(req,self.b,pubkey(self.root),10,set())
 def test_unsupported_action(self):
  with self.assertRaises(ContractError):compile_source(self.src.replace('gaṇaya_śabdān','delete'))
 def test_duplicate_field(self):
  with self.assertRaises(ContractError):compile_source(self.src.replace('(id doc42)','(id doc42) (id doc42)'))
if __name__=='__main__':unittest.main()
