"""Source-profile separation, exact path and negative controls."""
import unittest
from copy import deepcopy
from unittest.mock import Mock
from rc6.sandhi_profiles import _review, expected_paths, KAUMUDI, KASIKA
from rc6.native_backend import REV
from rc6.review import fingerprint

WORDS=['agnicit','Sete']
def report(q):
    ps=expected_paths(q['words'],KAUMUDI)
    research='scl_context' in q
    if research:ps=list({p['surface']:p for p in ps+expected_paths(q['words'],KASIKA)}.values())
    vs=[]
    for p in ps:
        v=dict(surface_slp1=p['surface'],history=[dict(source='Ashtadhyayi',code=r,result_slp1=t) for r,t in p['steps']],
            rule_choices=[dict(rule=f'Ashtadhyayi("{r}")',decision=d) for r,d in p['choices'].items() if research or r!='8.4.40'])
        vs.append(dict(v,id=fingerprint(v)))
    return dict(schema='scl.rc6.native-derivation/1',source_revision=REV,request=q,
                status='derived',variants=vs,authorized=False,executed=False)

def surfaces(vs):return {v['surface_slp1'] for v in vs}
class Profiles(unittest.TestCase):
    def setUp(self):
        self.n=Mock();self.n.derive.side_effect=report
    def test_independent_model_exact(self):
        self.assertEqual({p['surface'] for p in expected_paths(WORDS,KASIKA)},{'agnicicCete','agnicitSete'})
        self.assertEqual({p['surface'] for p in expected_paths(WORDS,KAUMUDI)},{'agnicicCete','agnicicSete'})
    def test_two_profiles_union(self):
        r=_review(self.n,WORDS)
        self.assertEqual(r['status'],'clarification_required')
        self.assertEqual(r['selected_candidates'],[])
        self.assertEqual(surfaces(r['native_research']['variants']),{'agnicicCete','agnicicSete','agnicitSete'})
        self.assertTrue(r['exhaustive_within_model'])
        self.assertFalse(r['global_exhaustiveness'])
    def test_explicit_selection_preserves_other(self):
        for p,forms in [(KASIKA,{'agnicicCete','agnicitSete'}),(KAUMUDI,{'agnicicCete','agnicicSete'})]:
            r=_review(self.n,WORDS,p)
            self.assertEqual(r['status'],'bounded_profile_verified')
            self.assertEqual(surfaces(r['selected_candidates']),forms)
            self.assertEqual(len(r['profiles']),2)
            self.assertEqual(len(r['native_research']['variants']),3)
    def test_no_overgeneralized_kasika(self):
        self.assertEqual(_review(self.n,['tat','SivaH'],KASIKA)['status'],'unsupported_profile')
        self.n.derive.assert_not_called()
    def test_productive_kaumudi(self):
        for w in (['tat','SivaH'],['tad','Sete'],['etat','SyenaH']):
            self.assertEqual(_review(self.n,w,KAUMUDI)['status'],'bounded_profile_verified')
    def test_scope_guards(self):
        for w in (['tat','Slokena'],['tat','carati'],['vAk','Sete'],['ant','Sete'],['tat','S'],['tat','SivaH','iti'],['tat','Siva H'],['tat','Sivas']):
            self.assertEqual(_review(self.n,w,KAUMUDI)['status'],'unsupported_scope')
        self.n.derive.assert_not_called()
    def mutate(self,action):
        def fn(q):
            a=report(q);action(a)
            for v in a['variants']:v['id']=fingerprint({k:x for k,x in v.items() if k!='id'})
            return a
        self.n.derive.side_effect=fn
        r=_review(self.n,WORDS,KASIKA)
        self.assertEqual(r['status'],'blocked')
        self.assertEqual(r['selected_candidates'],[])
    def test_missing_variant(self):self.mutate(lambda a:a['variants'].pop())
    def test_duplicate_variant(self):self.mutate(lambda a:a['variants'].append(deepcopy(a['variants'][0])))
    def test_state_disagreement(self):self.mutate(lambda a:a['variants'][0]['history'][1].update(result_slp1=['fake','Sete']))
    def test_precedence(self):self.mutate(lambda a:a['variants'][0]['history'].reverse())
    def test_decision_disagreement(self):self.mutate(lambda a:a['variants'][0]['rule_choices'][0].update(decision='Decline'))
    def test_source_disagreement(self):self.mutate(lambda a:a['variants'][0]['history'][1].update(source='Kashika'))
    def test_research_report_missing_third(self):
        def action(a):
            if 'scl_context' in a['request']:a['variants'].pop()
        self.mutate(action)
    def test_no_authority(self):
        r=_review(self.n,WORDS,KASIKA)
        for k in ('authorized','executed','global_exhaustiveness','independently_approved','normative_authorized'):self.assertIs(r[k],False)
    def test_legacy_api_identity(self):
        from rc6 import runtime
        from rc5 import runtime as old
        for name in old.__all__:self.assertIs(getattr(runtime,name),getattr(old,name))
        self.assertTrue(callable(runtime.analyze_sandhi_profiles))
