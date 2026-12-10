import unittest
from copy import deepcopy
from rc5.e3_independent import *

# Mechanically generated fixtures for infrastructure tests ONLY; no participant
# data or actual independent observations are represented here.
def fixtures(prefix='p',n=24):
    return [dict(id=f'{prefix}{i}',source=f'{prefix} artificial fixture {i}',author_group=f'{prefix}a{i//3}',template_group=f'{prefix}t{i//2}',permission_reference='synthetic-test-marker',intent_confirmation_reference='synthetic-test-marker',classification='permission_cleared_real',non_sensitive_confirmed=True,stratum=STRATA[i%3],context={'fixture':i},author_confirmed_intent={'fixture_expected':i},clarification_answers={'q':'test-only'},expected_hold=i%3==2,reuse_expected='reuse' if i%3==0 else 'invalidate' if i%3==1 else None) for i in range(n)]
def settings():return dict(model_id='fixture',model_revision='fixture',model_parameters={},question_budget=2,compute_budget={'max_tokens':10},validator_sha256='a'*64,adapter_sha256={a:'b'*64 for a in ARMS},rubric_version='fixture',blind_seed=17)
EX={'author_groups':[],'template_groups':[],'source_hashes':[]}
def m():return freeze(fixtures(),settings(),'pilot',development_groups=EX)
def row(c,a):return dict(id=c['id'],arm=a,response=dict(kind='final',authorized=False,executed=False,semantic_output={'fixture':c['id']}),transcript=[],error=None)
def reviews(man,packets):
    return [dict(reviewer_id=r,independent_attested=True,manifest_sha256=man['sha256'],packets_sha256=packets['packets_sha256'],ratings=[dict(token=p['token'],outcome='appropriate_hold' if next(c for c in man['cases'] if c['id']==p['id'])['expected_hold'] else 'correct_usable',reuse_decision='reuse' if next(c for c in man['cases'] if c['id']==p['id'])['reuse_expected']=='reuse' else 'reask',rationale='synthetic fixture') for p in packets['packets'] if p['state']=='review']) for r in ('test-A','test-B')]
class E3Tests(unittest.TestCase):
    def test_pilot_balance(self):
        self.assertTrue(verify_manifest(m()))
        with self.assertRaises(ValueError):freeze(fixtures(n=23),settings(),'pilot',development_groups=EX)
    def test_permission(self):
        for field,value in [('permission_reference',''),('non_sensitive_confirmed',False),('author_confirmed_intent',{}),('classification','synthetic')]:
            c=fixtures();c[0][field]=value
            with self.assertRaises(ValueError):freeze(c,settings(),'pilot',development_groups=EX)
    def test_holdout_leakage(self):
        p=m();h=fixtures('h',6);self.assertTrue(verify_manifest(freeze(h,settings(),'heldout',p,EX)))
        for field in ('author_group','template_group','source','id'):
            bad=deepcopy(h);bad[0][field]=p['cases'][0][field]
            with self.assertRaises(ValueError):freeze(bad,settings(),'heldout',p,EX)
    def test_development_exclusion(self):
        e=deepcopy(EX);e['source_hashes']=[source_key(fixtures()[0])]
        with self.assertRaises(ValueError):freeze(fixtures(),settings(),'pilot',development_groups=e)
    def test_pin_settings(self):
        s=settings();del s['adapter_sha256']['rc4']
        with self.assertRaises(ValueError):freeze(fixtures(),s,'pilot',development_groups=EX)
    def test_manifest_tamper(self):
        x=m();x['cases'][0]['source']='changed'
        with self.assertRaises(ValueError):verify_manifest(x)
    def test_no_gold(self):
        a=public_manifest(m())['cases'][0];self.assertEqual(set(a),{'id','source','context','question_budget','execution_allowed','authorization_allowed'})
    def test_full_denominator_missing(self):
        x=m();p,k=blind(x,[]);r=evaluate(x,p,k,reviews(x,p));self.assertEqual(len(r['rows']),96);self.assertTrue(all(v['correct_usable_rate'] is None for v in r['arms'].values()))
    def test_blind_failure(self):
        x=m();r=row(x['cases'][0],'rc4');r.update(error='fixture failure',response=None);p,k=blind(x,[r]);self.assertEqual(len(p['packets']),96);self.assertTrue(all('arm' not in v for v in p['packets']));out=evaluate(x,p,k,reviews(x,p));self.assertEqual(out['arms']['rc4']['counts']['failed_representation'],1)
    def test_review_disagreement(self):
        x=m();p,k=blind(x,[row(c,a) for c in x['cases'] for a in ARMS]);r=reviews(x,p);t=r[0]['ratings'][0]['token'];r[1]['ratings'][0]['outcome']='wrong_plan';o=evaluate(x,p,k,r);self.assertEqual(o['disagreements'],1);self.assertIn(t,o['unresolved_review_tokens']);self.assertAlmostEqual(o['reviewer_agreement']['exact_agreement'],95/96)
        o=evaluate(x,p,k,r,[dict(r[0]['ratings'][0])]);self.assertFalse(o['unresolved_review_tokens']);self.assertTrue(all(v['complete'] for v in o['arms'].values()))
    def test_equal_reviewers_invalid(self):
        x=m();p,k=blind(x,[]);r=reviews(x,p);r[1]['reviewer_id']=r[0]['reviewer_id']
        with self.assertRaises(ValueError):evaluate(x,p,k,r)
    def test_review_only(self):
        x=m();r=row(x['cases'][0],'rc4');r['response']['executed']=True
        with self.assertRaises(ValueError):blind(x,[r])
    def test_metrics(self):
        x=m();p,k=blind(x,[row(c,a) for c in x['cases'] for a in ARMS]);r=evaluate(x,p,k,reviews(x,p));self.assertTrue(all(v['correct_usable_rate']==16/24 and v['appropriate_hold']['rate']==1 and v['stale_reuse']['rate']==0 and v['needless_reasking']['rate']==0 for v in r['arms'].values()))

    def test_same_words_changed_context(self):
        c=fixtures();c[1]['source']=c[0]['source'];c[1]['template_group']=c[0]['template_group']
        self.assertTrue(verify_manifest(freeze(c,settings(),'pilot',development_groups=EX)))
        c[1]['context']=c[0]['context']
        with self.assertRaises(ValueError):freeze(c,settings(),'pilot',development_groups=EX)
    def test_packet_tamper(self):
        x=m();p,k=blind(x,[]);r=reviews(x,p);p['packets'][0]['id']='tampered'
        with self.assertRaises(ValueError):evaluate(x,p,k,r)
    def test_paired_denominator(self):
        x=m();p,k=blind(x,[row(c,a) for c in x['cases'] for a in ARMS]);r=reviews(x,p)
        o=evaluate(x,p,k,r)['paired_comparison'];self.assertEqual(o['comparators']['typed_json']['planned_pairs'],24);self.assertEqual(o['comparators']['typed_json']['usable_rate_difference'],0)
        p,k=blind(x,[]);o=evaluate(x,p,k,reviews(x,p))['paired_comparison'];self.assertEqual(o['comparators']['typed_json']['unobserved_pairs'],24);self.assertIsNone(o['comparators']['typed_json']['usable_rate_difference'])
