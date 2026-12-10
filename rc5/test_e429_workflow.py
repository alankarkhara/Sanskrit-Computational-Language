import unittest,tempfile,uuid
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from rc5 import e429_workflow as m
from rc5.test_e428_operations import fixture,KEY,PUB
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.path=Path(t.name)/'db';self.id=uuid.uuid4().hex;self.runid=uuid.uuid4().hex
        self.gen=m.op.initial([dict(id='letter',version='1',text='hello')],[[a,'1',p,'letter','1'] for a,p in [('student','send'),('student','modify'),('student','transform'),('s','receive'),('s','read'),('s','approve')]])
        self.sim=m.WorkflowSimulator(self.path,self.id,self.gen)
        self.plan=[dict(input=fixture(q),payload=p) for q,p in [('send',{}),('receive',{'delivery_from':0}),('read',{}),('approve',{}),('modify',{'text':'new'}),('transform',{'operation':'uppercase'})]]
    def auth(self,b):return m.op.issue(b,uuid.uuid4().hex,self.id,KEY)
    def execute(self):return self.sim.run(self.runid,self.plan,self.auth,PUB,KEY,KEY)
    def test_lifecycle_and_reconciliation(self):
        r=self.execute();self.assertTrue(self.sim.verify_workflow(self.runid,self.plan,r,PUB,PUB,PUB));self.assertEqual(len(r['body']['history']),6);self.assertEqual([o['text'] for o in self.sim.snapshot()['objects']],['hello','new','HELLO']);self.assertTrue(self.sim.snapshot()['deliveries'][0]['received'])
        self.sim=m.WorkflowSimulator(self.path,self.id,self.gen);self.assertEqual(self.sim.reconcile(self.runid,self.plan,PUB,PUB,PUB),r)
        with self.assertRaises(ValueError):self.execute()
        self.assertEqual(len(self.sim.snapshot()['deliveries']),1)
    def test_atomic_rollback(self):
        self.plan[-1]['payload']={'operation':'bad'}
        with self.assertRaises(ValueError):self.execute()
        self.assertEqual(self.sim.snapshot(),self.gen);self.assertIsNone(self.sim.reconcile(self.runid,self.plan,PUB,PUB,PUB))
        with self.sim.tx() as db:self.assertEqual(db.execute('SELECT count(*) FROM permits').fetchone()[0],0)
    def test_bad_reference(self):
        self.plan[1]['payload']={'delivery_from':1}
        with self.assertRaises(ValueError):self.execute()
    def test_tamper(self):
        r=self.execute();bad=deepcopy(r);bad['body']['history'][2]['receipt']['body']['result']['text']='changed';bad['signature']=m.w.sign(KEY,bad['body']);self.assertFalse(self.sim.verify_workflow(self.runid,self.plan,bad,PUB,PUB,PUB))
    def test_invalid_authority(self):
        with self.assertRaises(ValueError):self.sim.run(self.runid,self.plan,lambda b:{},PUB,KEY,KEY)
        self.assertEqual(self.sim.snapshot(),self.gen)
