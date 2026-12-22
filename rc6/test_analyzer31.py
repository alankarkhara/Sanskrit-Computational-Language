import unittest
from rc6.analyzer31 import analyze,resume
from rc6.review import Document
from rc6.workflow import Person
DOCS=[Document('d1','Budget A',('budget sheet',),provenance='test:1'),Document('d2','Budget B',('budget sheet',),provenance='test:2')]
PEOPLE=[Person('mina','Mina',('Mina',),'test:mina'),Person('ali','Ali',('Ali',),'test:ali')]
def p(s):return dict(language='english',source=s,context={})
class Analyzer31(unittest.TestCase):
 def a(self,s,docs=DOCS):return analyze(p(s),docs,PEOPLE,session='s',snapshot='v')
 def test_source_preserved(self):
    s='Have Mina review the budget sheet.\n\nThen have Ali read it.'
    r=self.a(s)
    self.assertEqual(''.join(x['text'] for x in r['sentence']['spans']),s)
    self.assertEqual(r['workflow']['report']['steps'][1]['after_step'],1)
    self.assertEqual(r['workflow']['report']['steps'][1]['object']['inherits_from'],1)
    self.assertFalse(r['execution_eligible'])
    self.assertEqual(r['status'],'needs_clarification')
    self.assertEqual(r['questions'][0]['kind'],'choose_identity')
 def test_authenticated_selection(self):
    packet=p('Have Mina review the budget sheet.')
    r=self.a(packet['source']);q=r['questions'][0]
    def lookup(token,s,v,b,i):return 'd2' if (token,s,v,b,i)==('receipt','s','v',r['binding'],q['id']) else None
    for token,snapshot,expected in [('receipt','v','confirmed_bounded_interpretation'),('forged','v','needs_clarification'),('receipt','other','needs_clarification')]:
        a=resume(packet,DOCS,PEOPLE,session='s',snapshot=snapshot,receipts=[token],trusted_lookup=lookup)
        self.assertEqual(a['status'],expected);self.assertFalse(a['authorized']);self.assertFalse(a['executed'])
 def test_unsupported_never_eligible(self):
    for s in ['Send whichever report is best soon.','Have Mina review the budget sheet unless Ali objects.','Have Mina review the budget sheet. Then send it somewhere.','', '🚀']:
        a=self.a(s);self.assertFalse(a['execution_eligible']);self.assertNotIn(a['status'],('bounded_review_ready','confirmed_bounded_interpretation'))
 def test_guard_scope_and_conflict(self):
    a=self.a('If Ali approves, have Mina review the budget sheet.',DOCS[:1])
    self.assertTrue(any(q['kind']=='restate_scope' for q in a['questions']))
    a=self.a('Have Mina email the budget sheet to Ali. Do not send it.',DOCS[:1])
    self.assertTrue(any(q['field']=='restriction' for q in a['questions']))
 def test_ready_not_permit(self):
    a=self.a('Have Mina review the budget sheet.',DOCS[:1])
    self.assertEqual(a['status'],'bounded_review_ready');self.assertFalse(a['authorized']);self.assertFalse(a['execution_eligible'])
 def test_external_context_not_erased(self):
    packet=p('Have Mina review the budget sheet.');packet['context']={'deadlines':{'review':'tomorrow'}}
    a=analyze(packet,DOCS[:1],PEOPLE,session='s',snapshot='v')
    self.assertTrue(any(q['field']=='context' for q in a['questions']))
    self.assertFalse(a['execution_eligible'])
 def test_grounded_clause_choices_preserved(self):
    from rc6.g3_clause import Grammar
    from rc6.g2_backend import BackendUnavailable
    try:g=Grammar()
    except BackendUnavailable as ex:self.skipTest(str(ex))
    catalog=[dict(id='r',kind='person',aliases=['rāma'],provenance='test:r',members=[]),
             dict(id='b1',kind='document',aliases=['pustaka'],provenance='test:b1',members=[]),
             dict(id='b2',kind='document',aliases=['pustaka'],provenance='test:b2',members=[])]
    packet=dict(language='sanskrit',source='rāmaḥ pustakam paṭhati',context={})
    a=analyze(packet,session='s',snapshot='v',grammar=g,catalog=catalog)
    self.assertEqual(len(a['clause']['report']['candidates']),2)
    q=next(q for q in a['questions'] if q['kind']=='choose_clause_candidate')
    self.assertEqual(len(q['options']),2)
    self.assertTrue(any(q['field']=='speech_act' for q in a['questions']))
    self.assertFalse(a['authorized'])
 def test_missing_not_selection(self):
    a=self.a('Have Mina review the budget sheet.',[])
    self.assertTrue(any(q['kind']=='supply_evidence_or_restate' for q in a['questions']))
 def test_ambiguity_kept(self):
    a=self.a('Have Mina review the budget sheet. Also have Ali review the budget sheet.')
    self.assertEqual(len([q for q in a['questions'] if q['kind']=='choose_identity']),2)
    self.assertNotEqual(a['questions'][0]['id'],a['questions'][1]['id'])
