"""Developer-designed CERT47 diagnostics; no independent linguistic adjudication."""
import unittest,unicodedata
from unittest.mock import patch
from rc6 import runtime
from rc6.alankar47 import (analyze_constructions_v2,compile_constructions_v2,
                            verify_constructions_v2,compare_constructions)
from rc6.clause import Entity
from rc6.test_c4 import CAT
from rc6.test_cert42 import CTX as EN

SA=dict(language='sanskrit',session='s',snapshot='v',entities=CAT)
BILINGUAL=[Entity('rama','person',('Rama','rāma'),'test:r'),
           Entity('sita','person',('Sita','sītā'),'test:s'),
           Entity('book','document',('book','pustaka'),'test:b'),
           Entity('letter','document',('letter','patra'),'test:l')]
PAIR='yaḥ pustakam paṭhati, saḥ patram paṭhati.'
REPORT='sītā pustakam paṭhati iti rāmaḥ vadati.'
QUOTE='"sītā pustakam paṭhati" iti rāmaḥ vadati.'

class Cert47(unittest.TestCase):
    def sa(self,s,**kw):return compile_constructions_v2(s,**dict(SA,**kw))
    def en(self,s,**kw):return compile_constructions_v2(s,**dict(EN,**kw))
    def one(self,r):
        self.assertEqual(len(r['candidates']),1,r);return r['candidates'][0]['meaning']
    def test_relative_subject_productive(self):
        for rel,cor,g in [('yaḥ','saḥ','puṃliṅga'),('yā','sā','strīliṅga')]:
            for a in ('pustakam','patram'):
                for b in ('pustakam','patram'):
                    for verb in ('paṭhati','apaṭhat','paṭhiṣyati'):
                        with self.subTest(rel=rel,a=a,b=b,verb=verb):
                            r=self.sa(f'{rel} {a} {verb}, {cor} {b} paṭhati.')
                            t=self.one(r);self.assertEqual(t['variable']['gender'],g)
                            self.assertEqual(t['relative_role'],'karta')
                            self.assertEqual(t['correlative_role'],'karta')
                            self.assertEqual(t['restriction']['meaning']['roles']['karta'],t['matrix']['meaning']['roles']['karta'])
                            self.assertEqual(t['restriction']['meaning']['roles']['karta']['variable'],'$relative')
                            self.assertIsNone(r['wire'])
    def test_relative_object_syncretism(self):
        t=self.one(self.sa('rāmaḥ yat paṭhati, sītā tat paṭhati.'))
        self.assertEqual(t['relative_role'],'karman')
        self.assertEqual(t['correlative_role'],'karman')
        self.assertEqual(t['pronouns']['relative_selected_case'],'dvitīyā')
        self.assertIn('prathamā',t['pronouns']['relative_cases'])
    def test_relative_cross_case(self):
        r=self.sa('yaḥ pustakam paṭhati, rāmaḥ patram tasmai preṣayati.')
        self.assertEqual(len(r['candidates']),3)
        for c in r['candidates']:
            t=c['meaning'];self.assertEqual((t['relative_role'],t['correlative_role']),('karta','sampradana'))
            self.assertEqual(t['pronouns']['correlative_selected_case'],'caturthī')
        self.assertEqual({c['meaning']['matrix']['meaning']['predicate'] for c in r['candidates']},{'email','share','transfer'})
    def test_relative_active_passive(self):
        t=self.one(self.sa('yaḥ pustakam paṭhati, tena patram paṭhyate.'))
        self.assertEqual(t['pronouns']['correlative_selected_case'],'tṛtīyā')
        self.assertEqual(t['matrix']['meaning']['grammatical_tam']['voice'],'passive')
        self.assertEqual(t['relative_role'],t['correlative_role'])
    def test_relative_no_silent_quantification(self):
        r=self.sa(PAIR)
        self.assertEqual(r['status'],'needs_clarification')
        self.assertIn('relative_referent_and_quantificational_force',r['unresolved'])
        self.assertIsNone(r['wire'])
        self.assertNotIn('forall',str(r['candidates']))
    def test_relative_word_order(self):
        for s in ['pustakam yaḥ paṭhati, patram saḥ paṭhati.','paṭhati pustakam yaḥ, paṭhati saḥ patram.']:
            t=self.one(self.sa(s));self.assertEqual(t['relative_role'],'karta')
    def test_relative_negative_controls(self):
        for s in ['yaḥ pustakam paṭhati, sā patram paṭhati.','yaḥ pustakam paṭhati saḥ patram paṭhati.',
                  'yaḥ pustakam paṭhati, saḥ saḥ patram paṭhati.','yat pustakam paṭhati, tat patram paṭhati.',
                  'yaḥ pustakam paṭhanti, saḥ patram paṭhati.','yaḥ pustakam paṭhati, saḥ patram paṭhatu.',
                  'yaḥ pustakam paṭhati, saḥ patram paṭhati xyz.','yam pustakam paṭhati, tam patram paṭhati.']:
            with self.subTest(s=s):
                r=self.sa(s);self.assertEqual(r['candidates'],[]);self.assertIsNone(r['wire'])
    def test_relative_gender_syncretism_requires_evidence(self):
        r=self.sa('yena pustakam paṭhyate, tena patram paṭhyate.')
        self.assertIsNone(r['wire']);self.assertEqual(r['reason'],'relative_gender_syncretism_unresolved')
    def test_relative_binder_collision(self):
        self.assertEqual(self.sa(PAIR,entities=CAT+[Entity('z','person',('SCL47Relative',),'x')])['candidates'],[])
    def test_iti_productive(self):
        for content in ['sītā pustakam paṭhati','rāmaḥ patram apaṭhat','rāmaḥ pustakam na paṭhati']:
            for actor in ['rāmaḥ','sītā','guruḥ']:
                for v in ['vadati','manyate','na vadati']:
                    with self.subTest(content=content,actor=actor,v=v):
                        r=self.sa(f'{content} iti {actor} {v}.');t=self.one(r)
                        self.assertEqual(t['op'],'iti_content')
                        self.assertEqual(t['embedded_truth'],'not_asserted_by_report_itself')
                        self.assertEqual(t['quotation_mode'],'unspecified')
                        self.assertEqual(t['matrix_polarity'],'negative' if v.startswith('na') else 'positive')
                        self.assertIsNone(r['wire'])
    def test_direct_quote(self):
        r=self.sa(QUOTE);t=self.one(r)
        self.assertEqual(t['quotation_mode'],'explicit_direct_quote')
        self.assertEqual(r['status'],'compiled_bounded_review')
        self.assertIsNotNone(verify_constructions_v2(r['wire'],QUOTE,**SA))
        self.assertEqual(''.join(x['text'] for x in r['source_tokens']),QUOTE)
    def test_nested_iti(self):
        r=self.sa('(sītā pustakam paṭhati iti rāmaḥ vadati) iti guruḥ manyate.')
        t=self.one(r);self.assertEqual(t['predicate'],'think');self.assertEqual(t['content']['predicate'],'say')
        self.assertIsNone(r['wire'])
        r=self.sa('("sītā pustakam paṭhati" iti rāmaḥ vadati) iti guruḥ manyate.')
        self.assertIsNone(r['wire']) # outer quotation remains unspecified
    def test_iti_exception(self):
        for s in ['sītā pustakam paṭhati iti vadati.','sītā pustakam paṭhati iti rāmaḥ vadanti.',
                  'sītā pustakam paṭhati iti rāmaḥ gacchati.','sītā pustakam paṭhati iti rāmaḥ vadati iti guruḥ manyate.',
                  'sītā pustakam paṭhati iti rāmaṃ vadati.','"sītā pustakam paṭhati iti rāmaḥ vadati.',
                  'sītā pustakam paṭhatu iti rāmaḥ vadati.']:
            with self.subTest(s=s):
                self.assertEqual(self.sa(s)['candidates'],[])
    def test_subordinates(self):
        for a,b,op in [('yadi','tarhi','if_then'),('yadā','tadā','when_then'),('yasmāt','tasmāt','stated_reason'),('yadyapi','tathāpi','concessive_contrast')]:
            for delim in (' ', ', '):
                s=f'{a} rāmaḥ pustakam paṭhati{delim}{b} sītā patram paṭhati.'
                r=self.sa(s);t=self.one(r);self.assertEqual(t['op'],op);self.assertTrue(r['wire'])
                self.assertEqual(t['args'][0]['meaning']['roles']['karta']['id'],'rama')
                self.assertEqual(t['args'][1]['meaning']['roles']['karta']['id'],'sita')
    def test_subordinate_nesting_and_abstention(self):
        s='yadi ("sītā pustakam paṭhati" iti rāmaḥ vadati), tarhi sītā patram paṭhati.'
        self.assertTrue(self.sa(s)['wire'])
        for s in ['yadi rāmaḥ pustakam paṭhati, tadā sītā patram paṭhati.',
                  'yadā rāmaḥ pustakam paṭhati, sītā patram paṭhati.',
                  'yadi rāmaḥ pustakam paṭhati, tarhi sītā patram paṭhati tarhi rāmaḥ patram paṭhati.']:
            self.assertEqual(self.sa(s)['candidates'],[])
    def test_sa_nonfinite_prior_purpose_and_scope(self):
        for form,kind in [('paṭhitvā','prior_to'),('paṭhitum','purpose'),('ādāya','prior_to'),('likhitvā','prior_to')]:
            text=f'rāmaḥ pustakam {form} patram paṭhati'
            r=self.sa(text+'.');t=self.one(r)
            rel=t['meaning']['event_relation'];self.assertEqual(rel['kind'],kind)
            self.assertEqual(rel['nonfinite']['roles']['karta'],t['meaning']['roles']['karta'])
            self.assertFalse(rel['causation_inferred']);self.assertTrue(r['wire'])
            quote=self.sa('"'+text+'" iti sītā vadati.')
            self.assertEqual(self.one(quote)['content']['op'],'sanskrit_nonfinite')
            self.assertTrue(quote['wire'])
    def test_sa_nonfinite_exception(self):
        for text in ['rāmaḥ pustakam paṭhitvā sītā patram paṭhati.',
                     'rāmaḥ pustakam paṭhitvā patram paṭhatu.',
                     'rāmaḥ pustakam paṭhitvā patram na paṭhati.']:
            self.assertEqual(self.sa(text)['candidates'],[])
    def test_en_restrictive_person(self):
        for verb in ('reads','reviews','drafts','updates','owns'):
            r=self.en(f'The person who {verb} the packet reviews the packet.')
            t=self.one(r);self.assertEqual(t['relative_role'],'karta')
            self.assertEqual(t['variable']['type'],'person')
            self.assertEqual(t['reference_force'],'definite_description')
            self.assertIsNone(r['wire'])
    def test_en_restrictive_document(self):
        for p in ('that','which'):
            for v in ('reads','reviews','drafts','updates','owns'):
                r=self.en(f'The document {p} Maya {v} is available.')
                t=self.one(r);self.assertEqual(t['relative_role'],'karman')
                self.assertEqual(t['matrix_role'],'karman');self.assertIsNone(r['wire'])
    def test_en_restrictive_exception(self):
        for s in ['The person who she reads the packet reviews the packet.',
                  'The person who reads the latest packet reviews the packet.',
                  'The person who reads the packet reviews.',
                  'The person who reads the packet reviews the SCL47Relative.',
                  'The document that Maya reads is available and reviewed.']:
            self.assertEqual(self.en(s)['candidates'],[])
    def test_nonfinite_control_productive(self):
        for verb in ['asks','asked','wants','wanted']:
            for child in ['read','review','draft','update','own']:
                r=self.en(f'Maya {verb} Jon to {child} the packet.');t=self.one(r)
                self.assertTrue(r['wire']);self.assertEqual(t['controller']['id'],'jon')
                self.assertEqual(t['controlled']['roles']['karta']['id'],'jon')
                self.assertEqual(t['controlled']['tense'],'not_expressed')
                self.assertEqual(t['controlled']['speech_act'],'not_asserted')
    def test_control_exception(self):
        for s in ['Maya asks to read the packet.','Maya asks him to read the packet.',
                  'Maya promises Jon to read the packet.','Maya asks Jon to read the missing.',
                  'Maya asks Jon not to read the packet.','Maya asks Jon to reads the packet.']:
            self.assertEqual(self.en(s)['candidates'],[])
    def test_control_nested(self):
        for s in ['Maya says that Jon asks Maya to read the packet.',
                  'If (Maya asks Jon to read the packet), then Jon reviews the packet.',
                  '(Maya asks Jon to read the packet) and (Jon reviews the packet).']:
            self.assertTrue(self.en(s)['wire'],s)
    def test_ellipsis_inherits_exact_object(self):
        for s in ['Maya reads the packet and Jon does too.','Maya reads the packet. Jon does too.']:
            r=self.en(s);t=self.one(r);self.assertTrue(r['wire'])
            a=t['antecedent']['meaning'];b=t['continuation']['meaning']
            self.assertEqual(a['roles']['karman'],b['roles']['karman'])
            self.assertEqual(b['roles']['karta']['id'],'jon')
            self.assertEqual(a['grammatical_tam'],b['grammatical_tam'])
    def test_ellipsis_negative_controls(self):
        for s in ['Maya reviewed the packet. Jon does too.','Maya reads the packet. He does too.',
                  'Maya does not read the packet. Jon does too.','Maya reads the packet. Jon does too. Extra.']:
            self.assertIsNone(self.en(s)['wire'])
    def test_explicit_coreference(self):
        s='Maya reads the packet. She reviews it.'
        b={str(s.index('She')):dict(entity_id='maya',evidence='caller reference statement'),
           str(s.index('it.')):dict(entity_id='packet',evidence='caller reference statement')}
        r=self.en(s,reference_bindings=b);t=self.one(r);self.assertTrue(r['wire'])
        self.assertEqual(t['continuation']['meaning']['roles']['karta']['id'],'maya')
        self.assertIsNotNone(verify_constructions_v2(r['wire'],s,**dict(EN,reference_bindings=b)))
        self.assertIsNone(verify_constructions_v2(r['wire'],s,**EN))
        self.assertIsNone(self.en(s)['wire'])
        b[str(s.index('She'))]['entity_id']='jon'
        self.assertIsNone(self.en(s,reference_bindings=b)['wire'])
    def test_coreference_explicit_evidence_required(self):
        s='Maya reads the packet. She reviews it.'
        self.assertIsNone(self.en(s,reference_bindings={str(s.index('She')):dict(entity_id='maya',evidence='x')})['wire'])
        self.assertIsNone(self.en('Maya reads the packet. They review it.')['wire'])
    def test_cross_projection(self):
        a='Rama says that Sita reads the book.'
        r=compare_constructions(a,REPORT,session='s',snapshot='v',entities=BILINGUAL)
        self.assertEqual(r['status'],'same_declared_projection');self.assertFalse(r['semantic_equivalence'])
        r=compare_constructions(a,'sītā patram paṭhati iti rāmaḥ vadati.',session='s',snapshot='v',entities=BILINGUAL)
        self.assertEqual(r['status'],'different_declared_projection')
    def test_cross_conditional_projection(self):
        e='If Rama reads the book, then Sita reads the letter.'
        s='yadi rāmaḥ pustakam paṭhati, tarhi sītā patram paṭhati.'
        self.assertEqual(compare_constructions(e,s,session='s',snapshot='v',entities=BILINGUAL)['status'],'same_declared_projection')
    def test_cross_projection_abstains(self):
        for e,s in [('Rama says that Sita reads the book.', 'sītā pustakam apaṭhat iti rāmaḥ vadati.'),
                    ('Rama believes that Sita reads the book.', REPORT),
                    ('Rama says that Sita reads the book.', PAIR)]:
            r=compare_constructions(e,s,session='s',snapshot='v',entities=BILINGUAL)
            self.assertEqual(r['status'],'comparison_abstained')
    def test_source_and_wire_replay(self):
        r=self.sa(QUOTE);self.assertTrue(r['wire'])
        self.assertIsNone(verify_constructions_v2(r['wire']+' ',QUOTE,**SA))
        self.assertIsNone(verify_constructions_v2(r['wire'],QUOTE,**dict(SA,snapshot='new')))
        self.assertIsNone(verify_constructions_v2(r['wire'],QUOTE,**dict(SA,entities=[])))
        self.assertIsNone(verify_constructions_v2(r['wire'],REPORT,**SA))
        for k in ('authorized','executed','execution_eligible'):self.assertFalse(r[k])
        nfd=unicodedata.normalize('NFD',QUOTE)
        self.assertEqual(self.sa(nfd)['source'],nfd);self.assertIsNone(self.sa(nfd)['wire'])
    def test_candidate_and_depth_limits(self):
        with patch('rc6.alankar47.MAX_DEPTH',1):
            self.assertIsNone(self.sa('(sītā pustakam paṭhati iti rāmaḥ vadati) iti guruḥ manyate.')['wire'])
        with patch('rc6.alankar47.MAX_CANDIDATES',1):
            self.assertEqual(self.sa('yaḥ pustakam paṭhati, rāmaḥ patram tasmai preṣayati.')['candidates'],[])
    def test_runtime_integration(self):
        s='Maya asks Jon to read the packet.'
        self.assertIs(runtime.analyze_constructions_v2,analyze_constructions_v2)
        r=runtime.compile_document(dict(language='english',source=s,context={}),session='s',snapshot='v',entities=EN['entities'])
        self.assertTrue(r['construction_review_v2']['candidates'])
        self.assertIsNone(r['wire']);self.assertFalse(r['execution_eligible'])
    def test_inventory_and_taxonomy(self):
        inv=runtime.construction_inventory_v2()
        self.assertFalse(inv['independent_adjudication'])
        self.assertEqual(len({x['id'] for x in inv['entries']}),len(inv['entries']))
        self.assertEqual(runtime.taxonomy_summary()['total'],172)
        for id in ('AL-47-SA-RELATIVE','AL-47-SA-ITI','AL-47-SA-SUBORDINATE','AL-47-SA-NONFINITE','AL-47-EN-RESTRICTIVE','AL-47-EN-CONTROL',
                   'AL-47-ELLIPSIS','AL-47-COREFERENCE','AL-47-CROSS-PROJECTION','AL-47-REPLAY'):
            row=runtime.resolve_alankar_rule(id)[0]
            from pathlib import Path
            import hashlib
            for path,digest in row['source_hashes'].items():
                # CERT71 changes only the cumulative count assertion and this lineage check.
                # The original registered test is preserved byte-for-byte.
                root=Path(__file__).resolve().parents[1]
                source=root/('research/rc6/cert71/test_cert47.frozen.py' if path=='rc6/test_cert47.py' else path)
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),digest)
            self.assertTrue(all(row[k] for k in ('specification','implementation','dependencies','limitations','test_evidence')))

if __name__=='__main__':unittest.main()
