import unittest
from copy import deepcopy
from threading import Barrier
from unittest.mock import patch
from rc5 import e425_parallel as p
from rc5.test_e423_workflow import case,KEY,PUB
from rc5.e423_workflow import sign

def auth(b):return {'body':b,'signature':sign(KEY,b)}
def run(x,g,workers=4,a=auth):return p.execute(x,g,'s','h',a,PUB,KEY,KEY,workers)
def verify(r,x,g):return p.verify(r,x,g,'s','h',PUB,PUB,PUB)
class Tests(unittest.TestCase):
    def test_parallel_overlap(self):
        x=case(['(multiply 7 5)','(add 8 2)','(add @e1 @e2)']);barrier=Barrier(2);original=p.w.runtime.run
        def measured(source):
            if '(multiply 7 5)' in source or '(add 8 2)' in source:barrier.wait(timeout=5)
            return original(source)
        with patch.object(p.w.runtime,'run',side_effect=measured):r=run(x,{})
        self.assertTrue(verify(r,x,{}));self.assertEqual(r['body']['waves'],[['e1','e2'],['e3']]);self.assertEqual(r['body']['records']['e3']['result']['body']['computation']['payload']['outputs'][0]['value'],45)
        self.assertEqual(r,run(x,{},1))
    def test_branches(self):
        for truth in (True,False):
            x=case(['(bool_and satya '+('satya' if truth else 'asatya')+')','(add 7 5)' if truth else '(divide 1 0)','(divide 1 0)' if truth else '(add 8 2)','(add @e2 1)','(add @e3 1)']);g={'e2':{'event':'e1','equals':True},'e3':{'event':'e1','equals':False}};asked=[]
            def a(b):asked.append(b['label']);return auth(b)
            r=run(x,g,a=a);self.assertTrue(verify(r,x,g));rows=r['body']['records'];skip='e3' if truth else 'e2';block='e5' if truth else 'e4';self.assertEqual(rows[skip],{'status':'skipped'});self.assertEqual(rows[block],{'status':'blocked'});self.assertNotIn(skip,asked);self.assertNotIn(block,asked);self.assertEqual(len(asked),3)
    def test_nonboolean_guard(self):
        x=case(['(add 1 2)','(divide 1 0)']);g={'e2':{'event':'e1','equals':True}};r=run(x,g);self.assertEqual(r['body']['records']['e2'],{'status':'blocked'});self.assertTrue(verify(r,x,g))
    def test_invalid_guards(self):
        x=case(['(add 1 2)','(add 2 3)'])
        for g in ({'e1':{'event':'e2','equals':True}},{'e2':{'event':'e1','equals':1}},{'e2':{'event':'e2','equals':False}}):
            with self.assertRaises(ValueError):run(x,g)
    def test_permit_denied(self):
        x=case(['(add 1 2)','(add 2 3)']);original=p.w.runtime.run
        with patch.object(p.w.runtime,'run',wraps=original) as m:
            with self.assertRaises(ValueError):run(x,{},a=lambda b:auth(b) if b['label']=='e1' else {})
            self.assertEqual(m.call_count,0)
        x=deepcopy(x);list(x['receipts'].values())[0]['permission']=False;r=run(x,{});self.assertEqual(r['body']['records']['e1'],{'status':'blocked'});self.assertTrue(verify(r,x,{}))
    def test_tamper(self):
        x=case(['(bool_and satya satya)','(add 2 3)']);g={'e2':{'event':'e1','equals':True}};r=run(x,g)
        for mutation in ('result','skip','wave'):
            z=deepcopy(r);b=z['body']
            if mutation=='result':
                v=b['records']['e2']['result'];v['body']['computation']['payload']['outputs'][0]['value']=999;v['signature']=sign(KEY,v['body'])
            elif mutation=='skip':b['records']['e2']={'status':'skipped'}
            else:b['waves']=[['e1','e2']]
            z['signature']=sign(KEY,b);self.assertFalse(verify(z,x,g))
        self.assertFalse(verify(r,x,{}));self.assertFalse(p.verify(r,x,g,'s','new',PUB,PUB,PUB))
