import unittest,json
from copy import deepcopy
from pathlib import Path
from rc5.e435_adapters import run
from rc5.e436_semantics import deadline_review,clarify
class Tests(unittest.TestCase):
    def test_adapters(self):
        c=json.loads(Path('rc5/e430_manifest.json').read_text())[0];x=deepcopy(c['input']);s=x.pop('source');p=dict(id='blind',source=s,context=x,question_budget=2,token_budget=1000)
        a=run('native_scl',p);b=run('json_shared_scl',p);j=run('independent_json_solver',p)
        self.assertEqual(a['projection'],j['projection']);self.assertEqual(a['review'],b['review']);self.assertEqual(a['projection'],c['oracle']);self.assertEqual(run('typed_json',p)['status'],'unavailable');self.assertEqual(run('typed_json',p,j['projection'])['projection'],j['projection']);self.assertFalse(a['authorized'])
    def test_invalid(self):
        c=json.loads(Path('rc5/e430_manifest.json').read_text())[0];x=deepcopy(c['input']);s=x.pop('source');p=dict(id='blind',source=s,context=x,question_budget=2,token_budget=1000)
        self.assertEqual(run('typed_json',p,[['bad']])['status'],'invalid');p['source']='unsupported prose';self.assertEqual(run('independent_json_solver',p)['status'],'unavailable')
    def test_calendar(self):
        d=dict(precision='date',value='2026-11-01',zone='America/Vancouver',scope=['e2'])
        self.assertEqual(deadline_review(d,'2026-11-02T06:59:59+00:00')['status'],'within_deadline');self.assertEqual(deadline_review(d,'2026-11-02T07:00:00+00:00')['reason'],'expired');self.assertEqual(deadline_review(dict(d,zone=None),None)['reason'],'calendar zone required');self.assertEqual(deadline_review(d,None)['reason'],'clock unavailable')
    def test_instant(self):
        d=dict(precision='instant',value='2026-12-09T12:00:00-08:00',zone=None,scope=['e1','e2']);self.assertEqual(deadline_review(d,'2026-12-09T20:00:00+00:00')['status'],'within_deadline');self.assertEqual(deadline_review(d,'2026-12-09T20:00:01+00:00')['reason'],'expired')
        with self.assertRaises(ValueError):deadline_review(dict(d,value='2026-12-09'),None)
    def test_clarify(self):
        self.assertEqual(clarify([{'actor':'a'}],['actor'])['questions'],0)
        self.assertEqual(clarify([{'actor':a,'object':b} for a in 'ab' for b in 'xy'],['actor','object'])['questions'],2)
        self.assertEqual(clarify([{'actor':'a','object':b} for b in 'xy'],['actor'])['status'],'hold')
