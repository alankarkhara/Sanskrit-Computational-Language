"""Source binding, parity enforcement and non-authorization diagnostics."""
import json
import unittest
from copy import deepcopy
from dataclasses import asdict
from types import SimpleNamespace
from unittest.mock import patch
from rc6 import runtime, historical_review as h
from rc6.vedic_inflection82 import Request

F = dict(asdict(Request('paca','thematic',3,1,'active')),kind='finite',prefix=None)
N = dict(kind='nonfinite',stem='pac',construction='infinitive_ase')
CTX = dict(session='s',snapshot='v')

def native(args, **kwargs):
    q=json.loads(kwargs['input'])
    assert set(q)=={'mode','chandasi','frame'} and q['chandasi'] is True
    vs=h._expected(q['frame'])
    return SimpleNamespace(stdout=json.dumps(dict(schema='scl.rc6.native-derivation/1',
        source_revision=h.REV,authorized=False,executed=False,
        report=dict(status='derived' if vs else 'no_derivation_returned',variants=vs))).encode())

class HistoricalReview(unittest.TestCase):
    def setUp(self):
        self.mock=patch.object(h.subprocess,'run',side_effect=native).start()
        self.addCleanup(patch.stopall)
    def r(self,s='pacāti.',frames=None,**kw):
        return runtime.analyze_historical_token(s,0,len(s)-1,[F] if frames is None else frames,binary=__file__,**kw)
    def test_IAST_SLp(self):
        self.assertEqual(h._token_slp('ṅa ghai ṭha'.replace(' ',''),'IAST'),'NaGEWa')
        self.assertEqual(self.r()['status'],'candidate_review')
        self.assertEqual(self.r('pacAti.',encoding='SLP1')['match_count'],1)
    def test_nonfinite(self):
        r=self.r('pacase.',[N])
        self.assertEqual(r['status'],'candidate_review')
        self.assertFalse(r['normative_authorized'])
    def test_ambiguity(self):
        r=self.r(frames=[F,dict(F,profile='metrical_subjunctive')])
        self.assertEqual(r['status'],'clarification_required')
        self.assertEqual(r['match_count'],2)
        self.assertEqual(r['selected_candidates'],[])
        self.assertFalse(r['authorized'])
    def test_nonmatching_retained(self):
        r=self.r(frames=[N,F])
        self.assertEqual([len(x['matches']) for x in r['branches']],[0,1])
        self.assertEqual(self.r('paca.',[N])['status'],'no_match')
    def test_no_repair(self):
        for s in ('paca\u0304ti.','pacāti\u0301.','pacāﾱti.'):
            self.assertEqual(self.r(s)['status'],'unsupported_source')
        self.assertEqual(self.mock.call_count,0)
    def test_partial_token(self):
        self.assertEqual(runtime.analyze_historical_token('apacāti.',1,7,[F],binary=__file__)['status'],'unsupported_source')
    def test_bad_frame_prevents_all_calls(self):
        for bad in (dict(F,person=True),dict(F,authorized=True),dict(F,profile='garbage')):
            self.assertEqual(self.r(frames=[F,bad])['status'],'blocked')
        self.assertEqual(self.mock.call_count,0)
    def test_duplicate(self):
        self.assertEqual(self.r(frames=[F,F])['status'],'blocked')
    def test_native_mismatch(self):
        for key,value in [('authorized',True),('source_revision','other')]:
            def wrong(*a,**kw):
                x=json.loads(native(*a,**kw).stdout);x[key]=value
                return SimpleNamespace(stdout=json.dumps(x).encode())
            self.mock.side_effect=wrong
            self.assertEqual(self.r()['status'],'blocked')
        def wrong_variant(*a,**kw):
            x=json.loads(native(*a,**kw).stdout);x['report']['variants'][0]['independently_adjudicated']=0
            return SimpleNamespace(stdout=json.dumps(x).encode())
        self.mock.side_effect=wrong_variant
        self.assertEqual(self.r()['status'],'blocked')
    def test_replay_and_tamper(self):
        r=self.r()
        def check(x,source='pacāti.'):
            return runtime.verify_historical_token(x,source,0,6,[F],binary=__file__)
        self.assertTrue(check(r))
        for key,val in [('authorized',True),('match_count',True),('selected_candidates',['x'])]:
            self.assertFalse(check(dict(r,**{key:val})))
        self.assertFalse(check(r,'pacāti!'))
    def test_document(self):
        p=dict(language='sanskrit',source='pacāti.',context={})
        a=[dict(start=0,end=6,hypotheses=[F])]
        r=runtime.analyze_historical_document(p,a,binary=__file__,**CTX)
        self.assertEqual(r['status'],'historical_review_only',r)
        self.assertEqual(r['base_review'],runtime.compile_document_v2(p,**CTX))
        self.assertIsNone(r['wire'])
        self.assertTrue(runtime.verify_historical_document(r,p,a,binary=__file__,**CTX))
        self.assertFalse(runtime.verify_historical_document(dict(r,wire='fake'),p,a,binary=__file__,**CTX))
    def test_document_overlap(self):
        p=dict(language='sanskrit',source='pacāti.',context={})
        a=dict(start=0,end=6,hypotheses=[F])
        self.assertEqual(runtime.analyze_historical_document(p,[a,a],binary=__file__,**CTX)['status'],'blocked')
        self.assertEqual(self.mock.call_count,0)
    def test_document_propagates_bad_token(self):
        p=dict(language='sanskrit',source='pacāti.',context={})
        r=runtime.analyze_historical_document(p,[dict(start=1,end=6,hypotheses=[F])],binary=__file__,**CTX)
        self.assertEqual(r['status'],'blocked')
        self.assertIsNone(r['wire'])
    def test_preexisting_wire_never_forwarded(self):
        p=dict(language='sanskrit',source='rāmaḥ pustakam paṭhati.',context={})
        from rc6.test_cert48 import CTX as existing
        base=runtime.compile_document_v2(p,**existing)
        a=[dict(start=p['source'].index('paṭhati'),end=len(p['source'])-1,
                hypotheses=[dict(F,stem='paWa')])]
        r=runtime.analyze_historical_document(p,a,binary=__file__,**existing)
        self.assertEqual(r['status'],'historical_review_only',r)
        self.assertEqual(r['base_review'],base)
        self.assertIsNone(r['wire'])
        self.assertFalse(r['execution_eligible'])
