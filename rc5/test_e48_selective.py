import unittest,json
from copy import deepcopy
from rc5.e48_selective import request,assess,prompt,projection
from rc5.e46_certificate import issue
from rc5.e24_benchmark import KEY,PUB
from rc5.test_e46_certificate import fixture
from rc5.e44_benchmark import trajectory

class Selective(unittest.TestCase):
 def test_inherited_failure_contexts(self):
  for i in range(12):
   inp=trajectory(i)[7]; rec=issue(inp,'s','h',KEY); p=request(rec,inp,'s','h',PUB)
   self.assertEqual(p['payload'],{'kind':'propose_reformulation','source':'unrecognized prose'})
   self.assertEqual(assess('{"proposal":null}',p,rec,inp,'s','h',PUB)['status'],'abstained')
 def test_no_call(self):
  for inp in [fixture(),fixture(permission=None),fixture(permission=False),fixture(scopes=['read','share'])]:
   self.assertIsNone(request(issue(inp,'s','h',KEY),inp,'s','h',PUB))
 def test_untrusted_reformulation(self):
  inp=fixture(source='unrecognized prose');rec=issue(inp,'s','h',KEY);p=request(rec,inp,'s','h',PUB);original=deepcopy(rec)
  for val,expected in [(None,'abstained'),('rāmaḥ pustakam paṭhati','requires_source_confirmation'),('unrecognized prose','unsupported_proposal'),(3,'invalid_output')]:
   out=assess(json.dumps({'proposal':val}),p,rec,inp,'s','h',PUB)
   self.assertEqual(out['status'],expected);self.assertFalse(out['mutates_review']);self.assertFalse(out['authorized']);self.assertEqual(rec,original)
 def test_stale(self):
  inp=fixture(source='unrecognized prose');rec=issue(inp,'s','h',KEY);p=request(rec,inp,'s','h',PUB)
  for changed in [dict(inp,permission=None),dict(inp,source='new prose')]:
   with self.assertRaises(ValueError):assess('{"proposal":null}',p,issue(changed,'s','h',KEY),changed,'s','h',PUB)
 def test_attachment(self):
  inp=fixture(source='navau devau, rāmau pustakam paṭhataḥ');rec=issue(inp,'s','h',KEY);p=request(rec,inp,'s','h',PUB)
  self.assertEqual(p['payload']['kind'],'distinguishing_question');self.assertIn('modifier',p['payload']['alternatives']);self.assertNotIn('base',p['payload']['alternatives'])
  out=assess('{"proposal":"Which noun does navau modify?"}',p,rec,inp,'s','h',PUB);self.assertEqual(out['status'],'requires_question_review')
 def test_invalid(self):
  inp=fixture(source='unrecognized prose');rec=issue(inp,'s','h',KEY);p=request(rec,inp,'s','h',PUB)
  for raw in ['bad','{}','{"proposal":"x","authorized":true}','{"proposal":""}']:
   self.assertEqual(assess(raw,p,rec,inp,'s','h',PUB)['status'],'invalid_output')
 def test_exact_attachment_question(self):
  from rc5.e48_selective import deterministic_attachment_question
  from rc5.e46_certificate import verify,digest
  for perm in (None,False,True):
   for completed in (None,False,True):
    inp=fixture(source='navau devau, rāmau pustakam paṭhataḥ',permission=perm,completed=completed);r=issue(inp,'s','h',KEY)
    q=deterministic_attachment_question(r,inp,'s','h',PUB)
    self.assertEqual({c['target'] for c in q['choices']},{'address','role:kartā'})
    self.assertEqual({c['candidate_digest'] for c in q['choices']},{digest(c) for c in verify(r,inp,'s','h',PUB)['report']['candidates']})
    self.assertFalse(q['model_call_requested']);self.assertFalse(q['authorized'])
  for inp in [fixture(),fixture(source='unrecognized prose'),fixture(scopes=['read','share'])]:
   self.assertIsNone(deterministic_attachment_question(issue(inp,'s','h',KEY),inp,'s','h',PUB))
