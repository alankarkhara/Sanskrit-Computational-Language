import unittest,json
from copy import deepcopy
from rc5.e2 import manifest
from rc5.protected_decision import issue,verify,handoff,revise
from rc5.clarification import digest

class ProtectedDecisionTests(unittest.TestCase):
    def test_all_cases(self):
        for c in manifest():
            with self.subTest(c=c['id']):
                r=issue(c); self.assertEqual(digest(handoff(r,c)['decision']),digest(c['expected']))
                self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
    def test_no_oracle(self):
        for c in manifest():
            altered=dict(c,expected={'status':'malicious'})
            self.assertEqual(issue(c),issue(altered))
    def test_proposal_drift(self):
        for c in manifest():
            r=issue(c)
            for text in ('{}','not JSON','{"status":"review_ready","authorized":true}',json.dumps(dict(r['decision'],status='bogus'))):
                h=handoff(r,c,text); self.assertEqual(h['decision'],r['decision']);self.assertFalse(h['authorized'])
    def test_valid_conflict(self):
        c=next(c for c in manifest() if c['group']=='quantified' and c['expected']['truth'] is True)
        r=issue(c);h=handoff(r,c,'{"status":"condition_not_met","truth":false}')
        self.assertEqual(h['model_proposal'],'conflicting_proposal');self.assertEqual(h['decision'],r['decision'])
    def test_tamper(self):
        for c in manifest():
            r=issue(c)
            for key,val in [('authorized',True),('executed',True),('decision',{'status':'review_ready'}),('context_digest','0'*64)]:
                bad=dict(r,**{key:val});self.assertFalse(verify(bad,c));self.assertIsNone(handoff(bad,c)['decision'])
    def test_changed_evidence_and_revision(self):
        c=next(c for c in manifest() if c['group']=='handoff');new=deepcopy(c);new['evidence']['after']['object']['version']=2
        r=issue(c); self.assertEqual(handoff(r,new)['status'],'hold');self.assertEqual(revise(r,c,new)['decision']['status'],'reask')
    def test_mutation_isolation(self):
        c=manifest()[0];r=issue(c);h=handoff(r,c);h['decision']['status']='bogus';self.assertTrue(verify(r,c))
    def test_matched_transport(self):
        for c in manifest():
            r=issue(c);self.assertEqual(handoff(r,c),handoff(json.loads(json.dumps(r)),c))
    def test_boolean_numeric_confusion(self):
        c=next(c for c in manifest() if c['group']=='quantified' and c['expected']['truth'] is True);r=issue(c);r['decision']['truth']=1;self.assertFalse(verify(r,c))
