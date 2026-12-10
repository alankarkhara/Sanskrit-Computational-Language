import unittest,itertools
from copy import deepcopy
from rc5.context_review import *
from core080.grounded089 import Ed25519PrivateKey,pubkey
from grammar.coord_negation_rc4 import analyze_negative_document

class ContextTests(unittest.TestCase):
    def test_quantifiers(self):
        members=['a','b','c']; n=0
        for vals in itertools.product((True,False,None),repeat=3):
            completions=list(itertools.product(*[(True,False) if v is None else (v,) for v in vals]))
            for mode,k in [('all',None),('any',None)]+[(m,k) for m in ('exactly','at_least','at_most') for k in range(4)]:
                with self.subTest(vals=vals,mode=mode,k=k):
                    outcomes=[]
                    for c in completions:
                        s=sum(c); outcomes.append(all(c) if mode=='all' else any(c) if mode=='any' else s==k if mode=='exactly' else s>=k if mode=='at_least' else s<=k)
                    expected=outcomes[0] if len(set(outcomes))==1 else None
                    self.assertIs(quantity_review(mode,members,dict(zip(members,vals)),k)['truth'],expected);n+=1
        self.assertEqual(n,378)
    def test_compounds(self):
        for source,scope,expected in [('pītāmbaram',None,'ambiguous'),('pītāmbaram','head','review_ready'),('pītāmbaram','external','review_ready'),('pītāmbaram','group','hold'),('xyz',None,'unsupported')]:
            with self.subTest(source=source,scope=scope): self.assertEqual(compound_review(source,scope)['status'],expected)
    def test_reference(self):
        objs={'a':{'type':'note','version':1},'b':{'type':'note','version':2},'c':{'type':'person','version':1}}
        for ids,confirmed,expected in [(['a','c'],None,'review_ready'),(['a','b'],None,'ambiguous'),(['a','b'],'b','review_ready'),(['a','b'],'c','hold'),(['a','d'],None,'hold')]:
            with self.subTest(ids=ids,confirmed=confirmed): self.assertEqual(reference_review(ids,'note',objs,confirmed)['status'],expected)
    def test_guards(self):
        for a,b in itertools.product((True,False,None),repeat=2):
            with self.subTest(a=a,b=b):
                expected=False if a is False or b is True else True if a is True and b is False else None
                self.assertIs(guard_review({'all':['success',{'not':'exception'}]},{'success':a,'exception':b})['truth'],expected)
    def test_signed(self):
        key=Ed25519PrivateKey.from_private_bytes(bytes(range(32))); other=Ed25519PrivateKey.from_private_bytes(bytes(range(1,33)))
        ctx={'run':'fictional','version':1}; r=quantity_review('all',['a'],{'a':True}); cert=signed_review(key,ctx,r)
        self.assertTrue(verify_review(cert,pubkey(key),ctx,r))
        self.assertFalse(verify_review(cert,pubkey(other),ctx,r))
        self.assertFalse(verify_review(cert,pubkey(key),dict(ctx,version=2),r))
        tampered=deepcopy(cert);tampered['body']['report']['truth']=False
        self.assertFalse(verify_review(tampered,pubkey(key),ctx,r))
        self.assertFalse(verify_review(cert,pubkey(key),ctx,dict(r,authorized=True)))
    def test_negation(self):
        for words,pol in [('rāmaḥ apramāṇitam patram paṭhati','asserted_in_text'),('rāmaḥ apramāṇitam patram na paṭhati','negated_in_text')]:
            tokens=words.split(); spans=[{'text':w} for w in tokens]; rows=analyze_negative_document(spans,tokens)['readings'];self.assertTrue(rows)
            for row in rows: self.assertEqual(row['relation']['action_polarity'],pol);self.assertEqual(row['relation']['document_property']['value'],'negated_in_text')
