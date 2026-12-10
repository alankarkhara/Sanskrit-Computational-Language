import unittest
from copy import deepcopy
from rc5.e421_compute import *
from rc5.test_e420_productive import sample,KEY,PUB

def fixture():
    x=sample();x['lexicon']['nouns']['guṇana']='a_n';x['lexicon']['verbs'].append(dict(root='gaṇ',predicate='calculate',stems={'active':{'present':'gaṇaya'}},roles={'kartā':'prathamā','karma':'dvitīyā'},nonfinite={}));x['predicates']['calculate']=['actor','object'];x['entities'].append(dict(id='math',version='1',kind='object',lemma='guṇana',name='Computation task',pronoun='it'));x['source']='e1: śiṣyaḥ guṇanam gaṇayati.';e=ProductiveGraph().evaluate(x)['candidates'][0]['events'][0];x['receipts']={digest(e):{'permission':True}};return x

def run_case(x,t):
    a=permit(x,t,'e1','s','h',KEY);r=execute(x,t,'e1','s','h',a,PUB,KEY)
    assert verify(r,x,t,'e1','s','h',a,PUB,PUB)
    return r,a

class Tests(unittest.TestCase):
    def test_operations(self):
        x=fixture()
        cases=[('add',[7,5],12),('subtract',[7,5],2),('multiply',[7,5],35),('divide',[7,5],{'numerator':7,'denominator':5}),('add',[{'numerator':1,'denominator':3},{'numerator':1,'denominator':6}],{'numerator':1,'denominator':2}),('dot',[[1,2],[3,4]],11),('matrix_multiply',[[[1,2],[3,4]],[[2,0],[1,2]]],[[4,4],[10,8]]),('determinant',[[[1,2],[3,4]]],-2),('solve_linear',[[[2,0],[0,3]],[1,2]],[{'numerator':1,'denominator':2},{'numerator':2,'denominator':3}]),('set_union',[[1,2],[2,3]],[1,2,3]),('sequence_sort',[[9,1,7]],[1,7,9]),('bool_and',[True,False],False),('power',[3,4],81),('median',[[1,2,3,4]],{'numerator':5,'denominator':2})]
        for op,args,want in cases:
            with self.subTest(op=op):
                r,_=run_case(x,dict(object=['math','1'],operator=op,args=args));self.assertEqual(r['body']['computation']['payload']['outputs'][0]['value'],want)
    def test_denied_unknown(self):
        x=fixture();t=dict(object=['math','1'],operator='multiply',args=[7,5]);a=permit(x,t,'e1','s','h',KEY)
        for p in (False,None):
            y=deepcopy(x);next(iter(y['receipts'].values()))['permission']=p
            with self.assertRaises(ValueError):execute(y,t,'e1','s','h',a,PUB,KEY)
    def test_stale(self):
        x=fixture();t=dict(object=['math','1'],operator='multiply',args=[7,5]);r,a=run_case(x,t)
        for change in (dict(t,args=[7,6]),dict(t,operator='add'),dict(t,object=['math','2'])):
            with self.assertRaises(ValueError):execute(x,change,'e1','s','h',a,PUB,KEY)
        self.assertFalse(verify(r,x,t,'e1','s','other',a,PUB,PUB))
        y=deepcopy(x);y['entities'].append(dict(y['entities'][-1],version='2'))
        with self.assertRaises(ValueError):execute(y,t,'e1','s','h',a,PUB,KEY)
    def test_invalid_operands(self):
        x=fixture()
        for op,args in [('divide',[1,0]),('add',[True,1]),('add',[1.5,2]),('add',['(evil)',2]),('multiply',[2**256,1]),('unknown',[1]),('solve_linear',[[[1,2],[2,4]],[1,2]])]:
            with self.subTest(op=op,args=args),self.assertRaises(ValueError):run_case(x,dict(object=['math','1'],operator=op,args=args))
    def test_tamper(self):
        x=fixture();t=dict(object=['math','1'],operator='multiply',args=[7,5]);r,a=run_case(x,t)
        r['body']['computation']['payload']['outputs'][0]['value']=36
        self.assertFalse(verify(r,x,t,'e1','s','h',a,PUB,PUB));r['signature']=sign(KEY,r['body']);self.assertFalse(verify(r,x,t,'e1','s','h',a,PUB,PUB))
    def test_permission_not_permit(self):
        x=fixture();t=dict(object=['math','1'],operator='multiply',args=[7,5]);self.assertFalse(ProductiveGraph().evaluate(x)['authorized'])
        with self.assertRaises(ValueError):execute(x,t,'e1','s','h',{},PUB,KEY)
