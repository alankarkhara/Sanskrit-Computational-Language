import unittest
from copy import deepcopy
from rc5 import e423_workflow as w
from rc5.e424_cache import CachedWorkflow
from rc5.test_e423_workflow import case,run_case,KEY,PUB

def run(c,x,head='h'):
    h=[]
    for label in w.plan(x)[0]:
        a=c.permit(x,label,'s',head,h,PUB,PUB,KEY)
        r=c.execute(x,label,'s',head,h,a,PUB,PUB,KEY)
        h.append(dict(permit=a,result=r))
    r=c.certify(x,'s',head,h,PUB,PUB,KEY)
    assert w.verify(r,x,'s',head,h,PUB,PUB,PUB)
    return h,r

BASE=['(multiply 7 5)','(add 8 2)','(add @e1 10)','(add @e3 @e2)']
class Tests(unittest.TestCase):
    def test_cold_and_warm(self):
        c=CachedWorkflow();x=case(BASE);h,r=run(c,x)
        self.assertEqual(c.evaluations,4);self.assertEqual(c.hits,16)
        self.assertEqual((h,r),run_case(BASE)[1:]);run(c,x,'new');self.assertEqual(c.evaluations,4)
    def test_mutations(self):
        for i,new,n in [(0,'(multiply 8 5)',3),(1,'(add 8 3)',2),(2,'(add @e1 11)',2),(3,'(subtract @e3 @e2)',1)]:
            c=CachedWorkflow();run(c,case(BASE));a=BASE.copy();a[i]=new
            run(c,case(a),'new');self.assertEqual(c.evaluations,4+n)
    def test_stale_permit(self):
        c=CachedWorkflow();x=case(BASE);h,r=run(c,x)
        with self.assertRaises(ValueError):c.execute(x,'e1','s','new',[],h[0]['permit'],PUB,PUB,KEY)
        y=deepcopy(x);list(y['receipts'].values())[0]['permission']=False
        with self.assertRaises(ValueError):c.permit(y,'e1','s','h',[],PUB,PUB,KEY)
    def test_tamper_and_copy(self):
        c=CachedWorkflow();x=case(BASE);h,r=run(c,x)
        for resign in (False,True):
            z=deepcopy(h[:1]);b=z[0]['result']['body'];b['computation']['payload']['outputs'][0]['value']=999
            if resign:z[0]['result']['signature']=w.sign(KEY,b)
            with self.assertRaises(ValueError):c.permit(x,'e2','s','h',z,PUB,PUB,KEY)
        self.assertEqual(run(c,x)[1],r)
    def test_failure_and_eviction(self):
        c=CachedWorkflow(1);x=case(['(divide 1 0)']);a=c.permit(x,'e1','s','h',[],PUB,PUB,KEY)
        for _ in range(2):
            with self.assertRaises(ValueError):c.execute(x,'e1','s','h',[],a,PUB,PUB,KEY)
        self.assertEqual(c.evaluations,2);self.assertEqual(c.hits,0)
        run(c,case(BASE));self.assertEqual(len(c._cache),1);c.clear();self.assertFalse(c._cache)
