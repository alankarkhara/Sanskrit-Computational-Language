import unittest
from rc5.review_gateway import review,GENERIC,SCOPE
from rc5.e210_minimal import establish
from rc5.e29_dependencies import signed_confirm
from rc5.e210_benchmark import OR
from rc5.e24_benchmark import KEY,PUB
from rc5.clarification import digest
class ReviewGatewayTests(unittest.TestCase):
    def test_generated(self):
        x=review({'operation':'generated_clause','source':'deva, rāmaḥ phalam paṭhati'});self.assertEqual(x['status'],'single');self.assertFalse(x['authorized'])
        x=review({'operation':'generated_clause','source':'rāmaḥ sītayā saha vane gacchati'});self.assertEqual(x['status'],'ambiguous');self.assertEqual(len(x['report']['candidates']),2)
    def test_guard_review(self):
        q={'operation':'guard_review','guard':OR};self.assertEqual(review(q)['status'],'hold')
        self.assertEqual(review(q,trusted_context={'snapshot':{'facts':{'a':True}}})['status'],'condition_met')
        self.assertEqual(review(q,trusted_context={'snapshot':{'facts':{'a':False}}})['status'],'hold')
    def fixture(self,scope):
        old={'facts':{'a':True,'b':False}};e=establish('Q',True,'r','1',OR,old,KEY,confirmation_scope=SCOPE) if scope==SCOPE else signed_confirm('Q',True,'r','1',OR,old,KEY)
        q=dict(operation='guard_clarification_handoff',envelope=e);t=dict(public_key=PUB,anchor=digest(e),question='Q',run='r',version='2',guard=OR,snapshot={'facts':{'a':True,'b':True}},confirmation_scope=scope);return q,t
    def test_truth_scope_reuse(self):
        q,t=self.fixture(SCOPE);self.assertEqual(review(q,trusted_context=t)['status'],'reuse');t['snapshot']={'facts':{'b':True}};self.assertEqual(review(q,trusted_context=t)['status'],'hold')
    def test_generic_no_truth_shortcut(self):
        q,t=self.fixture(GENERIC);self.assertEqual(review(q,trusted_context=t)['status'],'reask');t['confirmation_scope']=SCOPE;self.assertEqual(review(q,trusted_context=t)['status'],'hold')
    def test_untrusted_scope_or_anchor(self):
        q,t=self.fixture(SCOPE);t['confirmation_scope']=GENERIC;self.assertEqual(review(q,trusted_context=t)['status'],'hold');t['confirmation_scope']=SCOPE;t['anchor']='0'*64;self.assertEqual(review(q,trusted_context=t)['status'],'hold')
