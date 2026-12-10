import unittest,tempfile,uuid,os,subprocess,sys
from pathlib import Path
from rc5.e432_delegation import Delegation,op,wf
from rc5.test_e428_operations import fixture,KEY,PUB
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.path=Path(t.name)/'db';self.id=uuid.uuid4().hex
        self.gen=op.initial([dict(id='letter',version='1',text='hello')],[['student','1','read','letter','1']]);self.sim=wf.WorkflowSimulator(self.path,self.id,self.gen);self.d=Delegation(self.sim)
        self.g=dict(kind='grant',scope=dict(grantor=['student','1'],delegate=['s','1'],operation='read',object=['letter','1'],expires=20,limit=2))
    def runreq(self,r,t=1):
        a=op.issue(self.d.binding(r,t),uuid.uuid4().hex,self.id,KEY);v=self.d.execute(r,t,a,PUB,KEY);self.assertEqual(self.d.reconcile(a['body']['nonce'],PUB,PUB),v);return v
    def grant(self):return self.runreq(self.g)['body']['result']['grant']
    def use(self,g):return dict(kind='use',grant=g,input=fixture('read'),payload={})
    def test_limit_and_reopen(self):
        g=self.grant();r=self.use(g);self.assertEqual(self.runreq(r)['body']['result']['text'],'hello');self.d=Delegation(wf.WorkflowSimulator(self.path,self.id,self.gen));self.runreq(r)
        with self.assertRaises(ValueError):self.runreq(r)
        self.assertEqual(self.sim.snapshot(),self.gen)
    def test_expiry_revocation(self):
        g=self.grant();r=self.use(g)
        with self.assertRaises(ValueError):self.runreq(r,20)
        self.runreq(dict(kind='revoke',grant=g,grantor=['student','1']))
        with self.assertRaises(ValueError):self.runreq(r)
    def test_no_redelegation(self):
        self.grant();self.g['scope']['grantor']=['s','1'];self.g['scope']['delegate']=['other','1']
        with self.assertRaises(ValueError):self.grant()
    def test_scope_and_stale(self):
        g=self.grant();r=self.use(g);r['input']=fixture('approve')
        with self.assertRaises(ValueError):self.runreq(r)
        r=self.use(g);a=op.issue(self.d.binding(r,1),uuid.uuid4().hex,self.id,KEY);self.runreq(r)
        with self.assertRaises(ValueError):self.d.execute(r,1,a,PUB,KEY)
    def test_process_exit_rollback(self):
        # Real child exit while an uncommitted state update is open.
        code="import sqlite3,os,sys; d=sqlite3.connect(sys.argv[1]);d.execute('BEGIN IMMEDIATE');d.execute(\"UPDATE sim_state SET state='invalid'\");os._exit(17)"
        p=subprocess.run([sys.executable,'-c',code,str(self.path)]);self.assertEqual(p.returncode,17);self.assertEqual(self.sim.snapshot(),self.gen)
