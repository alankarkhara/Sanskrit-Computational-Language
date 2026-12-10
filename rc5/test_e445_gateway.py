import unittest,tempfile,uuid,copy
from pathlib import Path
from rc5 import e445_gateway as g
from rc5.test_e421_compute import fixture,KEY,PUB
from rc5.test_e428_operations import fixture as opfixture
from rc5.e427_authority import Ledger,issue
from rc5.e434_integrated import Integrated,op
from rc5.e426_control import value
class Tests(unittest.TestCase):
    def packet(self,x,s):
        x=copy.deepcopy(x);x.pop('source');x['deadlines']={};return dict(language='english',source=s,context=x)
    def test_math(self):
        p=self.packet(fixture(),'Have Student calculate Computation task: divide 7 and 5.')
        with tempfile.TemporaryDirectory() as d:
            l=Ledger(Path(d)/'m.db',('a'*32));auth=lambda b:issue(b,uuid.uuid4().hex,('a'*32),KEY)
            self.assertTrue(g.prepare(p)['ready']);r=g.execute(p,'s','h',l,auth,PUB,KEY,KEY)
            self.assertEqual(value(r['body']['records']['e1']),{'numerator':7,'denominator':5});self.assertTrue(g.verify(r,p,'s','h',l,PUB,PUB,PUB));self.assertFalse(g.verify(r,p,'s','other',l,PUB,PUB,PUB))
            q=copy.deepcopy(p);q['source']=q['source'].replace('7','8');self.assertFalse(g.verify(r,q,'s','h',l,PUB,PUB,PUB))
    def test_no_permission(self):
        p=self.packet(fixture(),'Have Student calculate Computation task: add 1 and 2.');p['context']['receipts']={}
        self.assertFalse(g.prepare(p)['ready']);self.assertRaises(ValueError,g.executable,p,'s','h')
    def test_read(self):
        p=self.packet(opfixture('read'),'Have Sita read Letter now.')
        with tempfile.TemporaryDirectory() as d:
            l=Integrated(Path(d)/'o.db',('b'*32),op.initial([dict(id='letter',version='1',text='hello')],[['s','1','read','letter','1']]))
            auth=lambda b:op.issue(b,uuid.uuid4().hex,('b'*32),KEY)
            r=g.execute(p,'s','h',l,auth,PUB,KEY,KEY,now=1);self.assertEqual(r['body']['history'][0]['receipt']['body']['result']['text'],'hello');self.assertTrue(g.verify(r,p,'s','h',l,PUB,PUB,PUB,checkpoint=l.checkpoint(),now=1));self.assertFalse(g.verify(r,p,'s','other',l,PUB,PUB,PUB,checkpoint=l.checkpoint(),now=1));self.assertRaises(ValueError,g.execute,p,'s','h',l,auth,PUB,KEY,KEY,now=1)
    def test_large_tree(self):
        rows=[dict(a=i//8,b=i%8) for i in range(64)];q=g.clarify(rows,['a','b']);self.assertEqual(q['strategy'],'balanced_partition');self.assertEqual(sum(len(o['candidates']) for o in q['options']),64);self.assertEqual(max(len(o['candidates']) for o in q['options']),8);self.assertEqual(g.clarify(rows,['a'])['status'],'hold')
    def test_unsupported_not_executed(self):
        p=self.packet(opfixture('read'),'Have Sita send Letter to Rama now.');self.assertEqual(g.prepare(p)['route'],'communication');self.assertRaises(ValueError,g.executable,p,'s','h')
    def test_native_branch_workflow(self):
        from rc5.test_e426_control import fixture as branch
        for flag,want in [(True,13),(False,11)]:
            x=branch(flag);s=x.pop('source');p=dict(language='native',source=s,context=x)
            with tempfile.TemporaryDirectory() as d:
                lid='c'*32;l=Ledger(Path(d)/'branch.db',lid);auth=lambda b:issue(b,uuid.uuid4().hex,lid,KEY)
                self.assertTrue(g.prepare(p)['ready']);r=g.execute(p,'s','h',l,auth,PUB,KEY,KEY)
                self.assertEqual(value(r['body']['records']['e4']),want);self.assertEqual(r['body']['records']['e3' if flag else 'e2'],{'status':'skipped'});self.assertTrue(g.verify(r,p,'s','h',l,PUB,PUB,PUB))
    def test_signed_large_native_dialogue(self):
        from rc5.test_integrated import context,CP,CK
        from rc5 import integrated as i
        x=context();a=x['entities'][0];b=x['entities'][2]
        for n in range(2,6):x['entities'].append(dict(a,version=str(n)))
        for n in range(2,5):x['entities'].append(dict(b,version=str(n)))
        p=dict(source='Have Rama read book at 2027-01-02T10:00:00Z.',language='english',context=x)
        r=i.evaluate(p);self.assertEqual(len(r['candidates']),20,r.get('reason'))
        h=[];q=i.resume(p,'s',h,i.digest(h),CP);self.assertEqual(q['strategy'],'balanced_partition')
        while q['status']=='question':
            h.append(i.confirm(p,'s',h,i.digest(h),CP,q['options'][0]['answer'],CK));q=i.resume(p,'s',h,i.digest(h),CP)
        self.assertEqual(q['status'],'unique_candidate');self.assertEqual(len(h),2);self.assertFalse(q['authorized'])
    def test_english_dependent_math(self):
        from rc5.test_e423_workflow import case
        p=self.packet(case(['(add 2 3)','(multiply @e1 4)']),'Have Student calculate Computation task: add 2 and 3. Then have Student calculate Computation task: multiply result of step 1 and 4.')
        with tempfile.TemporaryDirectory() as d:
            lid='d'*32;l=Ledger(Path(d)/'m.db',lid);auth=lambda b:issue(b,uuid.uuid4().hex,lid,KEY)
            self.assertTrue(g.prepare(p)['ready'],g.prepare(p).get('reason'));r=g.execute(p,'s','h',l,auth,PUB,KEY,KEY);self.assertEqual(value(r['body']['records']['e2']),20);self.assertTrue(g.verify(r,p,'s','h',l,PUB,PUB,PUB))
        q=copy.deepcopy(p);q['source']=q['source'].replace('result of step 1','7');self.assertEqual(g.prepare(q)['route'],'hold')
    def test_explicit_delivery_workflow(self):
        from rc5.e420_productive import ProductiveGraph
        from rc5.e46_certificate import digest
        x=opfixture('send');x['source']='e1: śiṣyaḥ patram sītāyai preṣayati.\ne2: sītā patram labhayati.\ne3: sītā patram paṭhati.'
        x['receipts']={digest(e):{'permission':True} for e in ProductiveGraph().evaluate(x)['candidates'][0]['events']}
        p=self.packet(x,'Have Student deliver Letter to Sita now. Then have Sita receive Letter from step 1 now. Then have Sita read Letter now.')
        with tempfile.TemporaryDirectory() as d:
            lid='e'*32;l=Integrated(Path(d)/'o.db',lid,op.initial([dict(id='letter',version='1',text='hello')],[['student','1','send','letter','1'],['s','1','receive','letter','1'],['s','1','read','letter','1']]));auth=lambda b:op.issue(b,uuid.uuid4().hex,lid,KEY)
            self.assertTrue(g.prepare(p)['ready'],g.prepare(p).get('reason'));r=g.execute(p,'s','h',l,auth,PUB,KEY,KEY,now=1);self.assertEqual(r['body']['history'][2]['receipt']['body']['result']['text'],'hello');self.assertTrue(g.verify(r,p,'s','h',l,PUB,PUB,PUB,checkpoint=l.checkpoint(),now=1))
            q=copy.deepcopy(p);q['source']=q['source'].replace('from step 1','from step 2');self.assertEqual(g.prepare(q)['route'],'hold')
    def test_no_silent_context_loss(self):
        p=self.packet(fixture(),'Have Student calculate Computation task: add 1 and 2.');p['context']['deadlines']={'d':'2026-11-01T00:00:00Z'};self.assertEqual(g.prepare(p)['route'],'hold');self.assertRaises(ValueError,g.executable,p,'s','h')
