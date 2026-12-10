import copy, sys, unittest
from rc5.trial import freeze,run,blind,adjudicate
from rc5.score import ARMS
class TrialTests(unittest.TestCase):
    def fixture(self):
        # Transport fixture, NOT a semantic agent or comparator.
        code="import json,sys; r=json.load(sys.stdin); print(json.dumps({'kind':'final','semantic_output':{'received':r['source']},'executed':False,'authorized':False}))"
        cases=[{'id':'x','source':'fictional instruction','classification':'synthetic_development','author_confirmed_intent':{'secret':'gold'}}]
        return freeze(cases,{'commands':{a:[sys.executable,'-c',code] for a in ARMS},'question_budget':1})
    def test_four_arms_and_blinding(self):
        m=self.fixture(); rows=run(m); self.assertEqual(len(rows),4);self.assertTrue(all(r['error'] is None for r in rows)); packets,key=blind(rows,42);self.assertTrue(all('arm' not in p for p in packets));self.assertNotIn('gold',str(packets));self.assertEqual(len(key),4)
        self.assertTrue(all(not v['complete'] for v in adjudicate(m['cases'],key,[])['arms'].values()))
    def test_manifest_tamper(self):
        m=self.fixture();m['cases'][0]['source']='changed';self.assertRaises(ValueError,run,m)
    def test_failed_adapter_retained(self):
        m=self.fixture();m['settings']['commands']['rc4']=[sys.executable,'-c','raise SystemExit(1)'];m=freeze(m['cases'],m['settings']);r=run(m);self.assertEqual(len(r),4);self.assertIsNotNone(r[0]['error'])
    def test_question_budget_and_scripted_answer(self):
        m=self.fixture();m['cases'][0]['clarification_answers']={'scope':'both'}
        code="import json,sys; r=json.load(sys.stdin); t=r['transcript']; print(json.dumps(dict(executed=False,authorized=False,**({'kind':'final','semantic_output':{'answer':t[0]['answer']}} if t else {'kind':'question','question_id':'scope'}))))"
        m['settings']['commands']={a:[sys.executable,'-c',code] for a in ARMS};m=freeze(m['cases'],m['settings']);rows=run(m);self.assertTrue(all(r['response']['semantic_output']=={'answer':'both'} for r in rows))
