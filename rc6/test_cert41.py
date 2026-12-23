"""CERT41 native contextual integration: alternatives, provenance and non-authority."""
import os
import unittest
from rc6.g3_clause import Grammar
from rc6.test_cert27_modality import BASE

TEMPORAL = dict(time='past',particle='ha',not_today=True,perceived=False,
    context='ordinary',expects_clause=False,recent=False,interrogative=False,
    later_muhurta=False)
ARGS = dict(root_id='01.0001',number='Eka',person='Prathama')

def grammar(deriver):
    g = Grammar.__new__(Grammar)
    g.d = deriver
    g.profile = 'cert41'
    return g

class Backend:
    def __init__(self, status, values):
        self.calls = []
        self.status, self.values = status, values
    def analyze_typed_context(self, domain, facts):
        self.calls.append((domain, facts))
        return dict(status=self.status,value=self.values,backend='native',
                    exhaustive=False,missing=[],trace=[])
    def derive(self, req):
        self.calls.append(req)
        return dict(status='derived',request=req)

class NativeComposition(unittest.TestCase):
    def test_branch_union_and_provenance(self):
        d = Backend('licensed',[dict(rule_id='3.3.163',license=['low','krtya']),
            dict(rule_id='3.3.164',license=['low','liN'])])
        r = grammar(d).derive_typed_modality(dict(BASE,sense='direction'),**ARGS)
        b = {x['candidate']:x for x in r['branches']}
        self.assertEqual(set(b),{'low','liN','krtya'})
        self.assertEqual(b['low']['rule_ids'],['3.3.163','3.3.164'])
        self.assertIsNone(b['krtya']['derivation'])
        self.assertEqual(len(d.calls),3)
        self.assertFalse(r['complete'] or r['exhaustive'] or r['authorized'] or r['executed'])
    def test_provisional_never_dispatches_morphology(self):
        d = Backend('provisional',[dict(rule_id='3.2.116',license=['laN','liw'])])
        r = grammar(d).derive_typed_temporal(dict(TEMPORAL,expects_clause=None),**ARGS)
        self.assertEqual(len(r['branches']),2)
        self.assertTrue(all(b['status']=='provisional' and b['derivation'] is None for b in r['branches']))
        self.assertFalse(r['realization_complete'])
        self.assertEqual(len(d.calls),1)
    def test_missing_and_unsupported_never_fall_back(self):
        for status in ('needs_evidence','unsupported','unsupported_request'):
            d = Backend(status,[])
            r = grammar(d).derive_typed_modality({},**ARGS)
            self.assertEqual(r['branches'],[])
            self.assertFalse(r['complete'])
            self.assertEqual(d.calls,[('modality',{})])
    def test_legacy_optional_flags_only_when_inapplicable(self):
        d = Backend('licensed',[dict(rule_id='3.3.5',license=['law','ordinary_future'])])
        facts=dict(time='future',particle='kadA',not_today=True,perceived=False,context='ordinary')
        r=grammar(d).derive_typed_temporal(facts,**ARGS)
        self.assertEqual(r['original_premises'],facts)
        self.assertEqual(set(r['inapplicable_premises']),{'expects_clause','recent','interrogative','later_muhurta'})
        self.assertEqual([b['status'] for b in r['branches']],['derived','unresolved'])
        d = Backend('needs_evidence',[])
        r=grammar(d).derive_typed_temporal(dict(facts,context='imperative_sense'),**ARGS)
        self.assertNotIn('later_muhurta',d.calls[0][1])
        self.assertFalse(r['branches'])
    def test_prohibition_unresolved(self):
        d = Backend('licensed',[dict(rule_id='3.3.175',license=['luN'])])
        r = grammar(d).derive_typed_modality(dict(BASE,sense='prohibition',particle='mA'),**ARGS)
        self.assertEqual(r['branches'][0]['status'],'unresolved')
        self.assertEqual(len(d.calls),1)
    def test_temporal_licensed_finite(self):
        d = Backend('licensed',[dict(rule_id='3.2.116',license=['laN','liw'])])
        r = grammar(d).derive_typed_temporal(TEMPORAL,**ARGS)
        self.assertEqual({b['derivation']['request']['lakara'] for b in r['branches']},{'Lan','Lit'})
        self.assertTrue(r['realization_complete'])
        self.assertFalse(r['exhaustive'])

