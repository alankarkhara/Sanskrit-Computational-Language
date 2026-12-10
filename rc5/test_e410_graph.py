import unittest
from copy import deepcopy
from itertools import product
from rc5.e410_graph import *
from rc5.test_e46_certificate import fixture
from rc5.e24_benchmark import KEY,PUB

S='navau navau navau devau, rāmau pustakam paṭhataḥ'
class GraphTests(unittest.TestCase):
 def test_complete_product(self):
  x=fixture(source=S,scopes=['read','share'],triggers=['after_success','after_request'])
  r=Graph().evaluate(x)
  self.assertEqual(len(r['candidates']),32)
  got={(tuple(m['target'] for m in a['grammar']['modifiers']),a['scope'],a['trigger']) for a in r['candidates']}
  self.assertEqual(got,set(product(product(('address','role:kartā'),repeat=3),x['scopes'],x['triggers'])))
  self.assertEqual(len(Graph().evaluate(dict(x,scope_required='read'))['candidates']),16)
  self.assertEqual(Graph().evaluate(dict(x,object_required=['other','1']))['status'],'conflict')
 def test_cache_and_evidence(self):
  graph=Graph();x=fixture(source=S);initial=graph.evaluate(x)
  for p,c,a in product((None,False,True),repeat=3):
   y=deepcopy(x);y.update(permission=p,completed=c);y['objects'][0]['approved']=a
   z=graph.evaluate(y);self.assertEqual(z,Graph().evaluate(y));self.assertEqual([semantic(r) for r in z['candidates']],[semantic(r) for r in initial['candidates']]);self.assertTrue(all(r['disposition']==('denied' if p is False else 'review_ready' if p is c is a is True else 'hold') for r in z['candidates']))
  self.assertEqual(graph.counts['grammar'],1);self.assertEqual(graph.counts['join'],1);self.assertEqual(graph.counts['subordinate'],1)
  y=deepcopy(x);y['objects'][0]['version']='2';graph.evaluate(y);self.assertEqual(graph.counts['grammar'],1);self.assertEqual(graph.counts['join'],2)
  graph.evaluate(dict(y,source='rāmaḥ pustakam paṭhati'));self.assertEqual(graph.counts['grammar'],2)
 def history(self,x,targets):
  h=[]
  for target in targets:
   r=review(x,'s','h',h,digest(h),PUB);self.assertIsNotNone(r['question']);h.append(answer(x,'s','h',h,digest(h),PUB,KEY,target))
  return h
 def test_all_dialogues(self):
  x=fixture(source=S)
  for targets in product(('address','role:kartā'),repeat=3):
   h=[]
   for i,target in enumerate(targets):
    r=review(x,'s','h',h,digest(h),PUB);self.assertEqual(len(r['candidates']),8//2**i);self.assertEqual(r['question']['worst_cost'],3-i);self.assertEqual(r['question']['field'],'modifier:'+str(i));h.append(answer(x,'s','h',h,digest(h),PUB,KEY,target))
   for p,c,a in product((None,False,True),repeat=3):
    y=deepcopy(x);y.update(permission=p,completed=c);y['objects'][0]['approved']=a
    r=review(y,'s','new',h,digest(h),PUB);self.assertEqual(r['status'],'single');self.assertEqual(tuple(m['target'] for m in r['candidates'][0]['grammar']['modifiers']),targets);self.assertEqual(r['candidates'][0]['disposition'],'denied' if p is False else 'review_ready' if p is c is a is True else 'hold');self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
 def test_workflow_and_modifier(self):
  x=fixture(source='navau devau, rāmau pustakam paṭhataḥ',scopes=['share','read']);r=review(x,'s','h',[],digest([]),PUB);self.assertEqual(len(r['candidates']),4);self.assertEqual(r['question']['worst_cost'],2)
  h=self.history(x,['address','read']);self.assertEqual(review(x,'s','h',h,digest(h),PUB)['candidates'][0]['scope'],'read')
 def test_reject(self):
  x=fixture(source=S);h=self.history(x,['address','role:kartā','address']);anchor=digest(h)
  for y in [dict(x,source='navau devau, rāmau pustakam paṭhataḥ'),dict(x,scopes=['share']),dict(x,deadlines=[None]),dict(x,objects=[dict(x['objects'][0],version='2')])]:
   with self.assertRaises(ValueError):review(y,'s','h2',h,anchor,PUB)
  for bad in [h[:-1],list(reversed(h))]:
   with self.assertRaises(ValueError):review(x,'s','h',bad,anchor,PUB)
   if len(bad)==len(h):
    with self.assertRaises(ValueError):review(x,'s','h',bad,digest(bad),PUB)
  for k,v in [('choice','invalid'),('authorized',True),('question','wrong'),('prefix','wrong'),('session','other')]:
   bad=deepcopy(h);bad[0]['body'][k]=v
   for resign in (False,True):
    if resign:bad[0]['signature']=sign(KEY,bad[0]['body'])
    with self.assertRaises(ValueError):review(x,'s','h',bad,digest(bad),PUB)
 def test_transport(self):
  x=fixture(source=S);h=self.history(x,['address']);anchor=digest(h);rec=issue(x,'s','h',h,anchor,PUB,KEY)
  for m in ('full','scl_recipe','json_recipe'):
   w=encode(rec,m);self.assertEqual(receive(w,m,x,'s','h',h,anchor,PUB),rec)
   for y,head in [(dict(x,permission=False),'h'),(x,'new')]:
    with self.assertRaises(ValueError):receive(w,m,y,'s',head,h,anchor,PUB)
  self.assertEqual(encode(rec,'scl_recipe'),encode(rec,'json_recipe'))
 def test_subordinate_and_invalid(self):
  r=Graph().evaluate(fixture(source='rāmaḥ pustakam paṭhitum gacchati'));self.assertEqual(r['subordinate']['report']['readings'][0]['relation']['kind'],'purpose_in_text');self.assertFalse(r['subordinate']['report']['event_truth_verified']);self.assertFalse(r['authorized'])
  for y in [fixture(permission=1),fixture(now='2026-12-08'),fixture(objects=[]),fixture(extra=True)]:
   with self.assertRaises(ValueError):Graph().evaluate(y)
