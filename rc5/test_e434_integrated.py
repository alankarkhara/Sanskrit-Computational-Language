import unittest,tempfile,uuid
from pathlib import Path
from rc5 import e434_integrated as m
from rc5.test_e428_operations import fixture,KEY,PUB
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.path=Path(t.name)/'db';self.id=uuid.uuid4().hex
        self.gen=m.op.initial([dict(id='letter',version='1',text='hello')],[['student','1','read','letter','1'],['student','1','send','letter','1'],['s','1','receive','letter','1']]);self.s=m.Integrated(self.path,self.id,self.gen)
        self.g=dict(kind='grant',scope=dict(grantor=['student','1'],delegate=['s','1'],operation='read',object=['letter','1'],expires=20,limit=2))
        self.use=dict(kind='use',grant_from=0,input=fixture('read'),payload={})
    def auth(self,b):return m.op.issue(b,uuid.uuid4().hex,self.id,KEY)
    def runplan(self,p,t=1):return self.s.run(uuid.uuid4().hex,p,t,self.auth,PUB,KEY,KEY)
    def audit(self,h=None):return self.s.audit(PUB,PUB,PUB,h or self.s.checkpoint())
    def test_mixed_workflow(self):
        p=[self.g,dict(kind='direct',input=fixture('send'),payload={}),dict(kind='direct',input=fixture('receive'),payload={'delivery_from':1}),self.use]
        r=self.runplan(p);h=self.s.checkpoint();self.assertEqual(r['body']['history'][-1]['receipt']['body']['result']['text'],'hello');self.assertEqual(len(self.audit(h)),1)
        self.s=m.Integrated(self.path,self.id,self.gen);self.assertEqual(self.audit(h)[r['body']['run']],r)
    def test_atomic_rollback(self):
        before=self.s.snapshot()
        with self.assertRaises(ValueError):self.runplan([self.g,self.use,self.use,self.use])
        self.assertEqual(self.s.snapshot(),before);self.assertEqual(self.audit(),{})
    def test_revoke_expiry_clock(self):
        r=self.runplan([self.g],5);g=r['body']['history'][0]['receipt']['body']['result']['grant'];u=dict(kind='use',grant=g,input=fixture('read'),payload={})
        for t in (4,20):
            with self.assertRaises(ValueError):self.runplan([u],t)
        self.runplan([dict(kind='revoke',grant=g,grantor=['student','1'])],6)
        with self.assertRaises(ValueError):self.runplan([u],7)
        self.assertEqual(len(self.audit()),2)
    def test_tamper(self):
        r=self.runplan([self.g,self.use]);h=self.s.checkpoint();r['body']['history'][1]['receipt']['body']['result']['text']='fake';rr=r['body']['history'][1]['receipt'];rr['signature']=m.w.sign(KEY,rr['body']);r['signature']=m.w.sign(KEY,r['body']);n=r['body']['history'][1]['permit']['body']['nonce']
        with self.s.tx() as db:
            db.execute('UPDATE integrated_runs SET cert=?',(m.w.canonical(r),));db.execute('UPDATE permits SET receipt=? WHERE nonce=?',(m.w.canonical(rr),n))
        with self.assertRaises(ValueError):self.audit(h)
    def test_checkpoint(self):
        old=self.s.checkpoint();self.runplan([self.g]);
        with self.assertRaises(ValueError):self.audit(old)
