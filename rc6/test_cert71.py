"""CERT71 source review invariants, independent of optional native executable."""
import unittest
from copy import deepcopy
from unittest.mock import Mock
from rc6 import runtime
from rc6.source_variants import _review, _scope, SAM, SHYAI, VID, ATTESTED
from rc6.native_backend import REV
from rc6.review import fingerprint

def v(surface,*rules):
    a=dict(surface_slp1=surface,history=[dict(source=r[0],code=r[1]) if isinstance(r,tuple) else dict(source='Ashtadhyayi',code=r) for r in rules])
    return dict(a,id=fingerprint(a))
def report(q,vs):
    return dict(schema='scl.rc6.native-derivation/1',source_revision=REV,
                request=q,status='derived',variants=vs,authorized=False,executed=False)
def branchset(r,label):
    return {v['surface_slp1'] for b in r['branches'] if b['label']==label for v in b['variants']}

class SourceReview(unittest.TestCase):
    def setUp(self):
        self.sam=dict(mode='tinanta',expression=sorted(SAM)[0],dhatu_pada='Atmanepada')
        self.sh=dict(mode='krdanta',expression=next(k for k,p in SHYAI.items() if p))
        self.vid=dict(mode='krdanta',expression=VID)
        self.sha=dict(mode='sandhi',words=['agnicit','Sete'])
        self.n=Mock()
        self.n.derive.side_effect=self.derive
    def derive(self,q):
        c=q.get('scl_context')
        if q['mode']=='tinanta':
            vs=[v('a',('Dhatupatha','01.0938'),'6.4.62'),v('b',('Dhatupatha','01.0938')),
                v('c',('Dhatupatha','01.0934'),'6.4.62'),v('d',('Dhatupatha','01.0934'))]
        elif q['mode']=='sandhi':
            vs=[v('agnicicCete','8.4.40','8.4.63'),v('agnicicSete','8.4.40')]
            if c:vs.append(v('agnicitSete','8.4.55'))
        elif q['expression']==VID:
            vs={'vitta_ordinary_gain':[v('vinna','7.2.15',('Kashika','8.2.58'),'8.2.42')],
                'vitta_wealth_or_recognition':[v('vitta','8.2.58')]}.get(c,[v('vidita','7.2.35'),v('vinna','8.2.42')])
        else:
            vs={'shyai_non_contact':[v('pratiSIna','6.1.25','8.2.47')],
                'shyai_contact':[v('pratiSIta','6.1.25')]}.get(c,[v('pratiSyAna','8.2.43')])
        return report(q,vs)
    def test_source_scope_exact(self):
        for q in [self.sam,self.sh,self.vid,self.sha]:self.assertIsNotNone(_scope(q))
        for q in [dict(self.sam,extra=True),dict(self.vid,expression=VID+' '),dict(self.sha,words=['agnicit','X']),dict(self.vid,scl_context='vitta_ordinary_gain')]:self.assertIsNone(_scope(q))
    def test_sam_partition(self):
        r=_review(self.n,self.sam)
        self.assertEqual(r['status'],'clarification_required')
        self.assertEqual(branchset(r,'darshana'),{'a','b'})
        self.assertEqual(branchset(r,'non_darshana'),{'c','d'})
        self.assertEqual(r['selected_candidates'],[])
        self.assertEqual(len(r['legacy']['variants']),4)
    def test_sam_explicit(self):
        for context,wanted in [('darshana',{'a','b'}),('non_darshana',{'c','d'})]:
            r=_review(self.n,self.sam,context)
            self.assertEqual({v['surface_slp1'] for v in r['selected_candidates']},wanted)
            self.assertEqual(r['status'],'bounded_context_review')
            self.assertEqual(len(r['legacy']['variants']),4)
    def test_sam_missing_dp(self):
        a=self.derive(self.sam);a['variants'][0]=v('a','6.4.62')
        self.n.derive.side_effect=None;self.n.derive.return_value=a
        self.assertEqual(_review(self.n,self.sam)['status'],'blocked')
    def test_sam_missing_option(self):
        a=self.derive(self.sam);a['variants'].pop(1)
        self.n.derive.side_effect=None;self.n.derive.return_value=a
        self.assertEqual(_review(self.n,self.sam)['status'],'blocked')
    def test_shyai_disease(self):
        r=_review(self.n,self.sh,'disease')
        self.assertEqual(branchset(r,'disease'),{'pratiSIna'})
        self.assertEqual(branchset(r,'prefixed_contact_experiment'),{'pratiSIta'})
        self.assertEqual(r['branches'][1]['status'],'held')
        self.assertEqual(r['legacy']['variants'][0]['surface_slp1'],'pratiSyAna')
    def test_shyai_prefixed_contact_not_promoted(self):
        self.assertEqual(_review(self.n,self.sh,'contact')['status'],'unsupported_context')
        self.n.derive.assert_not_called()
    def test_shyai_precedence(self):
        f=self.derive
        self.n.derive.side_effect=lambda q:report(q,[v('pratiSIna','8.2.47','6.1.25')]) if q.get('scl_context')=='shyai_non_contact' else f(q)
        self.assertEqual(_review(self.n,self.sh)['status'],'blocked')
    def test_vid_union_and_legacy(self):
        r=_review(self.n,self.vid)
        self.assertEqual(branchset(r,'ordinary_gain'),{'vinna'})
        self.assertEqual(branchset(r,'wealth_or_recognition'),{'vitta'})
        self.assertEqual({v['surface_slp1'] for v in r['legacy']['variants']},{'vinna','vidita'})
        self.assertEqual(r['selected_candidates'],[])
    def test_vid_commentary_provenance(self):
        f=self.derive
        self.n.derive.side_effect=lambda q:report(q,[v('vinna','7.2.15','8.2.58','8.2.42')]) if q.get('scl_context')=='vitta_ordinary_gain' else f(q)
        self.assertEqual(_review(self.n,self.vid)['status'],'blocked')
    def test_sha_profiles(self):
        for p,count in [('kasika_attested_examples',2),('research_generated',3)]:
            r=_review(self.n,self.sha,profile=p)
            self.assertEqual(len(r['profile_candidates']),count)
            self.assertEqual(branchset(r,'additional_generated'),{'agnicicSete'})
            self.assertFalse(r['exhaustive']);self.assertEqual(r['selected_candidates'],[])
    def test_sha_missing_source_form(self):
        self.n.derive.side_effect=lambda q:report(q,[v('agnicicCete','8.4.40','8.4.63'),v('agnicicSete','8.4.40')])
        self.assertEqual(_review(self.n,self.sha)['status'],'blocked')
    def test_bad_native_envelope(self):
        a=self.derive(self.sam);a['authorized']=True
        self.n.derive.side_effect=None;self.n.derive.return_value=a
        self.assertEqual(_review(self.n,self.sam)['status'],'blocked')
    def test_tampered_candidate(self):
        a=self.derive(self.sam);a['variants'][0]['surface_slp1']='fabricated'
        self.n.derive.side_effect=None;self.n.derive.return_value=a
        self.assertEqual(_review(self.n,self.sam)['status'],'blocked')
    def test_no_escalation(self):
        for q in (self.sam,self.sh,self.vid,self.sha):
            r=_review(self.n,q)
            for k in ('authorized','executed','normative_authorized','independently_approved','exhaustive'):self.assertIs(r[k],False)
    def test_invalid_context_and_wrong_profile(self):
        for q,c,p in [(self.sam,'unknown',None),(self.sha,'darshana',None),(self.vid,None,'research_generated')]:
            self.assertEqual(_review(self.n,q,c,p)['status'],'unsupported_context')
        self.n.derive.assert_not_called()
    def test_public_exports(self):
        from rc5 import runtime as old
        self.assertTrue(callable(runtime.analyze_source_variants))
        self.assertTrue(callable(runtime.verify_source_variants))
        for name in old.__all__:self.assertIs(getattr(runtime,name),getattr(old,name))
