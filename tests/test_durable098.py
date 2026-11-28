import tempfile, unittest, hashlib
from pathlib import Path
from core080.durable098 import DurableReplayStore
from core080.verified096 import issue_authority, approval, ExecutionDenied
from core080.grounded089 import pubkey
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.grounded088 import canonical

class DurableTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'nonces.sqlite'
        self.contract={'task_id':'task42','owner':'User','executor':'AgentB','operation':'count_tokens','object_id':'doc42','object_type':'UTF8Document','result_type':'Int64','effect':'pure','permission':'internal','constraints':['no_modify']}
        value='One two three'; self.objects={'doc42':{'type':'UTF8Document','value':value,'sha256':hashlib.sha256(canonical({'type':'UTF8Document','value':value})).hexdigest()}}
        self.owner=Ed25519PrivateKey.generate(); self.executor=Ed25519PrivateKey.generate(); self.authority=Ed25519PrivateKey.generate()
        self.grant=issue_authority(self.authority,pubkey(self.executor),self.contract,1000,'nonce-unique-1001')
        self.approved=approval(self.owner,self.contract)
    def execute(self,store,objects=None,contract=None,grant=None,approved=None):
        return store.execute_once(contract or self.contract,objects or self.objects,grant or self.grant,approved or self.approved,pubkey(self.authority),pubkey(self.owner),self.executor,5)
    def test_replay_after_restart(self):
        with DurableReplayStore(self.path) as store:
            r=self.execute(store); self.assertEqual(r['body']['result']['value'],3)
        with DurableReplayStore(self.path) as store:
            with self.assertRaisesRegex(ExecutionDenied,'replayed'):self.execute(store)
    def test_tampered_document_does_not_consume_nonce(self):
        import copy
        tampered=copy.deepcopy(self.objects);tampered['doc42']['value']='not the same'
        with DurableReplayStore(self.path) as store:
            with self.assertRaises(ExecutionDenied):self.execute(store,objects=tampered)
            self.assertEqual(self.execute(store)['body']['result']['value'],3)
    def test_invalid_approval_does_not_consume_nonce(self):
        import copy
        bad=copy.deepcopy(self.approved);bad['signature']='invalid'
        with DurableReplayStore(self.path) as store:
            with self.assertRaises(ExecutionDenied):self.execute(store,approved=bad)
            self.execute(store)
    def test_distinct_nonce(self):
        with DurableReplayStore(self.path) as store:
            self.execute(store)
            grant=issue_authority(self.authority,pubkey(self.executor),self.contract,1000,'nonce-unique-1002')
            self.execute(store,grant=grant)
            self.assertEqual(store.db.execute('SELECT COUNT(*) FROM used_nonce').fetchone()[0],2)
    def test_same_nonce_other_authority_cannot_reuse_its_signature(self):
        with DurableReplayStore(self.path) as store:
            self.execute(store)
            with self.assertRaises(ExecutionDenied):
                store.execute_once(self.contract,self.objects,self.grant,self.approved,pubkey(self.owner),pubkey(self.owner),self.executor,5)
if __name__=='__main__': unittest.main()
