import unittest
from itertools import product,combinations
from copy import deepcopy
from rc5.e414_quantified import *
from rc5.test_e413_native import fixture
from rc5.e24_benchmark import KEY,PUB

def group_fixture(n=4,form='rāmau pustakam paṭhataḥ'):
    x=fixture();x['source']='e1: '+form+'.';x['metadata']={};x['entities'] += [dict(x['entities'][0],id='r'+str(i)) for i in range(2,n+1)];return x

class Tests(unittest.TestCase):
    def test_cardinality(self):
        for n in range(1,7):
            for form,counts in [('rāmaḥ pustakam paṭhati',[1]),('rāmau pustakam paṭhataḥ',[2]),('rāmāḥ pustakam paṭhanti',range(3,n+1))]:
                x=group_fixture(n,form);r=NativeGraph().evaluate(x);actual={tuple(tuple(m) for m in c['events'][0]['roles']['actor']) for c in r['candidates']}; refs=sorted([('r','1')]+[('r'+str(i),'1') for i in range(2,n+1)]);expected={g for k in counts for g in combinations(refs,k)};self.assertEqual(actual,expected)
    def test_versions(self):
        x=group_fixture(2);x['entities'].append(dict(x['entities'][0],version='2'));r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),2)
        for c in r['candidates']:self.assertEqual(len({v[0] for v in c['events'][0]['roles']['actor']}),2)
    def test_links(self):
        x=group_fixture(3);x['source']+='\ne2: rāmau pustakam paṭhataḥ.';x['metadata']={'e2':{'links':{'actor':'e1.actor'}}};r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),3)
        for c in r['candidates']:self.assertEqual(c['events'][0]['roles']['actor'],c['events'][1]['roles']['actor'])
        x['metadata']={};self.assertEqual(len(NativeGraph().evaluate(x)['candidates']),9)
    def test_quantifiers(self):
        for k,size in [('forall',2),('exists',2),('forall',3),('exists',3)]:
            x=group_fixture(size,'rāmau pustakam paṭhataḥ' if size==2 else 'rāmāḥ pustakam paṭhanti');x['metadata']={'e1':{'mode':'collective','guard':{k:{'role':'actor','fact':'ready'}}}};g=NativeGraph();e=g.evaluate(x)['candidates'][0]['events'][0];members=e['roles']['actor'];x['receipts']={digest(e):{'permission':True}}
            for vals in product((True,False,None),repeat=size):
                x['member_facts']={member_key('ready',m):v for m,v in zip(members,vals) if v is not None};r=g.evaluate(x);z=r['candidates'][0]['reviews'][0];possible={ (all if k=='forall' else any)(v) for v in product(*[(False,True) if a is None else (a,) for a in vals])};expected=next(iter(possible)) if len(possible)==1 else None;self.assertIs(z['guard_truth'],expected);self.assertEqual(z['disposition'],'review_ready' if expected is True else 'hold');self.assertEqual(r,NativeGraph().evaluate(x))
            self.assertEqual(g.counts['native_graph'],1)
    def test_modes(self):
        for mode in (None,'collective','distributive'):
            x=group_fixture(2);x['metadata']={'e1':{'mode':mode}};e=NativeGraph().evaluate(x)['candidates'][0]['events'][0];x['receipts']={digest(e):{'permission':True}};r=NativeGraph().evaluate(x);self.assertEqual(r['candidates'][0]['reviews'][0]['disposition'],'hold' if mode is None else 'review_ready');self.assertFalse(r['authorized'])
        x=group_fixture(2,'rāmau pustake paṭhataḥ');x['entities'].append(dict(x['entities'][2],id='b2'));x['metadata']={'e1':{'mode':'distributive'}};e=NativeGraph().evaluate(x)['candidates'][0]['events'][0];x['receipts']={digest(e):{'permission':True}};self.assertIn('distribution_pairing_unknown',NativeGraph().evaluate(x)['candidates'][0]['reviews'][0]['blockers'])
    def test_negated_nested(self):
        x=group_fixture(2);x['metadata']={'e1':{'mode':'collective','guard':{'all':[{'fact':'ok'},{'not':{'exists':{'role':'actor','fact':'revoked'}}}]}}};x['facts']={'ok':True};e=NativeGraph().evaluate(x)['candidates'][0]['events'][0];x['receipts']={digest(e):{'permission':True}}
        self.assertIsNone(NativeGraph().evaluate(x)['candidates'][0]['reviews'][0]['guard_truth']);x['member_facts']={member_key('revoked',m):False for m in e['roles']['actor']};self.assertIs(NativeGraph().evaluate(x)['candidates'][0]['reviews'][0]['guard_truth'],True)
    def test_replay(self):
        x=group_fixture(2);rec=issue(x,'s','h',KEY)
        for mode in ('full','scl_recipe','json_recipe'):
            w=encode(rec,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),rec)
            y=deepcopy(x);y['entities'][0]['version']='2'
            with self.assertRaises(ValueError):receive(w,mode,y,'s','h',PUB)
            bad=deepcopy(rec);bad['body']['review']['authorized']=True;bad['signature']=sign(KEY,bad['body'])
            with self.assertRaises(ValueError):receive(encode(bad,mode),mode,x,'s','h',PUB)
    def test_budget(self):
        x=group_fixture(10,'rāmāḥ pustakam paṭhanti');self.assertEqual(NativeGraph().evaluate(x)['status'],'hold')
