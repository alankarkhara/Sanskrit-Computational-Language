"""Integration and interaction diagnostics, not independent Sanskrit judgments."""
import unittest
from unittest.mock import patch
from rc6 import runtime
from rc6.alankar48 import compile_composed,verify_composed,compile_document_v2,verify_document_v2
from rc6.clause_c5 import analyze_sanskrit
from rc6.clause_c4 import compound_report
from rc6.test_c4 import CAT,VOC
from rc6.test_cert47 import EN
EN_DOC={k:v for k,v in EN.items() if k!="language"}
from rc6.clause import Entity

CTX=dict(session='s',snapshot='v',entities=CAT)
RIGHT='sītā patram paṭhati'
CONNECTED='pustakaṃ rāmo na paṭhati'
GROUP='rāmaḥ sītā ca pustakam paṭhataḥ'
GEN='rāmaḥ sītāyāḥ pustakam paṭhati'
COMPOUND='rājapuruṣaḥ pustakam paṭhati'
def paired(a,b=RIGHT,x='yadi',y='tarhi'):return f'{x} {a}, {y} {b}.'
def opts(s,leaf,**kw):
    a=s.index(leaf);return {f'{a}:{a+len(leaf)}':kw}
def packet(s,language='sanskrit',context=None):return dict(source=s,language=language,context={} if context is None else context)

