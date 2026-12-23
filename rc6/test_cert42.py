"""Developer-designed Alankar Rules diagnostics, not independent accuracy evidence."""
import os
import unittest
from unittest.mock import patch
from rc6.alankar42 import analyze,resume,analyze_document
from rc6.clause import Entity
from rc6.review import Document
from rc6.workflow import Person

CAT=[Entity('maya','person',('Maya',),'test:m'),Entity('jon','person',('Jon',),'test:j'),
     Entity('packet','document',('packet',),'test:p')]
CTX=dict(language='english',session='s',snapshot='v',entities=CAT)
A='Maya reads the packet'
B='Jon reviews the packet'
C='Maya drafts the packet'

class Alankar42(unittest.TestCase):
    def a(self,s,**kw):return analyze(s,**dict(CTX,**kw))
    def test_scope_and_disjunction(self):
        r=self.a(A+' and '+B+' or '+C+'.')
        self.assertEqual(len(r['candidates']),4)
        self.assertEqual(r['status'],'needs_clarification')
        self.assertEqual({c['meaning']['sentences'][0]['op'] for c in r['candidates']},{'and','or_inclusive','or_exclusive'})
    def test_conditions_and_direction(self):
        for s,op in [('If '+A+', then '+B+'.','if_then'),(A+' only if '+B+'.','only_if'),(A+' unless '+B+'.','unless'),(A+' before '+B+'.','before'),(A+' after '+B+'.','after'),(A+' because '+B+'.','because')]:
            with self.subTest(s=s):
                r=self.a(s)
                self.assertEqual(r['status'],'bounded_review_ready')
                self.assertEqual(r['candidates'][0]['meaning']['sentences'][0]['op'],op)
                self.assertFalse(r['authorized'])
    def test_exact_offsets(self):
        s='  '+A+'.\n\nThen '+B+'.  '
        r=self.a(s)
        self.assertEqual(r['source'],s)
        for sentence in r['sentences']:
            for x in [sentence['span'],*sentence['leaves'],*sentence['connectors']]:
                self.assertEqual(s[x['start']:x['end']],x['text'])
        self.assertEqual(r['links'][0]['marker']['text'],'Then ')
    def test_unmarked_relation_and_explicit_premise(self):
        s=A+'. '+B+'.'
        r=self.a(s)
        self.assertEqual(r['links'][0]['relation'],'unspecified')
        self.assertEqual(r['questions'][0]['kind'],'discourse_relation')
        a=self.a(s,relation_premises={'1':'sequence'})
        self.assertEqual(a['status'],'bounded_review_ready')
        self.assertEqual(a['links'][0]['provenance'],'explicit_premise')
        self.assertEqual(self.a(A+'. Then '+B+'.',relation_premises={'1':'addition'})['status'],'needs_clarification')
    def test_discourse_markers(self):
        for marker,relation in [('Also','addition'),('Then','sequence'),('However','contrast'),('Therefore','stated_consequence'),('Otherwise','otherwise')]:
            r=self.a(A+'. '+marker+' '+B+'.')
            self.assertEqual(r['links'][0]['relation'],relation)
            self.assertFalse(r['links'][0]['truth_verified'])
        self.assertEqual(r['questions'][0]['kind'],'antecedent_scope')
    def test_unresolved_clause_not_dropped(self):
        r=self.a(A+'. Also Jon reviews the latest packet.')
        self.assertEqual(r['candidates'],[])
        self.assertEqual(len(r['sentences']),2)
        self.assertEqual(r['status'],'needs_clarification')
    def test_unparsed_source_and_bounds(self):
        for s in [A+'. trailing text',A+'?',A+'. !',A+'; '+B+'.','']:
            r=self.a(s)
            self.assertEqual(r['status'],'needs_clarification')
            self.assertFalse(r['candidates'])
        with patch('rc6.alankar42.MAX_CANDIDATES',2):
            r=self.a(A+' and '+B+' or '+C+'.')
            self.assertFalse(r['candidates'])
    def test_ambiguity_product_and_no_truncation(self):
        es=CAT+[Entity('p2','document',('packet',),'test:p2')]
        r=self.a(A+'. Also '+B+'.',entities=es)
        self.assertEqual(len(r['candidates']),4)
        with patch('rc6.alankar42.MAX_CANDIDATES',2):
            r=self.a(A+'. Also '+B+'.',entities=es)
            self.assertEqual(r['candidates'],[])
    def test_reference_scoped_and_provenance(self):
        s=A+'. Then Jon reviews it. Also '+C+'.'
        es=CAT+[Entity('p2','document',('packet',),'test:p2')]
        r=self.a(s,entities=es)
        self.assertFalse(r['candidates'])
        self.assertTrue(any(q['kind']=='object_reference' for q in r['questions']))
        r=self.a(s,entities=es,reference_premises={'1:0':'p2'})
        self.assertEqual(len(r['candidates']),4)
        self.assertEqual(r['sentences'][1]['leaves'][0]['text'],'Jon reviews it')
        self.assertEqual(r['sentences'][1]['leaves'][0]['reference']['referent'],'p2')
        for c in r['candidates']:
            self.assertEqual(c['meaning']['sentences'][1]['meaning']['roles']['karman']['id'],'p2')
        for refs in [{'1:0':'maya'},{'2:0':'p2'},{'9:0':'p2'}]:
            self.assertFalse(self.a(s,entities=es,reference_premises=refs)['candidates'])
    def test_english_do_support(self):
        for s,act,polarity in [('Does Maya read the packet?','question','positive'),
                ('Maya does not read the packet.','assert','negative')]:
            r=self.a(s)
            self.assertEqual(len(r['candidates']),1)
            m=r['candidates'][0]['meaning']['sentences'][0]['meaning']
            self.assertEqual((m['speech_act'],m['polarity']),(act,polarity))
            self.assertEqual(m['grammatical_tam']['auxiliary'],'does')
            self.assertFalse(r['authorized'])
    def test_conflict_is_question_not_fact(self):
        r=self.a('Maya will read the packet. Also Maya will not read the packet.')
        self.assertTrue(any(q['kind']=='possible_conflict' for q in r['questions']))
        self.assertFalse(r['execution_eligible'])
    def test_receipt_binding(self):
        s=A+' or '+B+'.'
        r=self.a(s);q=r['questions'][0];picked=q['options'][0]
        lookup=lambda token,session,snapshot,binding,qid:picked if (token,session,snapshot,binding,qid)==('ok','s','v',r['binding'],q['id']) else None
        for token,snap,status in [('ok','v','confirmed_bounded_interpretation'),('bad','v','needs_clarification'),('ok','new','needs_clarification')]:
            x=resume(s,receipts=[token],trusted_lookup=lookup,**dict(CTX,snapshot=snap))
            self.assertEqual(x['status'],status)
            self.assertFalse(x['authorized'] or x['executed'])
    def test_document_compatibility_workflow(self):
        packet=dict(language='english',source='Have Maya review the packet.',context={})
        d=[Document('packet','Packet',('packet',),provenance='test:p')]
        p=[Person('maya','Maya',('Maya',),'test:m')]
        r=analyze_document(packet,d,p,session='s',snapshot='v')
        self.assertEqual(r['compatibility_report']['status'],'bounded_review_ready')
        self.assertFalse(r['execution_eligible'])
        packet=dict(language='english',source=A+'.',context={'other':'uncompiled'})
        r=analyze_document(packet,d,p,session='s',snapshot='v')
        self.assertTrue(any(q['kind']=='uncompiled_context' for q in r['questions']))

@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not configured')
class NativeParagraph42(unittest.TestCase):
    def test_native_g3_g4_composition(self):
        from rc6.g3_clause import Grammar
        g=Grammar.with_native(os.environ['SCL_NATIVE_BINARY'])
        catalog=[dict(id='r',kind='person',aliases=['rāma'],provenance='test:r',members=[]),
                 dict(id='b',kind='document',aliases=['pustaka'],provenance='test:b',members=[])]
        s='rāmaḥ pustakam paṭhati। rāmaḥ pustakam paṭhati।'
        r=analyze(s,language='sanskrit',session='s',snapshot='v',grammar=g,catalog=catalog,relation_premises={'1':'addition'})
        self.assertEqual(len(r['sentences']),2)
        self.assertEqual(len(r['candidates']),1)
        self.assertTrue(any(q['kind']=='speech_act' for q in r['questions']))
        self.assertFalse(r['authorized'])
