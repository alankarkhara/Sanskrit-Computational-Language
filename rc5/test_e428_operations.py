import unittest,tempfile,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from unittest.mock import patch
from rc5 import e428_operations as m
from rc5.test_e420_productive import sample,KEY,PUB

def fixture(p):
    x=sample();x['lexicon']['verbs'] += [dict(root=r,predicate=q,stems={'active':{'present':s}},roles={'kartā':'prathamā','karma':'dvitīyā',**({'sampradāna':'caturthī'} if q=='send' else {})},nonfinite={}) for r,q,s in [('iṣ','send','preṣaya'),('mud','approve','anumodaya'),('labh','receive','labhaya'),('badal','modify','badalaya'),('parivart','transform','parivartaya')]]
    x['predicates'].update({q:sorted(roles) for q,roles in m.ROLES.items()})
    x['source']='e1: '+{'send':'śiṣyaḥ patram sītāyai preṣayati','receive':'sītā patram labhayati','read':'sītā patram paṭhati','approve':'sītā patram anumodayati','modify':'śiṣyaḥ patram badalayati','transform':'śiṣyaḥ patram parivartayati'}[p]+'.'
    r=m.ProductiveGraph().evaluate(x);assert r['status']=='single',r
    e=r['candidates'][0]['events'][0];x['receipts']={m.w.digest(e):{'permission':True}};return x
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.path=Path(t.name)/'db';self.id=uuid.uuid4().hex
        self.gen=m.initial([dict(id='letter',version='1',text='hello')],[[a,'1',p,'letter','1'] for a,p in [('student','send'),('student','modify'),('student','transform'),('s','receive'),('s','read'),('s','approve')]])
        self.sim=m.Simulator(self.path,self.id,self.gen)
    def permit(self,x,p):return m.issue(m.binding(x,p,self.sim.snapshot(),'s',self.id),uuid.uuid4().hex,self.id,KEY)
    def runop(self,op,p):
        x=fixture(op);a=self.permit(x,p);r=self.sim.execute(x,p,'s',a,PUB,KEY);self.assertTrue(self.sim.verify(x,p,'s',a,r,PUB,PUB));return r
    def test_lifecycle(self):
        d=self.runop('send',{})['body']['result']['delivery'];self.runop('receive',{'delivery':d});self.assertEqual(self.runop('read',{})['body']['result']['text'],'hello');self.runop('approve',{});self.runop('modify',{'text':'new'});self.runop('transform',{'operation':'uppercase'});s=self.sim.snapshot();self.assertEqual([o['text'] for o in s['objects']],['hello','new','HELLO']);self.assertTrue(s['deliveries'][0]['received']);self.assertEqual(len(s['approvals']),1)
    def test_duplicate_concurrent(self):
        x=fixture('send');a=self.permit(x,{})
        def go(_):
            try:self.sim.execute(x,{},'s',a,PUB,KEY);return True
            except ValueError:return False
        with ThreadPoolExecutor(8) as pool:self.assertEqual(sum(pool.map(go,range(16))),1)
        self.sim=m.Simulator(self.path,self.id,self.gen);self.assertEqual(len(self.sim.snapshot()['deliveries']),1)
        with self.assertRaises(ValueError):self.sim.execute(x,{},'s',a,PUB,KEY)
    def test_rollback(self):
        x=fixture('send');a=self.permit(x,{});s=self.sim.snapshot()
        with patch.object(m.w,'sign',side_effect=RuntimeError('fault')):
            with self.assertRaises(RuntimeError):self.sim.execute(x,{},'s',a,PUB,KEY)
        self.assertEqual(self.sim.snapshot(),s);self.assertIsNone(self.sim.lookup(a['body']['nonce']));self.sim.execute(x,{},'s',a,PUB,KEY)
    def test_stale(self):
        x=fixture('send');a=self.permit(x,{});self.runop('modify',{'text':'new'})
        with self.assertRaises(ValueError):self.sim.execute(x,{},'s',a,PUB,KEY)
    def test_tamper(self):
        x=fixture('read');a=self.permit(x,{});r=self.sim.execute(x,{},'s',a,PUB,KEY);r['body']['result']['text']='fake';r['signature']=m.w.sign(KEY,r['body']);self.assertFalse(self.sim.verify(x,{},'s',a,r,PUB,PUB))
    def test_missing_delivery(self):
        x=fixture('receive');p={'delivery':'missing'};a=self.permit(x,p);s=self.sim.snapshot()
        with self.assertRaises(ValueError):self.sim.execute(x,p,'s',a,PUB,KEY)
        self.assertEqual(self.sim.snapshot(),s);self.assertIsNone(self.sim.lookup(a['body']['nonce']))
    def test_acl(self):
        g=m.initial(self.gen['objects'],[]);sim=m.Simulator(self.path.parent/'noacl',self.id,g);x=fixture('read');a=m.issue(m.binding(x,{},sim.snapshot(),'s',self.id),uuid.uuid4().hex,self.id,KEY)
        with self.assertRaises(ValueError):sim.execute(x,{},'s',a,PUB,KEY)
    def test_payload_bound(self):
        x=fixture('modify');a=self.permit(x,{'text':'new'})
        with self.assertRaises(ValueError):self.sim.execute(x,{'text':'different'},'s',a,PUB,KEY)
