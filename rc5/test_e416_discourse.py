import unittest
from copy import deepcopy
from itertools import product, permutations
from rc5.e416_discourse import *
from rc5.test_e414_quantified import fixture,group_fixture,KEY,PUB
from rc5.e414_quantified import member_key
from rc5.e415_connectives import NativeGraph as Previous

def example():
    x=fixture();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: sā tat paṭhati.';x['metadata']={};return x

class Tests(unittest.TestCase):
 def test_singular(self):
    for words in permutations(('rāmaḥ','sītāyai','pustakam')):
        x=example();x['source']='e1: '+' '.join(words)+' dadāti.\ne2: sā tat paṭhati.\ne3: sā tat paṭhati.';r=NativeGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b,c=r['candidates'][0]['events'];self.assertEqual(b['roles'],{'actor':a['roles']['recipient'],'object':a['roles']['object']});self.assertEqual(c['roles'],b['roles'])
 def test_versions(self):
    x=example();x['entities'].append(dict(x['entities'][2],version='2'));r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),2)
    for row in r['candidates']:self.assertEqual(row['events'][0]['roles']['object'],row['events'][1]['roles']['object'])
 def test_groups(self):
    for n,form,pron,expected in [(3,'rāmau pustakam paṭhataḥ','tau tat paṭhataḥ',3),(4,'rāmāḥ pustakam paṭhanti','te tat paṭhanti',5)]:
        x=group_fixture(n,form);x['source']+='\ne2: '+pron+'.';r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),expected)
        for c in r['candidates']:self.assertEqual(c['events'][0]['roles'],c['events'][1]['roles'])
 def test_ambiguity_and_links(self):
    x=example();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: rāmaḥ pustakam paṭhati.\ne3: saḥ tat paṭhati.';x['entities'].append(dict(x['entities'][0],id='r2'));r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),6)
    x['metadata']={'e3':{'links':{'actor':'e1.actor'}}};self.assertEqual(len(NativeGraph().evaluate(x)['candidates']),4)
    x['metadata']={'e3':{'links':{'actor':'e1.recipient'}}};self.assertEqual(NativeGraph().evaluate(x)['status'],'conflict')
 def test_no_antecedent(self):
    x=example();x['source']='e1: sā tat paṭhati.';self.assertEqual(NativeGraph().evaluate(x)['status'],'conflict')
    x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: sā tat navam paṭhati.';self.assertEqual(NativeGraph().evaluate(x)['status'],'unsupported')
 def test_quantified_temporal(self):
    x=group_fixture(2);x['source']+='\ne2: yadi (e1 sampanna ca sarve kartā ready) tarhi tau tat paṭhataḥ yāvat d.';x['metadata']={'e2':{'mode':'collective'}};g=NativeGraph();a,b=g.evaluate(x)['candidates'][0]['events'];self.assertEqual(a['roles'],b['roles'])
    for c,p,v,w in product((True,False,None),repeat=4):
        x['receipts']={digest(a):{'completed':c},digest(b):{'permission':p}};x['member_facts']={member_key('ready',m):z for m,z in zip(b['roles']['actor'],(v,w))};x['now']='2026-12-09T12:00:00-08:00';r=g.evaluate(x);expect=False if False in (c,v,w) else True if all(z is True for z in (c,v,w)) else None;self.assertIs(r['candidates'][0]['reviews'][1]['guard_truth'],expect);self.assertEqual(r,NativeGraph().evaluate(x))
    self.assertEqual(g.counts['discourse_graph'],1)
 def test_confirm(self):
    x=example();x['entities'].append(dict(x['entities'][2],version='2'));q=question(x);choice=q['choices'][0]['choice'];a=confirm(x,'s',choice,KEY);anchor=digest(a);row=resume(x,'s',a,anchor,PUB);self.assertEqual(row['status'],'confirmed_review');e=row['candidate']['events'][-1]
    for p in (True,False,None):
        x['receipts']={digest(e):{'permission':p}};r=resume(x,'s',a,anchor,PUB);self.assertEqual(r['status'],'confirmed_review');self.assertEqual(r['candidate']['reviews'][-1]['disposition'],'review_ready' if p is True else 'denied' if p is False else 'hold')
    self.assertEqual(resume(x,'s',a,'bad',PUB)['status'],'reask');x['entities'][-1]['version']='3';self.assertEqual(resume(x,'s',a,anchor,PUB)['status'],'reask')
 def test_replay(self):
    x=example();rec=issue(x,'s','h',KEY)
    for mode in ('full','scl_recipe','json_recipe'):
        wire=encode(rec,mode);self.assertEqual(receive(wire,mode,x,'s','h',PUB),rec)
        y=deepcopy(x);y['source']=y['source'].replace('sā','saḥ');
        with self.assertRaises(ValueError):receive(wire,mode,y,'s','h',PUB)
        b=deepcopy(rec);b['body']['review']['authorized']=True;b['signature']=sign(KEY,b['body'])
        with self.assertRaises(ValueError):receive(encode(b,mode),mode,x,'s','h',PUB)
    self.assertEqual(encode(rec,'scl_recipe'),encode(rec,'json_recipe'))
 def test_previous(self):
    x=fixture();self.assertEqual(NativeGraph().evaluate(x)['candidates'],Previous().evaluate(x)['candidates'])
