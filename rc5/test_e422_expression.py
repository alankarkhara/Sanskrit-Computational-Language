import unittest
from copy import deepcopy
from rc5.e422_expression import *
from rc5.test_e421_compute import fixture,KEY,PUB

def case(expr):
    x=fixture();x['source']=x['source'][:-1]+' :: '+expr+'.';return x

def run_case(expr):
    x=case(expr);a=permit(x,'e1','s','h',KEY);r=execute(x,'e1','s','h',a,PUB,KEY)
    assert verify(r,x,'e1','s','h',a,PUB,PUB)
    return r['body']['computation']['payload']['outputs'][0]['value']

class Tests(unittest.TestCase):
    def test_exact(self):
        cases=[('(guṇana sapta pañca)',35),('(vyavakalana sapta pañca)',2),('(vyavakalana pañca sapta)',-2),('(bhājana sapta pañca)',{'numerator':7,'denominator':5}),('(bhājana pañca sapta)',{'numerator':5,'denominator':7}),('(yojana (guṇana 7 5) 2)',37),('(guṇana (yojana 7 5) 2)',24),('(yojana (bhinnam 1 3) (bhinnam 1 6))',{'numerator':1,'denominator':2}),('(ghāta tri catur)',81),('(dot (sūcī 1 2) (sūcī 3 4))',11),('(matrix_multiply (sūcī (sūcī 1 2) (sūcī 3 4)) (sūcī (sūcī 2 0) (sūcī 1 2)))',[[4,4],[10,8]]),('(yadi (bool_and satya asatya) (add 1 2) (multiply 3 4))',12),('(sequence_sort (sūcī 9 1 7))',[1,7,9]),('(set_union (sūcī 1 2) (sūcī 2 3))',[1,2,3])]
        for expr,want in cases:
            with self.subTest(expr=expr):self.assertEqual(run_case(expr),want)
    def test_malformed(self):
        for expr in ['(add 1 2','(add 1 2))','(evil 1 2)','(add 1.5 2)','(add x 2)','(add 1 2) (add 3 4)','(pāṭha abc)','(add 1 '+str(2**256)+')','(add 01 2)','(bhinnam 1)','(add 1 (yadi satya 2))','(add 1 '+ '(add 1 '*20+'1'+')'*20+')']:
            with self.subTest(expr=expr),self.assertRaises(ValueError):parse_expression(expr)
    def test_runtime_invalid(self):
        for expr in ['(divide 1 0)','(add satya 1)','(add 1)','(dot (sūcī 1) (sūcī 2 3))','(add (bhinnam 1 0) 1)']:
            with self.subTest(expr=expr),self.assertRaises(ValueError):run_case(expr)
    def test_binding(self):
        x=case('(guṇana sapta pañca)');a=permit(x,'e1','s','h',KEY);r=execute(x,'e1','s','h',a,PUB,KEY)
        for expr in ['(guṇana sapta ṣaṭ)','(yojana sapta pañca)','(multiply 7 5)','(guṇana pañca sapta)']:
            with self.subTest(expr=expr),self.assertRaises(ValueError):execute(case(expr),'e1','s','h',a,PUB,KEY)
        self.assertFalse(verify(r,x,'e1','s','other',a,PUB,PUB))
        for p in (None,False):
            y=deepcopy(x);next(iter(y['receipts'].values()))['permission']=p
            with self.assertRaises(ValueError):execute(y,'e1','s','h',a,PUB,KEY)
        r['body']['computation']['payload']['outputs'][0]['value']=36;r['signature']=sign(KEY,r['body']);self.assertFalse(verify(r,x,'e1','s','h',a,PUB,PUB))
    def test_ambiguity_and_missing_permit(self):
        x=case('(add 1 2)');y=deepcopy(x);y['entities'].append(dict(y['entities'][-1],version='2'))
        with self.assertRaises(ValueError):permit(y,'e1','s','h',KEY)
        with self.assertRaises(ValueError):execute(x,'e1','s','h',{},PUB,KEY)
        with self.assertRaises(ValueError):permit(x,'e2','s','h',KEY)
    def test_no_execution_during_permit(self):
        x=case('(divide 1 0)');a=permit(x,'e1','s','h',KEY)
        with self.assertRaises(ValueError):execute(x,'e1','s','h',a,PUB,KEY)
