import unittest, tempfile, hashlib, copy
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.unified094 import Kernel
from core080.bridge097 import run_verified_durable, BridgeError, translate
from core080.verified096 import issue_authority, approval, ExecutionDenied
from core080.grounded089 import pubkey
from core080.grounded088 import canonical

class IntegratedDurability(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'replay.sqlite'
        self.owner=Ed25519PrivateKey.generate();self.executor=Ed25519PrivateKey.generate();self.authority=Ed25519PrivateKey.generate()
        self.objects={'doc42':{'type':'UTF8Document','value':'one two three','sha256':hashlib.sha256(canonical({'type':'UTF8Document','value':'one two three'})).hexdigest()}}
    def task(self,approved=True):
        k=Kernel('task42','User',{'User':'manuṣya','AgentB':'abhikartṛ'},{'doc42':'UTF8Document'},
        {'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42','object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','permission':'internal','constraints':['source_only','no_modify']})
        if approved:k.propose();k.approve('User')
        return k
    def evidence_inputs(self,k,nonce='nonce-unique-0991'):
        c=translate(k,self.objects)
        return issue_authority(self.authority,pubkey(self.executor),c,1000,nonce), approval(self.owner,c)
    def run_task(self,k,grant,owner_approval,objects=None):
        return run_verified_durable(k,objects or self.objects,grant,owner_approval,pubkey(self.authority),pubkey(self.owner),self.executor,5,self.path)
    def test_approved_execution_completes_and_replay_survives_new_kernel(self):
        k=self.task();g,a=self.evidence_inputs(k)
        result=self.run_task(k,g,a)
        self.assertEqual(result['result']['value'],3);self.assertEqual(k.state,'completed')
        k2=self.task()
        with self.assertRaisesRegex(ExecutionDenied,'replayed'):self.run_task(k2,g,a)
        self.assertEqual(k2.state,'approved')
    def test_missing_approval_no_nonce_consumption(self):
        k=self.task(False);approved=self.task();g,a=self.evidence_inputs(approved)
        with self.assertRaises(BridgeError):self.run_task(k,g,a)
        self.assertEqual(self.run_task(approved,g,a)['result']['value'],3)
    def test_invalid_signature_does_not_consume_nonce(self):
        k=self.task();g,a=self.evidence_inputs(k);bad=copy.deepcopy(a);bad['signature']='bad'
        with self.assertRaises(ExecutionDenied):self.run_task(k,g,bad)
        self.assertEqual(self.run_task(k,g,a)['kernel_state'],'completed')
    def test_tampered_object_does_not_consume_nonce(self):
        k=self.task();g,a=self.evidence_inputs(k);bad=copy.deepcopy(self.objects);bad['doc42']['value']='modified'
        with self.assertRaises(ExecutionDenied):self.run_task(k,g,a,bad)
        self.assertEqual(self.run_task(k,g,a)['kernel_state'],'completed')
    def test_forged_approval_no_execution(self):
        k=self.task();g,a=self.evidence_inputs(k);wrong=Ed25519PrivateKey.generate()
        c=translate(k,self.objects);a=approval(wrong,c)
        with self.assertRaises(ExecutionDenied):self.run_task(k,g,a)
        self.assertEqual(k.state,'approved')
    def test_unknown_effect_rejected_before_nonce_consumption(self):
        k=self.task();g,a=self.evidence_inputs(k);k.session.contract['effect']='external'
        with self.assertRaises(BridgeError):self.run_task(k,g,a)
        k.session.contract['effect']='śuddha'
        self.assertEqual(self.run_task(k,g,a)['kernel_state'],'completed')

if __name__=='__main__':unittest.main()
