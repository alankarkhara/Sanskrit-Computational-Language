import unittest, itertools, json
from copy import deepcopy
from rc5.e46_certificate import issue, verify, advisory_request, body
from rc5.e24_benchmark import KEY,PUB
from core080.grounded089 import sign

def fixture(**kw):
    d=dict(source='rāmaḥ pustakam paṭhati',objects=[dict(id='book',lemma='pustaka',version='1',approved=True)],scopes=['read'],triggers=['after_success'],deadlines=['2026-12-09T00:00:00+00:00'],now='2026-12-08T23:00:00+00:00',completed=True,permission=True)
    d.update(kw); return d

class Certificate(unittest.TestCase):
    def test_routes(self):
        cases=[(fixture(),'review_ready'),(fixture(permission=None),'hold'),(fixture(permission=False),'denied'),(fixture(completed=None),'hold'),(fixture(actor_required='sītā'),'report_conflict'),(fixture(scopes=['share','read']),'clarify'),(fixture(source='unrecognized prose'),'advisory_parse'),(fixture(now='2026-12-08'),'hold'),(fixture(source='navau devau, rāmau pustakam paṭhataḥ'),'advisory_question')]
        for inp,expected in cases:
            r=issue(inp,'s','h',KEY); b=verify(r,inp,'s','h',PUB)
            self.assertEqual(b['route']['action'],expected)
            packet=advisory_request(r,inp,'s','h',PUB)
            if expected.startswith('advisory'):
                self.assertEqual(packet['source'],inp['source']);self.assertTrue(all('blockers' not in row and 'disposition' not in row for row in packet['candidates']))
            else:self.assertIsNone(packet)
            self.assertFalse(b['authorized']); self.assertFalse(b['executed'])
    def test_evidence_matrix(self):
        for p,c,a in itertools.product([None,False,True],repeat=3):
            inp=fixture(permission=p,completed=c,objects=[dict(id='book',lemma='pustaka',version='1',approved=a)])
            b=verify(issue(inp,'s','h',KEY),inp,'s','h',PUB)
            self.assertEqual(b['route']['action'],'denied' if p is False else 'review_ready' if p is c is a is True else 'hold')
            self.assertEqual(len(b['report']['candidates']),1)
    def test_context_changes(self):
        inp=fixture(); r=issue(inp,'s','h',KEY)
        for change in [fixture(permission=None),fixture(completed=False),fixture(now='2026-12-09T01:00:00+00:00'),fixture(objects=[dict(id='book',lemma='pustaka',version='2',approved=True)]),fixture(scopes=['share']),fixture(deadlines=[None])]:
            with self.assertRaises(ValueError):verify(r,change,'s','h',PUB)
        for session,head,costs in [('s2','h',None),('s','h2',None),('s','h',{'scope':2})]:
            with self.assertRaises(ValueError):verify(r,inp,session,head,PUB,costs)
    def test_tamper_and_resigned_forgery(self):
        inp=fixture(); r=issue(inp,'s','h',KEY)
        for k,v in [('authorized',True),('executed',True),('route',{'action':'execute'}),('report',{}),('input_digest','x'),('profile','bad')]:
            bad=deepcopy(r);bad['body'][k]=v
            with self.assertRaises(ValueError):verify(bad,inp,'s','h',PUB)
            bad['signature']=sign(KEY,bad['body'])
            with self.assertRaises(ValueError):verify(bad,inp,'s','h',PUB)
    def test_json_control(self):
        inp=fixture(scopes=['share','read']);r=issue(inp,'s','h',KEY)
        self.assertEqual(verify(json.loads(json.dumps(r)),inp,'s','h',PUB),body(inp,'s','h'))
    def test_invalid_cost(self):
        for costs in [{},{'scope':0},{'permission':1},{'scope':True}]:
            with self.assertRaises(ValueError):issue(fixture(),'s','h',KEY,costs)