@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class NativeEndToEnd(unittest.TestCase):
    def setUp(self):
        from rc6.native_clause_deriver import NativeClauseDeriver
        self.g = grammar(NativeClauseDeriver(os.environ['SCL_NATIVE_BINARY']))
    def test_native_modality(self):
        r = self.g.derive_typed_modality(dict(BASE,sense='disbelief'),**ARGS)
        self.assertEqual(r['license']['backend'],'native')
        self.assertEqual({b['candidate'] for b in r['branches']},{'liN','lfw'})
        self.assertTrue(r['complete'])
        self.assertFalse(r['exhaustive'])
    def test_native_temporal_and_unknown(self):
        r = self.g.derive_typed_temporal(TEMPORAL,**ARGS)
        self.assertEqual(r['license']['backend'],'native')
        self.assertEqual({b['candidate'] for b in r['branches']},{'laN','liw'})
        self.assertTrue(r['realization_complete'])
        missing = dict(TEMPORAL)
        del missing['perceived']
        r = self.g.derive_typed_temporal(missing,**ARGS)
        self.assertEqual(r['license']['status'],'needs_evidence')
        self.assertFalse(r['branches'])
        r = self.g.derive_typed_temporal(dict(TEMPORAL,expects_clause=None),**ARGS)
        self.assertEqual(r['license']['status'],'provisional')
        self.assertFalse(r['realization_complete'])

@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class ContextualNipatanas(unittest.TestCase):
    def test_semantically_scoped_lexical_stems(self):
        from rc6.native_backend import NativeBackend
        n = NativeBackend(os.environ['SCL_NATIVE_BINARY'])
        cases = [
            ('8.2.58',r'vi\dx~^','tudAdi','vitta_wealth_or_recognition','vitta'),
            ('8.2.59',r'Bi\di~^r','ruDAdi','bitta_shard','Bitta'),
            ('8.2.60','f\\','juhotyAdi','rna_debt','fRa'),
        ]
        for rule,root,gana,context,surface in cases:
            with self.subTest(rule=rule):
                request = dict(mode='krdanta',expression=f'(kft (:DAtu ({root} {gana})) kta)')
                r = n.derive(dict(request,scl_context=context))
                self.assertEqual(r['status'],'derived',r)
                self.assertEqual({v['surface_slp1'] for v in r['variants']},{surface})
                self.assertTrue(all(any(h['code']==rule for h in v['history']) for v in r['variants']))
                regular = n.derive(request)
                self.assertEqual(regular['status'],'derived')
                self.assertNotIn(surface,{v['surface_slp1'] for v in regular['variants']})
                wrong = n.derive(dict(mode='krdanta',expression='(kft (:DAtu (BU BvAdi)) kta)',scl_context=context))
                self.assertEqual(wrong['status'],'unsupported_request')
                wrong_affix = n.derive(dict(request,expression=request['expression'].replace(' kta)',' ktavatu)'),scl_context=context))
                self.assertEqual(wrong_affix['status'],'unsupported_request')

