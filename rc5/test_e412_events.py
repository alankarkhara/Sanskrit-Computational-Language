import unittest
from itertools import product
from rc5.e412_events import *
from rc5.e24_benchmark import KEY,PUB

def fixture():
    return dict(source='e1: give(actor=Rama;object=book;recipient=Sita).\ne2: read(actor=she;object=it) if {"completed":"e1"}.\ne3: archive(actor=@e2.actor;object=@e2.object) deadline=d if {"all":[{"completed":"e2"},{"not":{"fact":"revoked"}}]}.',entities=[dict(id='r',version='1',lemma='rama',name='Rama',kind='person',pronoun='he'),dict(id='s',version='1',lemma='sita',name='Sita',kind='person',pronoun='she'),dict(id='b',version='1',lemma='book',name='book',kind='object',pronoun='it')],predicates={'give':['actor','object','recipient'],'read':['actor','object'],'archive':['actor','object']},deadlines={'d':'2026-12-10T12:00:00-08:00'},facts={},receipts={},now='2026-12-09T12:00:00-08:00')

class Tests(unittest.TestCase):
 def test_refs(self):
    x=fixture();r=EventGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b,c=r['candidates'][0]['events'];self.assertEqual(b['roles'],{'actor':['s','1'],'object':['b','1']});self.assertEqual(c['roles'],b['roles']);self.assertEqual(b['guard'],{'completed':digest(a)})
    x['entities'].append(dict(x['entities'][-1],version='2'));r=EventGraph().evaluate(x);self.assertEqual(len(r['candidates']),2)
    for row in r['candidates']:self.assertEqual(len({tuple(e['roles']['object']) for e in row['events']}),1)
 def test_guards(self):
    x=fixture();g=EventGraph();ev=g.evaluate(x)['candidates'][0]['events']
    for p,c,f in product((True,False,None),repeat=3):
        x['receipts']={digest(ev[1]):{'completed':c},digest(ev[2]):{'permission':p}};x['facts']={'revoked':f};r=g.evaluate(x);z=r['candidates'][0]['reviews'][2];truth=False if c is False or f is True else True if c is True and f is False else None
        self.assertEqual(z['guard_truth'],truth);self.assertEqual(z['disposition'],'denied' if p is False else 'review_ready' if p is True and truth is True else 'hold');self.assertEqual(r,EventGraph().evaluate(x))
    self.assertEqual(g.counts['event_graph'],1)
 def test_long_and_generic(self):
    for n in (1,4,8,16,32):
        x=fixture();x['predicates']['inspect']=['actor','object'];x['source']='\n'.join(f'e{i}: inspect(actor=Rama;object=book). ' for i in range(n));r=EventGraph().evaluate(x);self.assertEqual(len(r['candidates'][0]['events']),n)
 def test_reject(self):
    for source in ('nonsense','e1: read(actor=Rama;object=book) if {"completed":"e2"}.','e1: read(actor=Rama;object=book).\ne1: read(actor=Rama;object=book).','e1: read(actor=Rama).','e1: read(actor=Rama;object=book) if {"any":[]}.'):
        x=fixture();x['source']=source;self.assertEqual(EventGraph().evaluate(x)['status'],'unsupported')
 def test_replay(self):
    x=fixture();rec=issue(x,'s','h',KEY)
    for mode in ('full','scl_recipe','json_recipe'):
        w=encode(rec,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),rec)
        with self.assertRaises(ValueError):receive(w,mode,x,'s','h2',PUB)
        y=deepcopy(x);y['entities'][-1]['version']='2'
        with self.assertRaises(ValueError):receive(w,mode,y,'s','h',PUB)
    bad=deepcopy(rec);bad['body']['review']['authorized']=True;bad['signature']=sign(KEY,bad['body'])
    with self.assertRaises(ValueError):receive(encode(bad,'scl_recipe'),'scl_recipe',x,'s','h',PUB)
 def test_request_and_any(self):
    x=fixture();x['source']=x['source'].replace('{"completed":"e1"}','{"any":[{"requested":"e1"},{"fact":"override"}]}');ev=EventGraph().evaluate(x)['candidates'][0]['events'];x['facts']={'override':False};x['receipts']={digest(ev[0]):{'requested':True,'completed':False},digest(ev[1]):{'permission':True}};r=EventGraph().evaluate(x);self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'review_ready');self.assertFalse(r['authorized'])

 def test_temporal_and_stale_receipts(self):
    x=fixture();ev=EventGraph().evaluate(x)['candidates'][0]['events']
    x['facts']={'revoked':False};x['receipts']={digest(e):{'permission':True,'completed':True} for e in ev}
    for now,expected in ((None,'hold'),('2026-12-10T12:00:00-08:00','review_ready'),('2026-12-10T12:00:01-08:00','hold')):
        x['now']=now;r=EventGraph().evaluate(x);self.assertEqual(r['candidates'][0]['reviews'][-1]['disposition'],expected)
    x['now']='2026-12-09T12:00:00-08:00';x['entities'][-1]['version']='2';r=EventGraph().evaluate(x)
    self.assertEqual([z['disposition'] for z in r['candidates'][0]['reviews']],['hold']*3)
 def test_bounds_and_duplicate_guard(self):
    x=fixture();x['source']='e1: read(actor=Rama;object=book) if {"fact":"x","fact":"y"}.';self.assertEqual(EventGraph().evaluate(x)['status'],'unsupported')
    x=fixture();x['source']='\n'.join(f'e{i}: read(actor=Rama;object=book).' for i in range(33));self.assertEqual(EventGraph().evaluate(x)['status'],'unsupported')
    x=fixture();x['entities'] += [dict(x['entities'][-1],version=str(i)) for i in range(2,6)]
    x['source']='\n'.join(f'e{i}: read(actor=Rama;object=book).' for i in range(4));r=EventGraph().evaluate(x);self.assertEqual(r['status'],'hold');self.assertEqual(r['reason'],'candidate budget');self.assertEqual(r['candidates'],[])
