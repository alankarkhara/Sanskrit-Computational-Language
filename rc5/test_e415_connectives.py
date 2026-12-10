import unittest
from itertools import product
from copy import deepcopy
from rc5.e415_connectives import *
from rc5.e414_quantified import member_key,NativeGraph as Old
from rc5.test_e414_quantified import group_fixture,fixture,KEY,PUB

class Tests(unittest.TestCase):
 def test_lowering(self):
    for q,k in [('sarve','forall'),('kaścit','exists')]:
        x=group_fixture(3,'rāmāḥ pustakam paṭhanti');x['source']=f'e1: yadi {q} kartā ready tarhi rāmāḥ pustakam paṭhanti.';x['metadata']={'e1':{'mode':'collective'}}
        y=deepcopy(x);y['source']='e1: rāmāḥ pustakam paṭhanti.';y['metadata']['e1']['guard']={k:{'role':'actor','fact':'ready'}}
        g=NativeGraph();e=g.evaluate(x)['candidates'][0]['events'][0];x['receipts']={digest(e):{'permission':True}};y['receipts']=x['receipts']
        for vals in product((True,False,None),repeat=3):
            x['member_facts']={member_key('ready',m):v for m,v in zip(e['roles']['actor'],vals)};y['member_facts']=x['member_facts'];r=g.evaluate(x)
            possible={(all if k=='forall' else any)(v) for v in product(*[(True,False) if a is None else (a,) for a in vals])};truth=next(iter(possible)) if len(possible)==1 else None
            self.assertIs(r['candidates'][0]['reviews'][0]['guard_truth'],truth);self.assertEqual(r['candidates'],Old().evaluate(y)['candidates']);self.assertEqual(r,NativeGraph().evaluate(x))
        self.assertEqual(g.counts['connective_graph'],1)
 def test_temporal(self):
    for word,receipt in [('sampanna','completed'),('prārthita','requested')]:
        x=fixture();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: yadā e1 '+word+' tadā sītā pustakam paṭhati yāvat d.';x['metadata']['e2'].pop('guard');x['metadata']['e2'].pop('deadline');g=NativeGraph();a,b=g.evaluate(x)['candidates'][0]['events'];self.assertEqual(b['guard'],{receipt:digest(a)})
        for p,c,n in product((True,False,None),(True,False,None),(None,'2026-12-09T12:00:00-08:00','2026-12-11T12:00:00-08:00')):
            x['now']=n;x['receipts']={digest(a):{receipt:c},digest(b):{'permission':p}};r=g.evaluate(x);self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'denied' if p is False else 'review_ready' if p is True and c is True and n=='2026-12-09T12:00:00-08:00' else 'hold');self.assertEqual(r,NativeGraph().evaluate(x))
        self.assertEqual(g.counts['connective_graph'],1)
 def test_nested(self):
    x=group_fixture(2);x['metadata']={'e1':{'mode':'collective'}};x['source']='e1: yadi (ok ca na kaścit kartā revoked) tarhi rāmau pustakam paṭhataḥ.';x['facts']={'ok':True};e=NativeGraph().evaluate(x)['candidates'][0]['events'][0];x['receipts']={digest(e):{'permission':True}}
    self.assertIsNone(NativeGraph().evaluate(x)['candidates'][0]['reviews'][0]['guard_truth']);x['member_facts']={member_key('revoked',m):False for m in e['roles']['actor']};self.assertIs(NativeGraph().evaluate(x)['candidates'][0]['reviews'][0]['guard_truth'],True)
 def test_rejections(self):
    for source in ['e1: yadi ready rāmau pustakam paṭhataḥ.','e1: yadā e2 sampanna tadā rāmau pustakam paṭhataḥ.','e1: yadi (a ca b vā c) tarhi rāmau pustakam paṭhataḥ.','e1: yadi sarve karaṇa ready tarhi rāmau pustakam paṭhataḥ.','e1: rāmau pustakam paṭhataḥ yāvat missing.']:
        x=group_fixture(2);x['source']=source;self.assertIn(NativeGraph().evaluate(x)['status'],('unsupported','hold'))
    x=group_fixture(2);x['source']='e1: yadi ready tarhi rāmau pustakam paṭhataḥ.';x['metadata']={'e1':{'guard':{'fact':'other'}}};self.assertEqual(NativeGraph().evaluate(x)['status'],'unsupported')
 def test_plural_not_universal(self):
    x=group_fixture(4,'rāmāḥ pustakam paṭhanti');x['source']='e1: yadi sarve kartā ready tarhi rāmāḥ pustakam paṭhanti.';r=NativeGraph().evaluate(x);self.assertEqual(len(r['candidates']),5)
    for c in r['candidates']:
        e=c['events'][0];self.assertEqual(e['guard']['forall']['members'],e['roles']['actor'])
 def test_replay(self):
    x=group_fixture(2);x['source']='e1: yadi sarve kartā ready tarhi rāmau pustakam paṭhataḥ.';rec=issue(x,'s','h',KEY)
    for mode in ('full','scl_recipe','json_recipe'):
        w=encode(rec,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),rec)
        y=deepcopy(x);y['source']=y['source'].replace('sarve','kaścit')
        with self.assertRaises(ValueError):receive(w,mode,y,'s','h',PUB)
        bad=deepcopy(rec);bad['body']['review']['authorized']=True;bad['signature']=sign(KEY,bad['body'])
        with self.assertRaises(ValueError):receive(encode(bad,mode),mode,x,'s','h',PUB)
