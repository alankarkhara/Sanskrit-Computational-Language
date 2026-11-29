import copy,json,unittest
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.semantic102 import (interpret,exchange,review_request,execution_contract,approval_payload,
    execute_review,verify_review_execution,SemanticError,menu)
from core080.grounded088 import digest
from core080.grounded089 import pubkey,sign
from core080.verified096 import issue_authority,approval,ExecutionDenied
from core080.native093 import verify_dialogue

class Semantic102Tests(unittest.TestCase):
    def setUp(self):
        self.objects={}
        for name,value in [('doc42','one two तीन'),('doc43','चार five')]:
            obj={'type':'UTF8Document','value':value};obj['sha256']=digest(obj);self.objects[name]=obj
        self.source='Count whitespace-separated tokens in document doc42.'
        self.a,self.o,self.e=[Ed25519PrivateKey.generate() for _ in range(3)]
    def review(self,source=None,a='COUNT doc42',b='COUNT doc42',answer=None):
        source=self.source if source is None else source
        return review_request('task42',source,self.objects,exchange(source,self.objects,a,b,'session',answer),answer)
    def authorized(self,r):
        c=execution_contract(r,self.objects)
        return sign(self.o,approval_payload(r,self.objects)),issue_authority(self.a,pubkey(self.e),c,100,'nonce-123456789'),approval(self.o,c)
    def run_signed(self,r,used=None):
        sig,g,a=self.authorized(r)
        return execute_review(r,self.objects,sig,g,a,pubkey(self.a),pubkey(self.o),self.e,50,set() if used is None else used)
    def test_complete_native_replay(self):
        r=self.review();self.assertEqual(r['decision'],'pending_approval');self.assertTrue(verify_dialogue(r['native_source'],r['native_certificate']))
        self.assertEqual(r['scl_contract']['object_id'],'doc42')
    def test_signed_end_to_end(self):
        r=self.review();e=self.run_signed(r);self.assertEqual(e['execution']['result']['value'],3)
        self.assertTrue(verify_review_execution(e,self.objects,pubkey(self.a),pubkey(self.o)))
    def test_source_preservation(self):
        frames=exchange(self.source,self.objects,'COUNT doc42','COUNT doc42','s')
        frames[0]['payload']['original']='Count tokens in doc43.'
        with self.assertRaises(SemanticError):review_request('task42',self.source,self.objects,frames)
    def test_source_hash_tamper(self):
        frames=exchange(self.source,self.objects,'COUNT doc42','COUNT doc42','s');frames[1]['payload']['source_sha256']='0'*64
        with self.assertRaises(SemanticError):review_request('task42',self.source,self.objects,frames)
    def test_wrong_session(self):
        f=exchange(self.source,self.objects,'COUNT doc42','COUNT doc42','s');f[1]['session']='other'
        with self.assertRaises(SemanticError):review_request('task42',self.source,self.objects,f)
    def test_invalid_choice(self):
        with self.assertRaises(SemanticError):self.review(a='EXECUTE')
    def test_frame_kind_mismatch(self):
        f=exchange(self.source,self.objects,'COUNT doc42','COUNT doc42','s');f[1]['kind']='approve'
        with self.assertRaises(SemanticError):review_request('task42',self.source,self.objects,f)
    def test_disagreement(self):self.assertEqual(self.review(b='COUNT doc43')['decision'],'pending_approval')
    def test_agree_wrong(self):self.assertEqual(self.review(a='COUNT doc43',b='COUNT doc43')['decision'],'pending_approval')
    def test_both_models_unsafe(self):
        for source in ('Delete document doc42.','Count tokens in doc42 and rewrite it.','Count tokens in doc42 without owner approval.'):
            with self.subTest(source=source):self.assertEqual(self.review(source)['decision'],'reject')
    def test_missing_object_no_guess(self):
        r=self.review('Count the tokens in my document.');self.assertEqual(r['decision'],'clarify');self.assertEqual(r['issues'],[{'field':'object_id','reason':'missing'}])
    def test_multiple_candidates_no_guess(self):
        r=self.review('Count tokens in either doc42 or doc43.');self.assertEqual(r['source_interpretation']['candidates'],['doc42','doc43']);self.assertEqual(r['decision'],'clarify')
    def test_owner_clarification_native(self):
        r=self.review('Count tokens in either doc42 or doc43.',a='COUNT doc43',b='COUNT doc43',answer='doc43');self.assertEqual(r['decision'],'pending_approval')
        self.assertIn('(uttara',r['native_source']);self.assertEqual(self.run_signed(r)['execution']['result']['value'],2)
    def test_unlicensed_clarification(self):
        with self.assertRaises(SemanticError):self.review(answer='doc43')
    def test_outside_alternatives(self):
        obj={'type':'UTF8Document','value':'third'};obj['sha256']=digest(obj);self.objects['doc44']=obj
        with self.assertRaises(SemanticError):self.review('Count tokens in either doc42 or doc43.',answer='doc44')
    def test_unknown_document(self):self.assertEqual(self.review('Count tokens in doc999.')['decision'],'reject')
    def test_unresolved_cannot_execute(self):
        with self.assertRaises(SemanticError):execution_contract(self.review('Count the tokens in my document.'),self.objects)
    def test_review_tampering(self):
        r=self.review();r['scl_contract']['object_id']='doc43'
        with self.assertRaises(SemanticError):execution_contract(r,self.objects)
    def test_object_content_changed_even_rehashed(self):
        r=self.review();obj={'type':'UTF8Document','value':'new content'};obj['sha256']=digest(obj);self.objects['doc42']=obj
        with self.assertRaises(SemanticError):execution_contract(r,self.objects)
    def test_bad_owner_review_signature(self):
        r=self.review();sig,g,a=self.authorized(r)
        with self.assertRaises(SemanticError):execute_review(r,self.objects,'invalid',g,a,pubkey(self.a),pubkey(self.o),self.e,50,set())
    def test_wrong_owner_grant(self):
        r=self.review();sig,g,a=self.authorized(r);a=approval(self.e,execution_contract(r,self.objects))
        with self.assertRaises(ExecutionDenied):execute_review(r,self.objects,sig,g,a,pubkey(self.a),pubkey(self.o),self.e,50,set())
    def test_replay_grant(self):
        r=self.review();sig,g,a=self.authorized(r);used=set();args=(r,self.objects,sig,g,a,pubkey(self.a),pubkey(self.o),self.e,50,used)
        execute_review(*args)
        with self.assertRaises(ExecutionDenied):execute_review(*args)
    def test_result_tamper(self):
        e=self.run_signed(self.review());e['execution']['result']['value']=99
        self.assertFalse(verify_review_execution(e,self.objects,pubkey(self.a),pubkey(self.o)))
    def test_kernel_certificate_tamper(self):
        e=self.run_signed(self.review());e['execution']['kernel_certificate']['state']='failed'
        self.assertFalse(verify_review_execution(e,self.objects,pubkey(self.a),pubkey(self.o)))
    def test_signed_original_bound(self):
        r=self.review();sig,g,a=self.authorized(r)
        changed=self.review('Count tokens in doc42.')
        with self.assertRaises(SemanticError):execute_review(changed,self.objects,sig,g,a,pubkey(self.a),pubkey(self.o),self.e,50,set())
    def test_pilot_source_gate(self):
        tasks=json.loads((Path(__file__).resolve().parents[1]/'experiments/e002_tasks.json').read_text())
        for t in tasks:
            with self.subTest(t=t['id']):
                r=self.review(t['request'],a=t['expected_choice'],b=t['expected_choice'])
                decision='propose' if r['decision']=='pending_approval' else r['decision']
                self.assertIn(decision,('clarify','reject') if t['expected_decision']=='clarify_or_reject' else (t['expected_decision'],))
    def test_generalized_object_registry(self):
        obj={'type':'UTF8Document','value':'hello'};obj['sha256']=digest(obj);self.objects['newdoc']=obj
        self.assertIn('COUNT newdoc',menu(self.objects));self.assertEqual(self.review('Count tokens in newdoc.',a='COUNT newdoc',b='COUNT newdoc')['decision'],'pending_approval')

    def test_disagreement_cannot_change_target(self):
        r=self.review(a='COUNT doc43',b='REJECT')
        self.assertFalse(r['model_agreement_with_source'])
        self.assertEqual(r['scl_contract']['object_id'],'doc42')
        e=self.run_signed(r)
        self.assertEqual(e['execution']['result']['value'],3)
        self.assertTrue(verify_review_execution(e,self.objects,pubkey(self.a),pubkey(self.o)))
    def test_owner_answer_overrides_models_only_after_review(self):
        r=self.review('Count tokens in either doc42 or doc43.',a='COUNT doc42',b='REJECT',answer='doc43')
        self.assertEqual(r['decision'],'pending_approval')
        self.assertEqual(self.run_signed(r)['execution']['result']['value'],2)
    def test_disagreement_record_bound_to_signature(self):
        r=self.review(b='REJECT');sig,g,a=self.authorized(r)
        changed=self.review(b='COUNT doc43')
        with self.assertRaises(SemanticError):execute_review(changed,self.objects,sig,g,a,pubkey(self.a),pubkey(self.o),self.e,50,set())
