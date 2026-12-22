import unittest
from datetime import datetime,timezone
from rc6.analyzer31 import analyze
from rc6.plan32 import compile_plan,execute_read_fixture
from rc6.review import Document
from rc6.workflow import Person
D=[Document('a','A',('budget sheet',),provenance='fixture:a'),Document('b','B',('budget sheet',),provenance='fixture:b')]
P=[Person(x.lower(),x,(x,),'fixture:'+x) for x in ('Mina','Ali','Isa')]
def packet(s):return dict(language='english',source=s,context={})
def none(*a):return None
class Plan32(unittest.TestCase):
 def p(self,s,docs=D[:1],**kw):return compile_plan(packet(s),docs,P,session='s',snapshot='v',trusted_lookup=none,**kw)
 def test_exact_plan(self):
    r=self.p('Have Mina read the budget sheet now. Then have Ali read it now.')
    self.assertEqual(r['status'],'compiled')
    a,b=r['plan']['steps'];self.assertEqual(a['object'],b['object']);self.assertEqual(b['after_step'],1)
    self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
 def test_confirmation_to_plan(self):
    p=packet('Have Mina read the budget sheet now. Then have Ali read it now.')
    r=analyze(p,D,P,session='s',snapshot='v');q=r['questions'][0]
    def lookup(token,s,v,b,i):return 'b' if (token,s,v,b,i)==('receipt','s','v',r['binding'],q['id']) else None
    a=compile_plan(p,D,P,session='s',snapshot='v',receipts=['receipt'],trusted_lookup=lookup)
    self.assertEqual(a['status'],'compiled');self.assertEqual([s['object']['id'] for s in a['plan']['steps']],['b','b'])
    self.assertEqual(compile_plan(p,D,P,session='s',snapshot='other',receipts=['receipt'],trusted_lookup=lookup)['status'],'hold')
 def test_restriction_and_unsupported(self):
    for s in ['Have Mina email the budget sheet to Ali. Do not send it.','Have Mina read it now.','Have Mina read the budget sheet unless Ali objects.','If Isa approves, have Mina read the budget sheet now.']:
        self.assertEqual(self.p(s)['status'],'hold')
    self.assertEqual(self.p('Have Mina review the budget sheet now.')['status'],'compiled_with_gaps')
    self.assertEqual(self.p('Have Mina read the budget sheet.')['status'],'compiled_with_gaps')
 def test_read_fixture(self):
    s='Have Mina read the budget sheet now. Then have Ali read it now.'
    p=packet(s);cp=self.p(s);pid=cp['plan_digest'];ledger={};now=datetime(2027,1,1,tzinfo=timezone.utc)
    def permit(token,session,snapshot,digest,run_id,clock):return (token,session,snapshot,digest,run_id,clock)==('permit','s','v',pid,'one',now.isoformat())
    def run(token='permit',**kw):
        k=dict(session='s',snapshot='v',trusted_lookup=none,permit=token,permit_lookup=permit,approval_lookup=none,clock=lambda:now,contents={'a':'fixture data'},run_id='one',ledger=ledger);k.update(kw)
        return execute_read_fixture(p,D[:1],P,**k)
    self.assertEqual(run('receipt')['status'],'hold');self.assertEqual(ledger,{})
    r=run();self.assertTrue(r['executed']);self.assertFalse(r['external_effects']);self.assertEqual(len(r['results']),2)
    self.assertEqual(run()['reason'],'run_id_already_used')
 def test_approval_and_time(self):
    s='Only if Isa approves both steps, have Mina read the budget sheet before 2027-02-04T18:00:00Z and then have Ali read it now.'
    p=packet(s);cp=self.p(s);self.assertEqual(cp['status'],'compiled')
    pid=cp['plan_digest'];k=dict(session='s',snapshot='v',trusted_lookup=none,permit='p',permit_lookup=lambda *x:True,approval_lookup=none,clock=lambda:datetime(2027,1,1,tzinfo=timezone.utc),contents={'a':'x'},run_id='one',ledger={})
    self.assertEqual(execute_read_fixture(p,D[:1],P,**k)['reason'],'approval_missing')
    k['approval_lookup']=lambda s,v,h,who,scope:(s,v,h,who,scope)==('s','v',pid,'isa',(1,2))
    k['clock']=lambda:datetime(2028,1,1,tzinfo=timezone.utc)
    self.assertEqual(execute_read_fixture(p,D[:1],P,**k)['reason'],'time_constraint')
    k['clock']=lambda:datetime(2027,1,1,tzinfo=timezone.utc)
    self.assertTrue(execute_read_fixture(p,D[:1],P,**k)['executed'])
 def test_explicit_reference_and_independence(self):
    r=self.p('Have Mina read the budget sheet now. Also have Ali read the document from step 1 now.')
    self.assertEqual(r['status'],'compiled')
    a,b=r['plan']['steps'];self.assertEqual(a['object'],b['object']);self.assertIsNone(b['after_step'])
    for ref in (1,2,3):
        self.assertEqual(self.p(f'Have Mina read the document from step {ref} now.')['status'],'hold')
    self.assertEqual(self.p('Have Mina read the budget sheet now. Also have Ali read it now.')['status'],'hold')
 def test_explicit_local_guard(self):
    s='Have Mina read the budget sheet now. Then if Isa approves this step, have Ali read it now.'
    cp=self.p(s);self.assertEqual(cp['status'],'compiled');a,b=cp['plan']['steps']
    self.assertIsNone(a['guard']);self.assertEqual(b['guard']['scope'],[2])
    p=packet(s);pid=cp['plan_digest'];k=dict(session='s',snapshot='v',trusted_lookup=none,permit='p',permit_lookup=lambda *x:True,approval_lookup=lambda *x:x[-1]==(1,2),clock=lambda:datetime(2027,1,1,tzinfo=timezone.utc),contents={'a':'x'},run_id='one',ledger={})
    self.assertEqual(execute_read_fixture(p,D[:1],P,**k)['reason'],'approval_missing');self.assertEqual(k['ledger'],{})
    k['approval_lookup']=lambda *x:x[-1]==(2,)
    self.assertTrue(execute_read_fixture(p,D[:1],P,**k)['executed'])
