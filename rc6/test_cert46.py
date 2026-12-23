"""Developer-designed construction tests, not independent language adjudication."""
import json
import unittest
from unittest.mock import patch
from rc6 import runtime
from rc6.alankar46 import analyze_constructions,compile_constructions,verify_constructions
from rc6.clause import Entity
from rc6.test_cert42 import CTX,A,B,C

class Cert46(unittest.TestCase):
    def a(self,s,**kw):return analyze_constructions(s,**dict(CTX,**kw))
    def c(self,s,**kw):return compile_constructions(s,**dict(CTX,**kw))
    def tree(self,s):
        r=self.c(s);self.assertEqual(r['status'],'compiled_bounded_review',r)
        self.assertIsNotNone(verify_constructions(r['wire'],s,**CTX))
        return r['candidates'][0]['meaning']
    def test_productive_complement(self):
        for subject in ('Maya','Jon'):
            for verb in ('says','said','believes','believed','reports','reported'):
                for clause in (A,B,C,'The packet is available','Maya does not read the packet'):
                    with self.subTest(subject=subject,verb=verb,clause=clause):
                        t=self.tree(f'{subject} {verb} that {clause}.')
                        self.assertEqual(t['op'],'propositional_attitude')
                        self.assertEqual(t['args'][0]['entity']['id'],subject.lower())
                        self.assertEqual(t['embedded_truth'],'not_asserted_by_report_itself')
    def test_nested_complement(self):
        t=self.tree('Maya says that Jon believes that Maya reported that '+B+'.')
        self.assertEqual(t['args'][1]['args'][1]['predicate'],'report')
        self.assertEqual(t['args'][1]['args'][1]['tense'],'past')
    def test_subject_relative(self):
        for s in ('Maya, who reads the packet, reviews the packet.','Jon, who drafted the packet, owns the packet.'):
            t=self.tree(s);self.assertEqual(t['gap_role'],'karta')
            self.assertEqual(t['supplement']['meaning']['roles']['karta'],t['matrix']['meaning']['roles']['karta'])
    def test_object_relative(self):
        t=self.tree('The packet, which Maya reads, is available.')
        self.assertEqual(t['gap_role'],'karman')
        self.assertEqual(t['supplement']['meaning']['roles']['karman'],t['head'])
        self.assertEqual(t['matrix']['meaning']['predicate'],'available')
    def test_relative_ambiguous_identity_not_crossed(self):
        es=CTX['entities']+[Entity('maya2','person',('Maya',),'test:m2')]
        r=self.c('Maya, who reads the packet, reviews the packet.',entities=es)
        self.assertIsNone(r['wire']);self.assertEqual(len(r['candidates']),2)
        for c in r['candidates']:
            t=c['meaning'];self.assertEqual(t['supplement']['meaning']['roles']['karta'],t['matrix']['meaning']['roles']['karta'])
    def test_subordinate_direction(self):
        for marker,op in [('Before','matrix_before_subordinate'),('After','matrix_after_subordinate'),('Because','stated_reason'),('Although','concessive_contrast'),('If','if_then')]:
            s=marker+' '+A+', '+('then ' if marker=='If' else '')+B+'.'
            t=self.tree(s);self.assertEqual(t['op'],op)
            self.assertEqual(t['args'][0]['meaning']['predicate'],'read')
            self.assertEqual(t['args'][1]['meaning']['predicate'],'review')
            self.assertEqual(t['argument_order'],['subordinate','matrix'])
    def test_grouped_nested_precedence(self):
        t=self.tree('Maya says that (('+A+') and ('+B+')).')
        self.assertEqual(t['args'][1]['op'],'and')
        t=self.tree('(Maya says that '+A+') and ('+B+').')
        self.assertEqual(t['args'][0]['op'],'propositional_attitude')
        self.assertNotEqual(t['op'],'propositional_attitude')
    def test_mixed_nested(self):
        t=self.tree('If (Maya says that '+B+'), then (Jon, who reviews the packet, reads the packet).')
        self.assertEqual(t['args'][0]['op'],'propositional_attitude')
        self.assertEqual(t['args'][1]['op'],'nonrestrictive_relative')
    def test_disjunction(self):
        r=self.c('Maya says that (('+A+') or ('+B+')).')
        self.assertIsNone(r['wire'])
        self.assertEqual({c['meaning']['args'][1]['op'] for c in r['candidates']},{'or_inclusive','or_exclusive'})
    def test_quantifier_scope_preserved(self):
        r=self.c('Maya says that every person reads some document.')
        self.assertIsNone(r['wire']);self.assertEqual(len(r['candidates']),2)
    def test_unsupported_exception_and_attachment(self):
        for s in ['Maya says that '+A+' and '+B+'.','Maya says that '+A+', '+B+'.',
                  'Maya who reads the packet reviews the packet.','The packet which Maya reads is available.',
                  'Maya, whom Jon reads, reviews the packet.','Maya says that she reads the packet.',
                  'If '+A+', '+B+'.','Before '+A+' '+B+'.','Maya knows that '+A+'.',
                  'Maya says that Jon reads the missing.','Maya says that '+A+'!','Maya says that '+A+'. Extra.',
                  'Maya says that ('+A+'.','Maya says that '+A+'. trailing','Maya says that '+A+' silently.',
                  'Maya says that '+A+' unless '+B+'.','Maya says that Jon reads the packet?']:
            with self.subTest(s=s):
                r=self.c(s);self.assertIsNone(r['wire']);self.assertEqual(r['candidates'],[]);self.assertEqual(r['source'],s)
    def test_missing_catalog_and_invalid_language(self):
        self.assertIsNone(self.c('Maya says that '+A+'.',entities=[])['wire'])
        self.assertIsNone(self.c('yaḥ paṭhati saḥ gacchati.',language='sanskrit')['wire'])
        self.assertIsNone(self.c('Maya says that '+A+'.',entities=[CTX['entities'][0]]*2)['wire'])
    def test_bounds(self):
        with patch('rc6.alankar46.MAX_DEPTH',1):self.assertIsNone(self.c('Maya says that Jon says that '+A+'.')['wire'])
        with patch('rc6.alankar46.MAX_CANDIDATES',1):self.assertIsNone(self.c('('+A+') or ('+B+').')['wire'])
    def test_replay_and_non_execution(self):
        s='Maya says that '+A+'.';r=self.c(s);w=r['wire']
        for k in ('authorized','executed','execution_eligible'):self.assertFalse(r[k])
        self.assertIsNone(verify_constructions(w+' ',s,**CTX))
        self.assertIsNone(verify_constructions(w,s,**dict(CTX,snapshot='new')))
        self.assertIsNone(verify_constructions(w,'Jon says that '+A+'.',**CTX))
        self.assertIsNone(verify_constructions(w,s,**dict(CTX,entities=[])))
    def test_runtime_and_unified_boundary(self):
        s='Maya says that '+A+'.'
        self.assertIs(runtime.analyze_constructions,analyze_constructions)
        r=runtime.compile_document(dict(language='english',source=s,context={}),session='s',snapshot='v',entities=CTX['entities'])
        self.assertTrue(r['construction_review']['candidates'])
        self.assertIsNone(r['wire']);self.assertFalse(r['execution_eligible'])
    def test_inventory(self):
        inv=runtime.construction_inventory()
        self.assertEqual(len({x['id'] for x in inv['entries']}),len(inv['entries']))
        self.assertTrue(all({'english','sanskrit','semantic_target'}<=set(x) for x in inv['entries']))
        self.assertFalse(inv['independent_adjudication'])
        for x in inv['entries']:
            self.assertTrue(x['english']['evidence'] and x['sanskrit']['evidence'])
    def test_rule_extension(self):
        s=runtime.taxonomy_summary();self.assertGreaterEqual(s['total'],161)
        from rc6 import taxonomy
        self.assertEqual(len(json.loads(taxonomy.EXTENSION.read_text())['entries']),5)
        for id in ['AL-46-COMPLEMENT','AL-46-RELATIVE','AL-46-SUBORDINATE','AL-46-SCOPE','AL-46-REPLAY']:
            r=runtime.resolve_alankar_rule(id)[0]
            self.assertTrue(all(r[k] for k in ('specification','implementation','dependencies','limitations','test_evidence')))