class Cert48(unittest.TestCase):
    def c(self,s,**kw):return compile_composed(s,**dict(CTX,**kw))
    def one(self,r):
        self.assertEqual(len(r['candidates']),1,r)
        return r['candidates'][0]['meaning']
    def test_connected_paired(self):
        for a in (CONNECTED,'pustakaṃrāmona paṭhati'):
            for x,y,op in [('yadi','tarhi','if_then'),('yadā','tadā','when_then'),('yasmāt','tasmāt','stated_reason'),('yadyapi','tathāpi','concessive_contrast')]:
                s=paired(a,x=x,y=y);r=self.c(s,leaf_options=opts(s,a,vocabulary=VOC))
                t=self.one(r);self.assertEqual(t['op'],op);self.assertTrue(r['wire'])
                self.assertEqual(t['args'][0]['meaning']['polarity'],'negative')
                seg=r['leaves'][0]['report']['segmentation']
                self.assertEqual(seg['readings'][0]['parts'],VOC)
                self.assertEqual(seg['readings'][0]['replay'],a)
    def test_group_distribution(self):
        s=paired(GROUP);ms=[]
        for d in ('collective','all_combinations'):
            r=self.c(s,leaf_options=opts(s,GROUP,distribution=d));self.assertTrue(r['wire'])
            m=self.one(r)['args'][0]['meaning'];ms.append(m)
            self.assertEqual(m['distribution'],d);self.assertEqual(len(m['group_roles']['karta']),2)
        self.assertNotEqual(ms[0],ms[1])
    def test_group_no_inference(self):
        r=self.c(paired(GROUP));self.assertFalse(r['candidates'])
        self.assertEqual(r['leaves'][0]['report']['reason'],'group_distribution_not_fixed_by_morphology')
        self.assertIsNone(r['wire'])
    def test_group_agreement(self):
        a=GROUP.replace('paṭhataḥ','paṭhati');s=paired(a)
        self.assertFalse(self.c(s,leaf_options=opts(s,a,distribution='collective'))['candidates'])
    def test_genitive_scope(self):
        s=paired(GEN)
        for relation in ('owner_of_object','associated_with_object'):
            r=self.c(s,leaf_options=opts(s,GEN,genitive_relation=relation))
            self.assertTrue(r['wire']);self.assertEqual(self.one(r)['args'][0]['meaning']['nominal_relation']['kind'],relation)
        self.assertIsNone(self.c(s)['wire'])
    def test_compound_in_subordinate(self):
        s=paired(COMPOUND);key=compound_report('rājapuruṣaḥ')['readings'][0]['id']
        r=self.c(s,leaf_options=opts(s,COMPOUND,compound_bindings={key:'rama'}))
        self.assertTrue(r['wire']);self.assertEqual(self.one(r)['args'][0]['meaning']['compound_relation']['entity_id'],'rama')
        self.assertIsNone(self.c(s,leaf_options=opts(s,COMPOUND,compound_bindings={key:'book'}))['wire'])
    def test_participle_in_subordinate(self):
        s=paired('rāmaḥ arjayan vasati');r=self.c(s)
        self.assertTrue(r['wire']);self.assertEqual(self.one(r)['args'][0]['meaning']['participial_relation']['kind'],'purpose_expressed_in_text')
    def test_locative_absolute_unresolved(self):
        s=paired('goṣu duhyamānāsu rāmaḥ gataḥ');r=self.c(s)
        self.assertIsNone(r['wire']);self.assertEqual(r['leaves'][0]['report']['status'],'needs_evidence')
    def test_nonfinite_interactions(self):
        for form,kind in [('paṭhitvā','prior_to'),('paṭhitum','purpose')]:
            s=paired(f'rāmaḥ pustakam {form} patram paṭhati')
            m=self.one(self.c(s))['args'][0]['meaning']
            self.assertEqual(m['event_relation']['kind'],kind);self.assertTrue(m['event_relation']['same_actor'])
    def test_nested_cross_profile(self):
        inner=paired(GROUP,CONNECTED)[:-1]
        s=paired('('+inner+')')
        o=opts(s,GROUP,distribution='collective')|opts(s,CONNECTED,vocabulary=VOC)
        r=self.c(s,leaf_options=o);self.assertTrue(r['wire'])
        t=self.one(r);self.assertEqual(t['args'][0]['op'],'if_then')
        self.assertEqual(t['args'][0]['args'][1]['meaning']['polarity'],'negative')
        for leaf in r['leaves']:
            x=leaf['span'];self.assertEqual(s[x['start']:x['end']],x['text'])
    def test_quote_embedded(self):
        s=paired('("sītā pustakam paṭhati" iti rāmaḥ vadati)')
        r=self.c(s);self.assertTrue(r['wire'])
        self.assertEqual(self.one(r)['args'][0]['construction']['embedded_truth'],'not_asserted_by_report_itself')
    def test_relative_force_propagates(self):
        s=paired('(yaḥ pustakam paṭhati, saḥ patram paṭhati)')
        r=self.c(s);self.assertEqual(len(r['candidates']),1)
        self.assertIn('relative_referent_and_quantificational_force',r['unresolved']);self.assertIsNone(r['wire'])
    def test_ambiguity_product(self):
        s=paired('rāmaḥ pustakam paṭhati','rāmaḥ pustakam paṭhati')
        es=CAT+[Entity('book2','document',('pustaka',),'test:another')]
        r=self.c(s,entities=es);self.assertEqual(len(r['candidates']),4);self.assertIsNone(r['wire'])
    def test_sandhi_no_parse_success_selection(self):
        a='pustakaṃrāmona paṭhati';s=paired(a)
        r=self.c(s,leaf_options=opts(s,a,vocabulary=VOC+['pustakaṃrāmona']))
        self.assertFalse(r['candidates']);self.assertEqual(r['leaves'][0]['report']['status'],'grammar_ambiguous')
    def test_no_omission_or_directive_operand(self):
        for a in ('rāmaḥ pustakam paṭhatu','unknown','rāmaḥ pustakam paṭhati extra'):
            r=self.c(paired(a));self.assertFalse(r['candidates']);self.assertEqual(len(r['leaves']),2)
    def test_bounds(self):
        with patch('rc6.alankar48.MAX_CANDIDATES',1):
            es=CAT+[Entity('book2','document',('pustaka',),'test:another')]
            self.assertFalse(self.c(paired('rāmaḥ pustakam paṭhati'),entities=es)['candidates'])
        with patch('rc6.alankar48.MAX_DEPTH',0):self.assertFalse(self.c(paired(RIGHT))['candidates'])
    def test_option_offsets(self):
        s=paired(CONNECTED)
        for o in [{'0:12':{'vocabulary':VOC}},{'abc':{'vocabulary':VOC}},opts(s,CONNECTED,unknown=True),opts(s,CONNECTED,vocabulary=None),opts(s,CONNECTED,participants={'speaker':'rama'}),opts(s,CONNECTED,vocabulary=VOC)|{'0:1':{'distribution':'collective'}}]:
            self.assertFalse(self.c(s,leaf_options=o)['candidates'])
    def test_precedence(self):
        for s in ['yadi '+RIGHT+', tarhi '+RIGHT+', tarhi '+RIGHT+'.','yadi '+RIGHT+', tarhi ('+RIGHT+'.','yadi "'+RIGHT+'" iti rāmaḥ vadati, tarhi '+RIGHT+'.']:
            self.assertFalse(self.c(s)['candidates'])
    def test_leaf_exact_inherited_meaning(self):
        s=paired(GROUP);o=opts(s,GROUP,distribution='collective')
        expected=analyze_sanskrit(GROUP,CAT,session='s',snapshot='v',distribution='collective')
        self.assertEqual(self.one(self.c(s,leaf_options=o))['args'][0]['meaning'],expected['candidates'][0]['meaning'])
    def test_replay(self):
        s=paired(CONNECTED);o=opts(s,CONNECTED,vocabulary=VOC)
        r=self.c(s,leaf_options=o);w=r['wire']
        self.assertIsNotNone(verify_composed(w,s,leaf_options=o,**CTX))
        for ctx in [dict(CTX,snapshot='new'),dict(CTX,entities=[])]:
            self.assertIsNone(verify_composed(w,s,leaf_options=o,**ctx))
        self.assertIsNone(verify_composed(w,s,**CTX))
        self.assertIsNone(verify_composed(w+' ',s,leaf_options=o,**CTX))
        self.assertIsNone(verify_composed(w,s.replace('tarhi','tadā'),leaf_options=o,**CTX))
    def test_review_only(self):
        r=self.c(paired(RIGHT))
        self.assertTrue(r['wire'])
        for key in ('authorized','executed','execution_eligible'):self.assertFalse(r[key])
    def test_document_route_composed(self):
        s=paired(CONNECTED);o=opts(s,CONNECTED,vocabulary=VOC);p=packet(s)
        r=compile_document_v2(p,leaf_options=o,**CTX);self.assertEqual(r['route'],'composed_review')
        self.assertTrue(r['wire'].startswith('SCL-E3 '))
        self.assertIsNotNone(verify_document_v2(r['wire'],p,leaf_options=o,**CTX))
        self.assertIsNone(verify_document_v2(r['wire'],p,**CTX))
        self.assertIsNone(runtime.compile_document(p,**CTX)['wire'])
    def test_document_route_E2(self):
        p=packet('Maya asks Jon to read the packet.','english')
        r=compile_document_v2(p,**EN_DOC);self.assertEqual(r['route'],'composed_review')
        self.assertTrue(r['wire'].startswith('SCL-E2 '));self.assertIsNotNone(verify_document_v2(r['wire'],p,**EN_DOC))
    def test_document_prior_route_preserved(self):
        p=packet('Maya reads the packet.','english')
        a=runtime.compile_document(p,**EN_DOC);b=compile_document_v2(p,**EN_DOC)
        self.assertTrue(a['wire']);self.assertEqual(a['wire'],b['wire']);self.assertEqual(a['route'],b['route'])
        self.assertIsNone(compile_document_v2(p,leaf_options={'0:1':{'distribution':'collective'}},**EN_DOC)['wire'])
    def test_document_context_and_competing_profile(self):
        p=packet('Maya asks Jon to read the packet.','english',{'unknown':True})
        self.assertIsNone(compile_document_v2(p,**EN_DOC)['wire'])
        p=packet('Maya says that Jon reads the packet.','english')
        r=compile_document_v2(p,**EN_DOC);self.assertIsNone(r['wire'])
        self.assertTrue(r['construction_review']['candidates'])
    def test_document_hybrid_legacy_preserved(self):
        from rc5.test_integrated import packet as legacy_packet
        p=legacy_packet('Have Rama read book at 2027-01-02T10:00:00Z. Discuss art.')
        r=compile_document_v2(p,session='s',snapshot='v')
        self.assertIsNone(r['wire']);self.assertEqual(r['legacy']['legacy_report']['mode'],'hybrid_scl')
    def test_document_ambiguous_E3_not_promoted(self):
        a='pustakaṃrāmona paṭhati';s=paired(a);o=opts(s,a,vocabulary=VOC+['pustakaṃrāmona'])
        r=compile_document_v2(packet(s),leaf_options=o,**CTX)
        self.assertIsNone(r['wire']);self.assertFalse(r['execution_eligible'])
    def test_two_option_scopes_distinct(self):
        s=paired(GROUP,GROUP)
        a=s.index(GROUP);b=s.rindex(GROUP)
        r=self.c(s,leaf_options={f'{a}:{a+len(GROUP)}':{'distribution':'collective'},
            f'{b}:{b+len(GROUP)}':{'distribution':'all_combinations'}})
        t=self.one(r)
        self.assertEqual([x['meaning']['distribution'] for x in t['args']],['collective','all_combinations'])
    def test_profile_interaction_grid(self):
        # Independently compose the inherited expected leaf meanings for 4x4
        # pairs across each established connective: 64 positive interactions.
        cases=[(RIGHT,{}),(GROUP,{'distribution':'collective'}),
            ('rāmaḥ arjayan vasati',{}),(GEN,{'genitive_relation':'associated_with_object'})]
        for x,y,op in [('yadi','tarhi','if_then'),('yadā','tadā','when_then'),
                       ('yasmāt','tasmāt','stated_reason'),('yadyapi','tathāpi','concessive_contrast')]:
            for a,ao in cases:
                for b,bo in cases:
                    s=paired(a,b,x,y);i=s.index(a);j=s.rindex(b)
                    options={}
                    if ao:options[f'{i}:{i+len(a)}']=ao
                    if bo:options[f'{j}:{j+len(b)}']=bo
                    r=self.c(s,leaf_options=options)
                    t=self.one(r);self.assertEqual(t['op'],op);self.assertTrue(r['wire'])
                    for node,src,kw in zip(t['args'],(a,b),(ao,bo)):
                        expected=analyze_sanskrit(src,CAT,session='s',snapshot='v',**kw)
                        self.assertEqual(node['meaning'],expected['candidates'][0]['meaning'])
    def test_runtime_exports_and_no_new_rules(self):
        self.assertIs(runtime.compile_composed,compile_composed)
        self.assertIs(runtime.verify_document_v2,verify_document_v2)
        self.assertEqual(runtime.taxonomy_summary()['total'],172)

if __name__=='__main__':unittest.main()
