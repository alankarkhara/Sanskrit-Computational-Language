import unittest
from itertools import product
from rc5.e411_paragraph import *
from rc5.e24_benchmark import KEY,PUB

def fixture(first='Rāma gives book to Sītā',second='She reads it after successful delivery',scope='both actions',amb=False):
    entities=[dict(id='r',version='1',lemma='rāma',name='Rāma',kind='person',pronoun='she' if amb else 'he'),dict(id='s',version='1',lemma='sītā',name='Sītā',kind='person',pronoun='she'),dict(id='b',version='1',lemma='pustaka',name='book',kind='object',pronoun='it')]
    return dict(source=f'{first}. {second}. The deadline applies to {scope}.',entities=entities,deadline='2026-12-10T12:00:00-08:00',now='2026-12-09T12:00:00-08:00',evidence={})

class ParagraphTests(unittest.TestCase):
 def test_sources(self):
  for first in ('Rāma gives book to Sītā','rāmaḥ sītāyai pustakam dadāti'):
   for second in ('She reads it after successful delivery','She reads it after receiving approval','She reads it after the giving request','She reads it'):
    for scope in ('both actions','giving only','reading only'):
     x=fixture(first,second,scope);r=ParagraphGraph().evaluate(x);self.assertEqual(r['status'],'single');g,d=r['candidates'][0]['semantic']['events'];self.assertEqual((g['actor'],g['recipient'],d['actor'],d['object']),(['r','1'],['s','1'],['s','1'],['b','1']));self.assertEqual(g['deadline'],x['deadline'] if scope!='reading only' else None);self.assertEqual(d['deadline'],x['deadline'] if scope!='giving only' else None);self.assertFalse(r['authorized'])
 def test_evidence(self):
  for scope in ('both actions','giving only','reading only'):
   for p,c,a,late in product((None,False,True),(None,False,True),(None,False,True),(False,True)):
    x=fixture(second='She reads it after successful delivery',scope=scope);g=ParagraphGraph();base=g.evaluate(x);ev=base['candidates'][0]['semantic']['events'];x['evidence']={digest(ev[0]):dict(permission=True,approval=None,completed=c),digest(ev[1]):dict(permission=p,approval=a,completed=None)};x['now']='2026-12-11T12:00:00-08:00' if late else x['now'];r=g.evaluate(x);self.assertEqual(r,ParagraphGraph().evaluate(x));self.assertEqual(g.counts['paragraph'],1);self.assertEqual(r['candidates'][0]['semantic'],base['candidates'][0]['semantic']);rr=r['candidates'][0]['reviews'][1];self.assertEqual(rr['disposition'],'denied' if p is False else 'review_ready' if p is c is True and (not late or scope=='giving only') else 'hold')
 def test_approval_and_request(self):
  for dep in ('approval','request'):
   x=fixture(second='She reads it after receiving approval' if dep=='approval' else 'She reads it after the giving request');ev=ParagraphGraph().evaluate(x)['candidates'][0]['semantic']['events'];x['evidence']={digest(ev[1]):dict(permission=True,approval=True,completed=None)};r=ParagraphGraph().evaluate(x)['candidates'][0]['reviews'][1];self.assertEqual(r['disposition'],'review_ready' if dep=='approval' else 'hold')
 def test_dialogue(self):
  x=fixture(amb=True);h=[];r=review(x,'s','0',h,digest(h),PUB);self.assertEqual(len(r['candidates']),2);self.assertEqual(r['question']['field'],'1:actor')
  for choice in (['r','1'],['s','1']):
   h=[answer(x,'s','0',[],digest([]),PUB,KEY,choice)];r=review(x,'s','1',h,digest(h),PUB);self.assertEqual(r['candidates'][0]['semantic']['events'][1]['actor'],choice)
   for p in (None,False,True):
    y=deepcopy(x);ev=r['candidates'][0]['semantic']['events'];y['evidence']={digest(ev[1]):dict(permission=p,approval=None,completed=None)};rec=issue(y,'s','2',h,digest(h),PUB,KEY)
    for mode in ('full','scl_recipe','json_recipe'):
     wire=encode(rec,mode);self.assertEqual(receive(wire,mode,y,'s','2',h,digest(h),PUB),rec)
     with self.assertRaises(ValueError):receive(wire,mode,y,'s','3',h,digest(h),PUB)
    y['entities'][2]['version']='2'
    with self.assertRaises(ValueError):review(y,'s','2',h,digest(h),PUB)
   bad=deepcopy(h);bad[0]['body']['authorized']=True;bad[0]['signature']=sign(KEY,bad[0]['body'])
   with self.assertRaises(ValueError):review(x,'s','2',bad,digest(bad),PUB)
 def test_unsupported(self):
  for source in ('random prose','Rāma gives book to Sītā. She reads it. Deadline perhaps tomorrow.','Rāma gives book to Sītā. She reads it. There is no deadline.'):
   x=fixture();x['source']=source;self.assertIn(ParagraphGraph().evaluate(x)['status'],('unsupported','hold'))
  x=fixture();x['deadline']='2026-12-10';
  with self.assertRaises(ValueError):ParagraphGraph().evaluate(x)
  x=fixture();x['entities'][1]['pronoun']='he';self.assertEqual(ParagraphGraph().evaluate(x)['status'],'conflict')
 def test_version_evidence_not_reused(self):
  x=fixture();ev=ParagraphGraph().evaluate(x)['candidates'][0]['semantic']['events'];x['evidence']={digest(z):dict(permission=True,approval=True,completed=True) for z in ev};self.assertEqual(ParagraphGraph().evaluate(x)['candidates'][0]['reviews'][1]['disposition'],'review_ready');x['entities'][2]['version']='2';self.assertEqual(ParagraphGraph().evaluate(x)['candidates'][0]['reviews'][1]['disposition'],'hold')
 def test_exact_example_and_multiple_versions(self):
  x=fixture(first='Rāma gives a book to Sītā',second='She reads it after receiving approval');self.assertEqual(ParagraphGraph().evaluate(x)['status'],'single')
  x['entities'].append(dict(x['entities'][2],version='2'));r=ParagraphGraph().evaluate(x);self.assertEqual(r['status'],'ambiguous');self.assertEqual(len(r['candidates']),2)
  for z in r['candidates']:
   a,b=z['semantic']['events'];self.assertEqual(a['object'],b['object'])
  q=question(r['candidates'],x['source']);self.assertEqual(q['field'],'0:object')
 def test_no_deadline_and_grammar_cache(self):
  x=fixture(first='rāmaḥ sītāyai pustakam dadāti');x['source']=x['source'].replace('The deadline applies to both actions','There is no deadline');x['deadline']=None;g=ParagraphGraph();r=g.evaluate(x);self.assertEqual(r['status'],'single');self.assertTrue(all(z['deadline'] is None for z in r['candidates'][0]['semantic']['events']));x['entities'][2]['version']='2';self.assertEqual(g.evaluate(x),ParagraphGraph().evaluate(x));self.assertEqual(g.counts['grammar'],1);self.assertEqual(g.counts['paragraph'],2)
