import unittest
from copy import deepcopy
from rc5.e423_workflow import *
from rc5.test_e421_compute import fixture,KEY,PUB

def case(exprs):
    x=fixture();clause=x['source'].split(': ',1)[1][:-1]
    x['source']='\n'.join(f'e{i}: {clause}.' for i in range(1,len(exprs)+1))
    x['receipts']={digest(e):{'permission':True} for e in ProductiveGraph().evaluate(x)['candidates'][0]['events']}
    x['source']='\n'.join(f'e{i}: {clause} :: {expr}.' for i,expr in enumerate(exprs,1));return x

def step(x,h,label):
    a=permit(x,label,'s','h',h,PUB,PUB,KEY)
    r=execute(x,label,'s','h',h,a,PUB,PUB,KEY)
    return h+[dict(permit=a,result=r)]
def run_case(exprs):
    x=case(exprs);h=[]
    for label in plan(x)[0]:h=step(x,h,label)
    r=certify(x,'s','h',h,PUB,PUB,KEY)
    assert verify(r,x,'s','h',h,PUB,PUB,PUB)
    return x,h,r

class Tests(unittest.TestCase):
    def test_exact(self):
        for expressions,want in [(['(multiply 7 5)','(add @e1 10)','(divide @e2 3)'],[35,45,15]),(['(divide 1 3)','(add @e1 (bhinnam 1 6))'],[{'numerator':1,'denominator':3},{'numerator':1,'denominator':2}]),(['(sequence_sort (sūcī 9 1 7))','(dot @e1 (sūcī 1 2 3))'],[[1,7,9],42]),(['(bool_and satya asatya)','(yadi @e1 (add 1 2) (multiply 3 4))'],[False,12]),(['(add 2 3)','(multiply @e1 @e1)','(subtract @e2 @e1)'],[5,25,20])]:
            with self.subTest(expressions=expressions):self.assertEqual(list(run_case(expressions)[2]['body']['results'].values()),want)
    def test_invalid_refs(self):
        for exprs in [['(add @e1 1)'],['(add @e2 1)','(add 1 2)'],['(add 1 2)','(add @missing 1)'],['(add 1 2)','(add @e1.x 1)'],['(add 1 2)','(@e1 1 2)']]:
            with self.subTest(exprs=exprs),self.assertRaises(ValueError):plan(case(exprs))
    def test_order_and_missing_permit(self):
        x=case(['(add 1 2)','(add @e1 3)'])
        with self.assertRaises(ValueError):permit(x,'e2','s','h',[],PUB,PUB,KEY)
        with self.assertRaises(ValueError):execute(x,'e1','s','h',[],{},PUB,PUB,KEY)
        h=step(x,[],'e1')
        with self.assertRaises(ValueError):certify(x,'s','h',h,PUB,PUB,KEY)
        with self.assertRaises(ValueError):step(x,h,'e1')
    def test_tamper(self):
        x,h,r=run_case(['(add 1 2)','(multiply @e1 3)'])
        for resign in [False,True]:
            z=deepcopy(h);b=z[0]['result']['body'];b['computation']['payload']['outputs'][0]['value']=999
            if resign:z[0]['result']['signature']=sign(KEY,b)
            self.assertFalse(verify(r,x,'s','h',z,PUB,PUB,PUB))
            with self.assertRaises(ValueError):permit(x,'e2','s','h',z[:1],PUB,PUB,KEY)
        self.assertFalse(verify(r,x,'s','h',h[::-1],PUB,PUB,PUB))
        self.assertFalse(verify(r,x,'s','other',h,PUB,PUB,PUB))
        r['body']['results']['e2']=99;r['signature']=sign(KEY,r['body']);self.assertFalse(verify(r,x,'s','h',h,PUB,PUB,PUB))
    def test_denied_and_changed_source(self):
        x,h,r=run_case(['(add 1 2)','(add @e1 3)'])
        for p in (False,None):
            y=deepcopy(x);list(y['receipts'].values())[1]['permission']=p
            z=step(y,[],'e1')
            with self.assertRaises(ValueError):step(y,z,'e2')
        y=deepcopy(x);y['source']=y['source'].replace('@e1 3','@e1 4');self.assertFalse(verify(r,y,'s','h',h,PUB,PUB,PUB))
    def test_failed_operation_blocks(self):
        x=case(['(divide 1 0)','(add @e1 1)']);a=permit(x,'e1','s','h',[],PUB,PUB,KEY)
        with self.assertRaises(ValueError):execute(x,'e1','s','h',[],a,PUB,PUB,KEY)
        with self.assertRaises(ValueError):step(x,[],'e2')
