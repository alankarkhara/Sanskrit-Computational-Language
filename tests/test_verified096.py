import unittest,copy,hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.grounded088 import canonical
from core080.grounded089 import pubkey
from core080.verified096 import approval,issue_authority,execute,ExecutionDenied
from core080.verify096 import verify
class VerifiedExecutionTests(unittest.TestCase):
 def setup_case(self,operation='count_tokens'):
  self.root=Ed25519PrivateKey.generate();self.owner=Ed25519PrivateKey.generate();self.executor=Ed25519PrivateKey.generate()
  kind,value,result=('UTF8Document','one two तीन','Int64') if operation=='count_tokens' else ('Int64Pair',[19,23],'Int64')
  ob={'type':kind,'value':value,'sha256':hashlib.sha256(canonical({'type':kind,'value':value})).hexdigest()}
  c={'task_id':'task42','owner':'User','executor':'AgentB','operation':operation,'object_id':'obj42','object_type':kind,'result_type':result,'effect':'pure','permission':'internal','constraints':['no_modify','source_only']}
  g=issue_authority(self.root,pubkey(self.executor),c,100,'nonce-00000001');a=approval(self.owner,c)
  return c,{'obj42':ob},g,a
 def run_ok(self,op):
  c,o,g,a=self.setup_case(op);e=execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,50,set());self.assertTrue(verify(c,o,g,a,e,pubkey(self.root),pubkey(self.owner),50));return c,o,g,a,e
 def test_count(self):self.assertEqual(self.run_ok('count_tokens')[-1]['body']['result']['value'],3)
 def test_add(self):self.assertEqual(self.run_ok('add_int64')[-1]['body']['result']['value'],42)
 def test_overflow(self):
  c,o,g,a=self.setup_case('add_int64');o['obj42']['value']=[2**63-1,1];o['obj42']['sha256']=hashlib.sha256(canonical({'type':'Int64Pair','value':o['obj42']['value']})).hexdigest();e=execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,50,set());self.assertEqual(e['body']['result']['status'],'overflow');self.assertTrue(verify(c,o,g,a,e,pubkey(self.root),pubkey(self.owner),50))
 def test_unapproved(self):
  c,o,g,a=self.setup_case();a['payload']['approved']=False
  with self.assertRaises(ExecutionDenied):execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,50,set())
 def test_wrong_authority(self):
  c,o,g,a=self.setup_case()
  with self.assertRaises(ExecutionDenied):execute(c,o,g,a,pubkey(self.executor),pubkey(self.owner),self.executor,50,set())
 def test_no_write_effect(self):
  c,o,g,a=self.setup_case();c['effect']='write'
  with self.assertRaises(ExecutionDenied):execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,50,set())
 def test_expired(self):
  c,o,g,a=self.setup_case()
  with self.assertRaises(ExecutionDenied):execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,101,set())
 def test_replay(self):
  c,o,g,a=self.setup_case();used=set();execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,50,used)
  with self.assertRaises(ExecutionDenied):execute(c,o,g,a,pubkey(self.root),pubkey(self.owner),self.executor,50,used)
 def test_tampered_result(self):
  c,o,g,a,e=self.run_ok('add_int64');e['body']['result']['value']=99;self.assertFalse(verify(c,o,g,a,e,pubkey(self.root),pubkey(self.owner),50))
 def test_tampered_object(self):
  c,o,g,a,e=self.run_ok('count_tokens');o['obj42']['value']='altered';self.assertFalse(verify(c,o,g,a,e,pubkey(self.root),pubkey(self.owner),50))
 def test_tampered_grant(self):
  c,o,g,a,e=self.run_ok('add_int64');g['grant']['expiry']=9999;self.assertFalse(verify(c,o,g,a,e,pubkey(self.root),pubkey(self.owner),50))
 def test_wrong_owner(self):
  c,o,g,a=self.setup_case()
  with self.assertRaises(ExecutionDenied):execute(c,o,g,a,pubkey(self.root),pubkey(self.executor),self.executor,50,set())
if __name__=='__main__':unittest.main()
