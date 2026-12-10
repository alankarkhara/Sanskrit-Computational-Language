import unittest,tempfile,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from copy import deepcopy
from unittest.mock import patch
from rc5 import e427_authority as a
from rc5.test_e423_workflow import case,KEY,PUB
from rc5.test_e426_control import fixture
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'ledger.db';self.id=uuid.uuid4().hex;self.l=a.Ledger(self.path,self.id)
    def auth(self,b):return a.issue(b,uuid.uuid4().hex,self.id,KEY)
    def runx(self,x,auth=None,head='h',cache=None):return a.execute(x,'s',head,auth or self.auth,PUB,KEY,KEY,self.l,cache=cache)
    def check(self,r,x,head='h',ledger=None):return a.verify(r,x,'s',head,PUB,PUB,PUB,ledger or self.l)
    def test_branches_restart(self):
        for t in (True,False):
            x=fixture(t);r=self.runx(x);self.assertTrue(self.check(r,x,ledger=a.Ledger(self.path,self.id)));self.assertEqual(len(r['body']['receipts']),3);self.assertEqual(a.c.value(r['body']['records']['e4']),13 if t else 11)
    def test_replay(self):
        x=case(['(add 2 3)']);saved=[]
        def auth(b):saved.append(self.auth(b));return saved[-1]
        r=self.runx(x,auth);self.assertTrue(self.check(r,x));self.l=a.Ledger(self.path,self.id)
        with patch.object(a.w.runtime,'run',wraps=a.w.runtime.run) as m:
            with self.assertRaises(ValueError):self.runx(x,lambda b:saved[0])
            self.assertEqual(m.call_count,0)
    def test_concurrent_claim(self):
        x=case(['(add 2 3)']);_,b,_=a.c.decision(x,a.c.plan(x),'e1',{},'s','h');p=self.auth(b);bar=Barrier(16)
        def attempt(_):
            l=a.Ledger(self.path,self.id);bar.wait(timeout=10)
            try:l.reserve([(b,p)],PUB);return True
            except ValueError:return False
        with ThreadPoolExecutor(16) as pool: self.assertEqual(sum(pool.map(attempt,range(16))),1)
        self.assertEqual(self.l.lookup(p['body']['nonce'])[1],'reserved')
    def test_wave_atomic(self):
        x=case(['(add 1 2)','(add 3 4)']);p=a.c.plan(x);jobs=[]
        for k in ('e1','e2'):
            _,b,_=a.c.decision(x,p,k,{},'s','h');jobs.append((b,self.auth(b)))
        self.l.reserve([jobs[1]],PUB)
        with self.assertRaises(ValueError):self.l.reserve(jobs,PUB)
        self.assertIsNone(self.l.lookup(jobs[0][1]['body']['nonce']))
    def test_failed_and_pending(self):
        x=case(['(divide 1 0)']);saved=[]
        def auth(b):saved.append(self.auth(b));return saved[-1]
        with self.assertRaises(ValueError):self.runx(x,auth)
        p=saved[0];self.assertEqual(self.l.lookup(p['body']['nonce'])[1],'failed')
        with self.assertRaises(ValueError):self.runx(x,lambda b:p)
        y=case(['(add 2 3)']);_,b,_=a.c.decision(y,a.c.plan(y),'e1',{},'s','h');q=self.auth(b);self.l.reserve([(b,q)],PUB)
        with self.assertRaises(ValueError):self.runx(y,lambda b:q)
    def test_tampering_and_context(self):
        x=case(['(add 2 3)']);r=self.runx(x);self.assertFalse(self.check(r,x,'new'))
        z=deepcopy(r);z['body']['receipts']['e1']['body']['result']='wrong';z['body']['receipts']['e1']['signature']=a.w.sign(KEY,z['body']['receipts']['e1']['body']);z['signature']=a.w.sign(KEY,z['body']);self.assertFalse(self.check(z,x))
        empty=a.Ledger(Path(self.tmp.name)/'empty.db',self.id);self.assertFalse(self.check(r,x,ledger=empty))
        with self.assertRaises(ValueError):a.Ledger(self.path,uuid.uuid4().hex)
    def test_cache_fresh_authority(self):
        x=case(['(add 2 3)']);cache=a.c.ConcurrentCache();r=self.runx(x,cache=cache);s=self.runx(x,cache=cache);self.assertEqual(cache.evaluations,1);self.assertNotEqual(r,s);self.assertTrue(self.check(r,x));self.assertTrue(self.check(s,x))
        with self.assertRaises(ValueError):self.runx(x,lambda b:r['body']['records']['e1']['permit'],cache=cache)
    def test_invalid_permit(self):
        x=case(['(add 2 3)']);p=[]
        def auth(b):
            q=self.auth(b);p.append(q);q['body']['binding']['head']='wrong';return q
        with self.assertRaises(ValueError):self.runx(x,auth)
        self.assertIsNone(self.l.lookup(p[0]['body']['nonce']))
