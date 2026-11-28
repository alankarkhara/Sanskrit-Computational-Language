import unittest,copy,hashlib,itertools
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.unified094 import Kernel
from core080.bridge097 import translate,run_verified,BridgeError
from core080.verified096 import issue_authority, approval,ExecutionDenied
from core080.grounded089 import pubkey
from core080.grounded088 import canonical

class BridgeTests(unittest.TestCase):
 def case(self, text='One two तीन'):
  k=Kernel('task42','User',{'User':'manuṣya','AgentB':'abhikartṛ'},{'doc42':'UTF8Document'},
   {'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42',
    'object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','permission':'internal',
    'constraints':['no_modify','source_only']})
  o={'type':'UTF8Document','value':text,'sha256':hashlib.sha256(canonical({'type':'UTF8Document','value':text})).hexdigest()}
  return k,{'doc42':o}
 def keys(self):return Ed25519PrivateKey.generate(),Ed25519PrivateKey.generate(),Ed25519PrivateKey.generate()
 def test_end_to_end_signed(self):
  k,o=self.case()
  self.assertRaises(BridgeError,translate,k,o)
  k.propose();k.approve('User');c=translate(k,o)
  root,owner,executor=self.keys()
  grant=issue_authority(root,pubkey(executor),c,100,'nonce-12345678');signed=approval(owner,c)
  output=run_verified(k,o,grant,signed,pubkey(root),pubkey(owner),executor,50,set())
  self.assertEqual(output['result']['value'],3);self.assertEqual(k.state,'completed')
  self.assertEqual(output['execution_contract']['operation'],'count_tokens')
 def test_wrong_signature(self):
  k,o=self.case();k.propose();k.approve('User');c=translate(k,o)
  root,owner,executor=self.keys();wrong=Ed25519PrivateKey.generate()
  grant=issue_authority(root,pubkey(executor),c,100,'nonce-12345678')
  with self.assertRaises(ExecutionDenied):run_verified(k,o,grant,approval(wrong,c),pubkey(root),pubkey(owner),executor,50,set())
  self.assertEqual(k.state,'approved')
 def test_tampered_input(self):
  k,o=self.case();k.propose();k.approve('User');o['doc42']['value']='tampered'
  with self.assertRaises(ExecutionDenied):translate(k,o)
 def test_unapproved(self):
  k,o=self.case()
  with self.assertRaises(BridgeError):translate(k,o)
 def test_no_implicit_operation_mapping(self):
  k,o=self.case();k.propose();k.approve('User')
  for op in ('yoga','saṃkṣip','prakāśaya','count_tokens'):
   k.session.contract['operation']=op
   with self.subTest(op=op),self.assertRaises(BridgeError):translate(k,o)
 def test_no_weakening(self):
  k,o=self.case();k.propose();k.approve('User');k.session.contract['constraints']=[]
  with self.assertRaises(BridgeError):translate(k,o)
 def test_bounded_property_matrix(self):
  # 5 documents x 2 approval states x 4 effects x 3 permissions.
  checked=0
  for txt,approve_it,effect,permission in itertools.product(('', 'one','a b','a\nb','नमस्ते hello'),(False,True),('śuddha','bāhya','pure',''),('internal','proposal_only','external_requires_approval')):
   k,o=self.case(txt)
   if approve_it:k.propose();k.approve('User')
   k.session.contract['effect']=effect;k.session.contract['permission']=permission
   should_accept=approve_it and effect=='śuddha' and permission=='internal'
   try:result=translate(k,o);accepted=True
   except (BridgeError,ExecutionDenied):accepted=False
   self.assertEqual(accepted,should_accept);checked+=1
  self.assertEqual(checked,120)
if __name__=='__main__':unittest.main()
