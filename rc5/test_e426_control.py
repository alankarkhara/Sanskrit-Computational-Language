import unittest
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch
from rc5 import e426_control as c
from rc5.test_e423_workflow import case,KEY,PUB
from rc5.test_e425_parallel import auth

def fixture(t=True):
    return case(['(bool_and satya '+('satya' if t else 'asatya')+')','(add 7 5) yadi @e1 satya' if t else '(divide 1 0) yadi @e1 satya','(divide 1 0) yadi @e1 asatya' if t else '(add 8 2) yadi @e1 asatya','(add (saṅgama @e1 @e2 @e3) 1)'])
def run(x,cache=None,a=auth,head='h',workers=4):return c.execute(x,'s',head,a,PUB,KEY,KEY,workers,cache)
def check(r,x,head='h'):return c.verify(r,x,'s',head,PUB,PUB,PUB)
class Tests(unittest.TestCase):
    def test_branches(self):
        for t in (True,False):
            x=fixture(t);asked=[]
            def a(b):asked.append(b['label']);return auth(b)
            r=run(x,a=a);self.assertTrue(check(r,x));rows=r['body']['records'];self.assertEqual(c.value(rows['e4']),13 if t else 11);self.assertEqual(rows['e3' if t else 'e2'],{'status':'skipped'});self.assertEqual(len(asked),3);self.assertEqual(r,run(x,workers=1))
    def test_invalid_merge(self):
        x=fixture();
        for expr in ('(saṅgama @e1 @e3 @e2)','(saṅgama @e1 @e2 @e4)','(saṅgama @e1 @e2 @e2)','(saṅgama @e1 @e2)'):
            y=deepcopy(x);y['source']=y['source'].replace('(saṅgama @e1 @e2 @e3)',expr)
            with self.assertRaises(ValueError):run(y)
    def test_block(self):
        x=fixture(); list(x['receipts'].values())[1]['permission']=False;r=run(x);self.assertEqual(r['body']['records']['e4'],{'status':'blocked'});self.assertTrue(check(r,x))
        x=fixture();x['source']=x['source'].replace('(bool_and satya satya)','(add 1 2)');r=run(x);self.assertEqual(r['body']['records']['e4'],{'status':'blocked'});self.assertTrue(check(r,x))
    def test_cache(self):
        x=case(['(add 2 3)','(add 2 3)','(multiply @e1 @e2)']);cache=c.ConcurrentCache();r=run(x,cache);self.assertEqual(cache.evaluations,2);self.assertEqual(cache.hits,1);self.assertEqual(r,run(x));self.assertTrue(check(r,x));asked=[]
        def a(b):asked.append(b['label']);return auth(b)
        z=run(x,cache,a,head='new');self.assertEqual(cache.evaluations,2);self.assertEqual(len(asked),3);self.assertTrue(check(z,x,'new'));self.assertFalse(check(r,x,'new'))
        with self.assertRaises(ValueError):run(x,cache,a=lambda b:{})
    def test_single_flight(self):
        cache=c.ConcurrentCache();started=Event();release=Event();original=c.w.runtime.run
        def slow(source):started.set();assert release.wait(5);return original(source)
        source='(gaṇanā task (upayoga gaṇita) (darśaya result (add 2 3)))'
        # Use a canonical runtime program from a real event instead of guessing package spelling.
        x=case(['(add 2 3)']);_,source=c.decision(x,c.plan(x),'e1',{},'s','h') [1:]
        with patch.object(c.w.runtime,'run',side_effect=slow) as m, ThreadPoolExecutor(2) as pool:
            f=pool.submit(cache.run,source);self.assertTrue(started.wait(5));g=pool.submit(cache.run,source);release.set();self.assertEqual(f.result(),g.result());self.assertEqual(m.call_count,1)
    def test_tamper(self):
        x=fixture();r=run(x);z=deepcopy(r);b=z['body'];row=b['records']['e4'];row['result']['body']['binding']['selection'][0][-1]='e3';row['result']['signature']=c.w.sign(KEY,row['result']['body']);z['signature']=c.w.sign(KEY,b);self.assertFalse(check(z,x));self.assertFalse(check(r,fixture(False)))
    def test_failed_cache(self):
        cache=c.ConcurrentCache(1);x=case(['(divide 1 0)']);
        for _ in range(2):
            with self.assertRaises(ValueError):run(x,cache)
        self.assertEqual(cache.evaluations,2)
