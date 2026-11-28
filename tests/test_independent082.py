import copy,unittest
from core080.rules081 import certify_081
from core080.independent082 import check

class IndependentVerifier082(unittest.TestCase):
 def test_identity_rules(self):
  examples=['(yoga 0 11)','(yoga 11 0)','(vyavakalana 11 0)','(guṇana 1 11)','(guṇana 11 1)', '(yadi satya 11 12)','(yadi asatya 11 12)']
  for exp in examples:
   with self.subTest(exp=exp):
    src=f'(krama (darśaya {exp}))';self.assertTrue(check(src,certify_081(src)))
 def test_scope_and_exceptions(self):
  src='(krama (kārya f ((kartṛ Int)) Int (yoga kartṛ 0)) (darśaya (āhvāna f (kartṛ 12))) (darśaya (yoga 0 0)))'
  conf={'scopes':{'function:f':[]},'exceptions':{'add-zero-left':['add-zero-right']}}
  self.assertTrue(check(src,certify_081(src,conf)))
 def test_altered_trace_rejected(self):
  src='(krama (darśaya (yoga 0 12)))';cert=certify_081(src)
  for edit in ('after','before','phase','applied','candidates','scope'):
   x=copy.deepcopy(cert);x['compiled']['steps'][0][edit]=['int',99] if edit in ('after','before') else 'forged'
   self.assertFalse(check(src,x),edit)
 def test_recomputed_digest_cannot_hide_tampering(self):
  from core080.language import digest
  src='(krama (darśaya (yoga 0 12)))';x=certify_081(src)
  x['compiled']['target_ir']['outputs'][0][1]=['int',99]
  x['digest']=digest(x['compiled']);x['target_output']=[99]
  self.assertFalse(check(src,x))
 def test_error_semantics_not_erased(self):
  src='(krama (darśaya (guṇana 0 (bhāga 1 0))))'
  # Construction may be possible, but evaluation/certification must fail.
  with self.assertRaises(ValueError):certify_081(src)
 def test_source_mismatch(self):
  src='(krama (darśaya (yoga 0 12)))'
  self.assertFalse(check(src+' ',certify_081(src)))
 def test_reject_fake_rule(self):
  src='(krama (darśaya (yoga 0 12)))';x=certify_081(src)
  x['input_configuration']={'rules':['mul-zero-left']}
  self.assertFalse(check(src,x))
