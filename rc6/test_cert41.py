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