@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class Cert62ExplicitResearchContexts(unittest.TestCase):
    def setUp(self):
        from rc6.native_backend import NativeBackend
        self.native = NativeBackend(os.environ['SCL_NATIVE_BINARY'])

    def test_sandhi_profile_is_opt_in_and_fail_closed(self):
        request = dict(mode='sandhi', words=['agnicit','Sete'])
        normal = self.native.derive(request)
        research = self.native.derive(dict(request,scl_context='kasika_dental_sha_variants'))
        self.assertEqual(normal['status'],'derived',normal)
        self.assertEqual(research['status'],'derived',research)
        self.assertEqual({v['surface_slp1'] for v in normal['variants']},
                         {'agnicicCete','agnicicSete'})
        self.assertEqual({v['surface_slp1'] for v in research['variants']},
                         {'agnicicCete','agnicicSete','agnicitSete'})
        for words in [['vAk','Sete'], ['agnicit','cinoti']]:
            neg = self.native.derive(dict(request,words=words,scl_context='kasika_dental_sha_variants'))
            self.assertEqual(neg['status'],'unsupported_request',neg)
            self.assertFalse(neg['variants'])
        self.assertFalse(research['authorized'])
        self.assertFalse(research['executed'])

    def test_worship_context_and_wrong_root(self):
        for affix,form in [('kta','aYcita'),('ktvA','aYcitvA')]:
            request=dict(mode='krdanta',expression=f'(kft (:DAtu (ancu~ BvAdi)) {affix})',
                         scl_context='anc_worship')
            result=self.native.derive(request)
            self.assertEqual(result['status'],'derived',result)
            self.assertEqual({v['surface_slp1'] for v in result['variants']},{form})
            self.assertFalse(result['authorized'])
            self.assertFalse(result['executed'])
        wrong=self.native.derive(dict(mode='krdanta',expression='(kft (:DAtu (BU BvAdi)) kta)',
                                     scl_context='anc_worship'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)
        self.assertFalse(wrong['variants'])


@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class Cert63ExplicitGrammar(unittest.TestCase):
    def setUp(self):
        from rc6.native_backend import NativeBackend
        self.native = NativeBackend(os.environ['SCL_NATIVE_BINARY'])

    def test_kshi_contexts_and_precedence(self):
        request = dict(mode='krdanta',expression=r'(kft (:DAtu (kzi\ BvAdi)) kta)')
        for ctx, expected in [(None,{'kzita'}),('kshi_non_nyat',{'kzIRa'}),
                              ('kshi_curse_or_wretchedness',{'kzIRa','kzita'})]:
            query = dict(request)
            if ctx:
                query['scl_context'] = ctx
            result = self.native.derive(query)
            self.assertEqual(result['status'],'derived',result)
            self.assertEqual({v['surface_slp1'] for v in result['variants']},expected)
            for variant in result['variants']:
                if variant['surface_slp1']=='kzIRa':
                    rules = [h['code'] for h in variant['history']]
                    self.assertLess(rules.index('6.4.60' if ctx=='kshi_non_nyat' else '6.4.61'),
                                    rules.index('8.2.46'))
            self.assertFalse(result['authorized'])
            self.assertFalse(result['executed'])
        wrong = self.native.derive(dict(request,expression='(kft (:DAtu (BU BvAdi)) kta)',
                                       scl_context='kshi_non_nyat'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)
        self.assertFalse(wrong['variants'])

    def test_distributive_karaka_typed_derivation(self):
        for base,expected in [('dvi',{'dviSas'}), ('mAza',{'mAzaSas'}),('go',set())]:
            result = self.native.derive(dict(mode='taddhita',
                expression=f'(tadDita (:prAtipadika {base}) Sas (arTa distributive-karaka))'))
            self.assertEqual({v['surface_slp1'] for v in result['variants']},expected,result)
            self.assertFalse(result['authorized'])
            self.assertFalse(result['executed'])
            for variant in result['variants']:
                self.assertTrue(any(h['code']=='5.4.43' for h in variant['history']))


@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class Cert64ExplicitGrammar(unittest.TestCase):
    def setUp(self):
        from rc6.native_backend import NativeBackend
        self.native = NativeBackend(os.environ['SCL_NATIVE_BINARY'])

    def test_causative_scope_and_trace(self):
        expr = r'(tiN (:DAtu (pA\ BvAdi) (sanAdi Ric)) (Lat kartari Prathama Eka))'
        result = self.native.derive(dict(mode='tinanta',expression=expr,scl_context='causative_agent_benefit'))
        self.assertEqual(result['status'],'derived',result)
        self.assertEqual({v['surface_slp1'] for v in result['variants']},{'pAyayate'})
        for variant in result['variants']:
            rules = [h['code'] for h in variant['history']]
            self.assertLess(rules.index('1.3.89'),rules.index('1.3.74'))
        self.assertFalse(result['authorized'])
        self.assertFalse(result['executed'])
        wrong = self.native.derive(dict(mode='tinanta',expression=expr.replace('pA'+chr(92),'BU'),
                                       scl_context='causative_agent_benefit'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)

    def test_caksh_early_substitution(self):
        expr = r'(kft (:DAtu (ca\kzi~\N adAdi) (upasarga AN)) yat)'
        result = self.native.derive(dict(mode='krdanta',expression=expr,scl_context='caksh_ardhadhatuka'))
        self.assertEqual(result['status'],'derived',result)
        self.assertEqual({v['surface_slp1'] for v in result['variants']},{'AKyeya','AkSeya'})
        for variant in result['variants']:
            rules = [h['code'] for h in variant['history']]
            rule = '2.4.54' if '2.4.54' in rules else '2.4.54.1'
            self.assertLess(rules.index(rule),rules.index('3.1.97'))
        self.assertFalse(result['authorized'])
        self.assertFalse(result['executed'])
        wrong = self.native.derive(dict(mode='krdanta',expression='(kft (:DAtu (BU BvAdi)) yat)',
                                       scl_context='caksh_ardhadhatuka'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)

    def test_vid_gain_scope(self):
        expr = r'(kft (:DAtu (vi\dx~^ tudAdi)) kta)'
        result = self.native.derive(dict(mode='krdanta',expression=expr,scl_context='vitta_ordinary_gain'))
        self.assertEqual(result['status'],'derived',result)
        self.assertEqual({v['surface_slp1'] for v in result['variants']},{'vinna'})
        self.assertFalse(result['authorized'])
        self.assertFalse(result['executed'])
        wrong = self.native.derive(dict(mode='krdanta',expression='(kft (:DAtu (BU BvAdi)) kta)',
                                       scl_context='vitta_ordinary_gain'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)


@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class Cert65ExplicitMotion(unittest.TestCase):
    def test_motion_scope_and_wrong_root(self):
        from rc6.native_backend import NativeBackend
        native=NativeBackend(os.environ['SCL_NATIVE_BINARY'])
        for affix,forms in [('kta',{'akta','akna'}),('ktvA',{'aktvA','aYcitvA'})]:
            request=dict(mode='krdanta',expression=f'(kft (:DAtu (ancu~ BvAdi)) {affix})',
                         scl_context='anc_motion')
            result=native.derive(request)
            self.assertEqual(result['status'],'derived',result)
            self.assertEqual({v['surface_slp1'] for v in result['variants']},forms)
            self.assertFalse(result['authorized'])
            self.assertFalse(result['executed'])
            self.assertTrue(all(h['code'] not in {'7.2.53','6.4.30'}
                                for v in result['variants'] for h in v['history']))
        wrong=native.derive(dict(mode='krdanta',expression='(kft (:DAtu (BU BvAdi)) kta)',
                                 scl_context='anc_motion'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)
        self.assertFalse(wrong['variants'])


@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class Cert66ExplicitGrammar(unittest.TestCase):
    def test_effortless_agent_scope(self):
        from rc6.native_backend import NativeBackend
        native=NativeBackend(os.environ['SCL_NATIVE_BINARY'])
        expr=r'(kft (:DAtu (i\N adAdi) (upasarga aDi)) Satf)'
        result=native.derive(dict(mode='krdanta',expression=expr,scl_context='effortless_agent'))
        self.assertEqual(result['status'],'derived',result)
        self.assertEqual({v['surface_slp1'] for v in result['variants']},{'aDIyat'})
        self.assertTrue(all(any(h['code']=='3.2.130' for h in v['history']) for v in result['variants']))
        self.assertFalse(result['authorized'])
        self.assertFalse(result['executed'])
        wrong=native.derive(dict(mode='krdanta',expression='(kft (:DAtu (BU BvAdi)) Satf)',scl_context='effortless_agent'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)
        self.assertFalse(wrong['variants'])

    def test_reciprocal_jan_scope(self):
        from rc6.native_backend import NativeBackend
        native=NativeBackend(os.environ['SCL_NATIVE_BINARY'])
        expr='(tiN (:DAtu (jana~ juhotyAdi) (upasarga vi ati)) (Lat kartari Madhyama Eka))'
        result=native.derive(dict(mode='tinanta',expression=expr,scl_context='reciprocal_jan'))
        self.assertEqual(result['status'],'derived',result)
        self.assertEqual({v['surface_slp1'] for v in result['variants']},{'vyatijajYize'})
        self.assertFalse(result['authorized'])
        self.assertFalse(result['executed'])
        wrong=native.derive(dict(mode='tinanta',expression=expr.replace('vi ati','pra'),scl_context='reciprocal_jan'))
        self.assertEqual(wrong['status'],'unsupported_request',wrong)
        self.assertFalse(wrong['variants'])


@unittest.skipUnless(os.getenv('SCL_NATIVE_BINARY'),'native binary not available')
class Cert67ConstellationTime(unittest.TestCase):
    def test_explicit_constellation_time(self):
        from rc6.native_backend import NativeBackend
        native=NativeBackend(os.environ['SCL_NATIVE_BINARY'])
        for base,form in [('tizya','tEza'),('puzya','pOza')]:
            expr=f'(tadDita (:prAtipadika {base}) aR (arTa nakshatra-time))'
            r=native.derive(dict(mode='taddhita',expression=expr))
            self.assertEqual(r['status'],'derived',r)
            self.assertEqual({v['surface_slp1'] for v in r['variants']},{form})
            self.assertTrue(all({'4.2.3','6.4.149'}<={h['code'] for h in v['history']} for v in r['variants']))
            self.assertFalse(r['authorized'])
            self.assertFalse(r['executed'])
        r=native.derive(dict(mode='taddhita',expression='(tadDita (:prAtipadika go) aR (arTa nakshatra-time))'))
        self.assertFalse(r['variants'],r)
        self.assertFalse(r['authorized'])
        self.assertFalse(r['executed'])
