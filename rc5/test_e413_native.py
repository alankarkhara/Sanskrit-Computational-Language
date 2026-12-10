import unittest
from itertools import product, permutations
from copy import deepcopy
from rc5.e413_native import *
from rc5.test_e412_events import fixture as old_fixture
from rc5.e24_benchmark import KEY,PUB

def fixture():
    x=old_fixture();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: sītā pustakam paṭhati.'
    for a,l in zip(x['entities'],('rāma','sītā','pustaka')):a['lemma']=l
    x['metadata']={'e2':{'links':{'actor':'e1.recipient','object':'e1.object'},'deadline':'d','guard':{'completed':'e1'}}}
    return x

class Tests(unittest.TestCase):
 def test_roles_permutations(self):
    for words in permutations(('rāmaḥ','sītāyai','pustakam')):
        x=fixture();x['source']='e1: '+' '.join(words)+' dadāti.\ne2: sītā pustakam paṭhati.'
        r=NativeGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b=r['candidates'][0]['events'];self.assertEqual(a['roles'],{'actor':['r','1'],'recipient':['s','1'],'object':['b','1']});self.assertEqual(b['roles'],{'actor':['s','1'],'object':['b','1']});self.assertEqual(b['guard'],{'completed':digest(a)})
 def test_versions(self):
    x=fixture();x['entities'].append(dict(x['entities'][-1],version='2'));r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),2)
    for row in r['candidates']:self.assertEqual(row['events'][0]['roles']['object'],row['events'][1]['roles']['object'])
    x['metadata']['e2']['links']={};self.assertEqual(len(NativeGraph().evaluate(x)['candidates']),4)
 def test_dynamic(self):
    x=fixture();g=NativeGraph();a,b=g.evaluate(x)['candidates'][0]['events']
    for p,c,n in product((True,False,None),(True,False,None),(None,'2026-12-09T12:00:00-08:00','2026-12-11T12:00:00-08:00')):
        x['now']=n;x['receipts']={digest(a):{'completed':c},digest(b):{'permission':p}}
        r=g.evaluate(x);self.assertEqual(r,NativeGraph().evaluate(x));self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'denied' if p is False else 'review_ready' if p is True and c is True and n=='2026-12-09T12:00:00-08:00' else 'hold');self.assertFalse(r['authorized'])
    self.assertEqual(g.counts['native_graph'],1)
 def test_replay(self):
    x=fixture();rec=issue(x,'s','h',KEY)
    for mode in ('full','scl_recipe','json_recipe'):
        w=encode(rec,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),rec)
        with self.assertRaises(ValueError):receive(w,mode,x,'s','h2',PUB)
        y=deepcopy(x);y['entities'][-1]['version']='2'
        with self.assertRaises(ValueError):receive(w,mode,y,'s','h',PUB)
        bad=deepcopy(rec);bad['body']['review']['authorized']=True;bad['signature']=sign(KEY,bad['body'])
        with self.assertRaises(ValueError):receive(encode(bad,mode),mode,x,'s','h',PUB)
 def test_reject(self):
    x=fixture();x['metadata']['e2']['links']['actor']='e1.actor';self.assertEqual(NativeGraph().evaluate(x)['status'],'conflict')
    x=fixture();x['metadata']['e1']={'guard':{'completed':'e2'}};self.assertEqual(NativeGraph().evaluate(x)['status'],'unsupported')
    x=fixture();x['source']='e1: nonsense.';x['metadata']={};self.assertFalse(NativeGraph().evaluate(x)['candidates'])
 def test_modifiers(self):
    x=fixture();x['source']=x['source'].replace('sītā pustakam paṭhati','navā sītā navam pustakam paṭhati');r=NativeGraph().evaluate(x);self.assertEqual(r['status'],'single');self.assertEqual(len(r['candidates'][0]['events'][1]['grammar']['modifiers']),2)
 def test_budget(self):
    x=fixture();x['source']='\n'.join(f'e{i}: sītā pustakam paṭhati.' for i in range(9));x['metadata']={};x['entities'].append(dict(x['entities'][-1],version='2'));r=NativeGraph().evaluate(x);self.assertEqual(r['status'],'hold');self.assertEqual(r['candidates'],[])
