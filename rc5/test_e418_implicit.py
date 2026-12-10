import unittest
from itertools import product
from rc5.e418_implicit import *
from rc5.test_e416_discourse import example,group_fixture,KEY,PUB
from rc5.e417_unified import UnifiedGraph

def motion():
    x=example();x['source']+='\ne3: gacchati.';x['predicates']['go']=['actor'];return x

class Tests(unittest.TestCase):
    def test_implicit_motion(self):
        x=motion();r=ImplicitGraph().evaluate(x)
        self.assertEqual(r['status'],'ambiguous')
        self.assertEqual({tuple(c['events'][-1]['roles']['actor'][0]) for c in r['candidates']},{('r','1'),('s','1')})
        for c in r['candidates']:
            e=c['events'][-1];self.assertEqual(e['source'],'gacchati');self.assertTrue(e['grammar']['base']['roles']['kartā']['implicit'])
        x['metadata']={'e3':{'links':{'actor':'e2.actor'}}};self.assertEqual(ImplicitGraph().evaluate(x)['status'],'single')
    def test_number(self):
        for n,form,verb,expected in [(1,'rāmaḥ pustakam paṭhati','paṭhati',1),(3,'rāmau pustakam paṭhataḥ','paṭhataḥ',3),(4,'rāmāḥ pustakam paṭhanti','paṭhanti',5)]:
            x=group_fixture(n,form);x['source']+='\ne2: tat '+verb+'.';r=ImplicitGraph().evaluate(x);self.assertEqual(len(r['candidates']),expected)
            for c in r['candidates']:self.assertEqual(c['events'][0]['roles'],c['events'][1]['roles'])
    def test_missing(self):
        x=example();x['source']='e1: tat paṭhati.';self.assertEqual(ImplicitGraph().evaluate(x)['status'],'conflict')
        x=example();x['source']+='\ne3: paṭhati.';self.assertFalse(ImplicitGraph().evaluate(x)['candidates'])
        self.assertFalse(compile_implicit('tat paṭhāmi')['candidates'])
    def test_modifier(self):
        x=example();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: navā tat paṭhati.';r=ImplicitGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b=r['candidates'][0]['events'];self.assertEqual(b['roles']['actor'],a['roles']['recipient']);self.assertEqual(b['grammar']['modifiers'][0]['position'],0)
    def test_explicit(self):
        x=example();self.assertEqual(ImplicitGraph().evaluate(x)['candidates'],UnifiedGraph().evaluate(x)['candidates'])
    def test_signed(self):
        x=motion();q=plan(x);self.assertEqual(q['worst_case'],1)
        for opt in q['options']:
            rec=confirm_step(x,'s',[],opt['answer'],KEY);anchor=digest([rec]);r=resume(x,'s',[rec],anchor,PUB);self.assertEqual(r['status'],'confirmed_candidate');e=r['candidate']['events'][-1]
            for perm in (True,False,None):
                y=deepcopy(x);y['receipts']={digest(e):{'permission':perm}};z=resume(y,'s',[rec],anchor,PUB);self.assertEqual(z['candidate']['reviews'][-1]['disposition'],'review_ready' if perm is True else 'denied' if perm is False else 'hold');self.assertFalse(z['authorized'])
            self.assertEqual(resume(x,'s',[rec],'bad',PUB)['status'],'reask')
            y=deepcopy(x);y['entities'][0]['version']='2';self.assertEqual(resume(y,'s',[rec],anchor,PUB)['status'],'reask')
    def test_replay(self):
        x=motion();r=issue(x,'s','h',KEY)
        for mode in ('full','scl_recipe','json_recipe'):
            w=encode(r,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),r)
            bad=deepcopy(r);bad['body']['review']['authorized']=True;bad['signature']=sign(KEY,bad['body'])
            with self.assertRaises(ValueError):receive(encode(bad,mode),mode,x,'s','h',PUB)
            with self.assertRaises(ValueError):receive(w,mode,x,'s','bad',PUB)
    def test_temporal(self):
        x=motion();x['source']=x['source'].replace('e3: gacchati.','e3: yadā e2 sampanna tadā gacchati yāvat d.');x['metadata']={'e3':{'links':{'actor':'e2.actor'}}};g=ImplicitGraph();a,b,c=g.evaluate(x)['candidates'][0]['events']
        for p,v,n in product((True,False,None),(True,False,None),(None,'2026-12-09T12:00:00-08:00','2026-12-11T12:00:00-08:00')):
            x['receipts']={digest(b):{'completed':v},digest(c):{'permission':p}};x['now']=n;r=g.evaluate(x);self.assertEqual(r,ImplicitGraph().evaluate(x));self.assertEqual(r['candidates'][0]['reviews'][-1]['disposition'],'denied' if p is False else 'review_ready' if p is True and v is True and n=='2026-12-09T12:00:00-08:00' else 'hold')
        self.assertEqual(g.counts['implicit_discourse'],1)
