"""CERT43 constructed regression cases; not independent translation accuracy."""
import json
import unittest
from unittest.mock import patch
from rc6.alankar43 import analyze,compile_prose,verify_document,PREFIX
from rc6.alankar42 import analyze as old
from rc6.test_cert42 import CTX,A,B,C
from rc6.clause import Entity,parse_scl

class Alankar43(unittest.TestCase):
    def a(self,s,**kw):return analyze(s,**dict(CTX,**kw))
    def c(self,s,**kw):return compile_prose(s,**dict(CTX,**kw))
    def tree(self,s):return self.a(s)['candidates'][0]['meaning']['sentences'][0]
    def test_plain_quantifier(self):
        for s,kind in [('Every person reads the packet.','forall'),('Some person reads the packet.','exists'),('Maya reads every document.','forall'),('Maya reads some document.','exists')]:
            with self.subTest(s=s):
                r=self.c(s);self.assertEqual(r['status'],'compiled_bounded_review')
                m=r['review']['candidates'][0]['meaning']['sentences'][0]['meaning']
                self.assertEqual(m['quantifiers'][0]['kind'],kind)
                for wire in r['review']['sentences'][0]['leaves'][0]['report']['frames']:self.assertIsNotNone(parse_scl(wire))
                self.assertIsNotNone(verify_document(r['wire'],**CTX))
    def test_mixed_scope(self):
        for s in ['Every person reads some document.','Some person reads every document.','Some document is read by every person.']:
            r=self.c(s);self.assertIsNone(r['wire']);self.assertEqual(len(r['review']['candidates']),2)
            self.assertEqual({tuple(q['kind'] for q in c['meaning']['sentences'][0]['meaning']['quantifiers']) for c in r['review']['candidates']},{('forall','exists'),('exists','forall')})
    def test_negative_quantifier(self):
        for s in ['No person reads the packet.','Maya reads no document.','No document is read by Maya.']:
            m=self.tree(s)['meaning']
            self.assertEqual(m['polarity'],'negative')
            self.assertEqual(m['quantifiers'][0]['kind'],'forall')
        r=self.c('Every person does not read the packet.')
        q=r['review']['questions'][0]
        self.assertEqual(q['kind'],'quantifier_negation_restatement')
        self.assertTrue(all(self.c(s)['wire'] for s in q['options']))
        self.assertIsNone(self.c('No person reads some document.')['wire'])
    def test_passive(self):
        r=self.c('The packet is read by Maya.')
        self.assertEqual(r['status'],'compiled_bounded_review')
        m=r['review']['candidates'][0]['meaning']['sentences'][0]['meaning']
        self.assertEqual(m['roles']['karta']['id'],'maya')
        self.assertEqual(m['roles']['karman']['id'],'packet')
        self.assertEqual(m['grammatical_tam']['voice'],'passive')
    def test_quantified_passive(self):
        self.assertEqual(self.tree('Every document is reviewed by Maya.')['meaning']['quantifiers'][0]['variable'],'$d')
    def test_negation_scope(self):
        m=self.tree('Not every person reads the packet.')
        self.assertEqual(m['op'],'not')
        self.assertEqual(m['args'][0]['meaning']['quantifiers'][0]['kind'],'forall')
        self.assertEqual(m['args'][0]['meaning']['polarity'],'positive')
        self.assertEqual(self.tree('Not ('+A+' and '+B+').')['args'][0]['op'],'and')
        self.assertEqual(self.tree('(Not ('+A+')) and ('+B+').')['op'],'and')
    def test_grouping(self):
        self.assertEqual(self.tree('('+A+' and '+B+') before ('+C+').')['args'][0]['op'],'and')
        self.assertEqual(self.tree('If ('+A+'), then ('+B+' and '+C+').')['args'][1]['op'],'and')
        r=self.a('('+A+' or '+B+') and ('+C+').')
        self.assertEqual(len(r['candidates']),2)
        self.assertEqual({c['meaning']['sentences'][0]['args'][0]['op'] for c in r['candidates']},{'or_inclusive','or_exclusive'})
    def test_nested_offsets(self):
        s='  If ('+A+'), then (not ('+B+')).\nAlso '+C+'.  '
        r=self.a(s)
        self.assertEqual(r['status'],'bounded_review_ready')
        for row in r['sentences']:
            spans=sorted(row['leaves']+row['connectors'],key=lambda x:x['start'])
            self.assertEqual(''.join(x['text'] for x in spans),row['span']['text'][:-1])
            for x in spans:self.assertEqual(s[x['start']:x['end']],x['text'])
    def test_unsupported_no_wire(self):
        for s in ['Every person does not read the packet.','Most people read the packet.','Not every person reads the packet and '+B+'.','If ('+A+'), then ('+B+') and ('+C+').','('+A+'.','('+A+')) .','('+A+') trailing.','Maya reads the latest packet.',A+'. trailing',A+'. '+B+'.','Every people read the packet.','Every person read the packet.','Every person reads the missing.']:
            with self.subTest(s=s):self.assertIsNone(self.c(s)['wire'])
    def test_bound(self):
        with patch('rc6.alankar43.MAX_DEPTH',1):self.assertIsNone(self.c('((('+A+'))).')['wire'])
        with patch('rc6.alankar43.MAX_WIRE',10):self.assertIsNone(self.c(A+'.')['wire'])
        with patch('rc6.alankar42.MAX_CANDIDATES',1):self.assertIsNone(self.c('('+A+' or '+B+').')['wire'])
    def test_context(self):
        self.assertIsNone(self.c(A+'.',entities=[])['wire'])
        self.assertIsNone(self.c(A+'.',entities=CTX['entities']+[Entity('other','document',('packet',),'other')])['wire'])
    def test_receipt_replay(self):
        s='Every person reads some document.';r=self.a(s);q=r['questions'][0]
        def lookup(token,session,snapshot,binding,qid):
            return q['options'][0] if (token,session,snapshot,binding,qid)==('auth','s','v',r['binding'],q['id']) else None
        c=self.c(s,receipts=['auth'],trusted_lookup=lookup)
        self.assertEqual(c['status'],'compiled_bounded_review')
        self.assertIsNotNone(verify_document(c['wire'],receipts=['auth'],trusted_lookup=lookup,**CTX))
        self.assertIsNone(verify_document(c['wire'],**CTX))
        self.assertIsNone(self.c(s,receipts=['auth'],trusted_lookup=lookup,snapshot='new')['wire'])
    def test_wire_tampering(self):
        w=self.c(A+'.')['wire'];p=json.loads(w[len(PREFIX):])
        for field,val in [('purpose','execute'),('source',B+'.'),('binding','bad'),('candidate',{}),('language','native')]:
            x=dict(p,**{field:val})
            self.assertIsNone(verify_document(PREFIX+json.dumps(x,sort_keys=True,separators=(',',':')),**CTX))
        self.assertIsNone(verify_document(w+' ',**CTX))
        self.assertIsNone(verify_document(w.replace('"schema":','"schema":"x","schema":',1),**CTX))
        self.assertIsNone(verify_document(w,**dict(CTX,snapshot='new')))
        self.assertIsNone(verify_document(w,**dict(CTX,entities=[])))
    def test_workflow_boundary(self):
        for s in [A+'.','Does Maya read the packet?','Every person reads some document.',A+'. Then '+B+'.']:
            r=self.c(s)
            self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
            self.assertFalse(r['review']['execution_eligible'])
    def test_compatibility(self):
        for s in [A+'.',A+'. Then '+B+'.',A+' or '+B+'.','Maya does not read the packet.']:
            self.assertEqual(self.a(s)['candidates'],old(s,**CTX)['candidates'])
            self.assertEqual(self.a(s)['status'],old(s,**CTX)['status'])
    def test_source_preserved(self):
        for s in ['\n'+A+'.\n','Unsupported free-form text!','Every person reads some document.']:
            r=self.c(s);self.assertEqual(r['source'],s);self.assertEqual(r['review']['source'],s)
    def test_non_execution(self):
        r=self.c('Maya reads the packet.')
        p=verify_document(r['wire'],**CTX);self.assertEqual(p['purpose'],'semantic_review_only')
        self.assertNotIn('authority',p)

if __name__=='__main__':unittest.main()
