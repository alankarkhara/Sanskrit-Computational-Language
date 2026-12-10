import unittest
from copy import deepcopy
from rc5.e29_dependencies import native_project,signed_confirm,signed_handoff
from rc5.e24_benchmark import KEY,PUB,OTHER_PUB
from rc5.clarification import digest
from rc5.e28_workflow_wire import FORMATS,encode_record,decode_record
from rc5.e26_pipeline import manifest,compute_body,seal
from rc5.e2789_benchmark import GUARDS,BASE

class DependencyTests(unittest.TestCase):
 def setUp(self):
  self.tree=GUARDS[0][0];self.rec=signed_confirm('Q','A','r','v1',self.tree,BASE,KEY)
 def check(self,snapshot=None,tree=None,record=None,pub=PUB,anchor=None):
  return signed_handoff(self.rec if record is None else record,pub,digest(self.rec) if anchor is None else anchor,'Q','r','v2',self.tree if tree is None else tree,BASE if snapshot is None else snapshot)
 def test_discovery(self):
  _,deps,truth=native_project(self.tree,BASE);self.assertEqual(set(deps),{'guard','facts:permit','facts:override','outcomes:send'});self.assertIs(truth,True)
 def test_unrelated(self):
  s=deepcopy(BASE);s['facts']['display']=False;self.assertEqual(self.check(s)['decision'],'reuse')
 def test_relevant(self):
  s=deepcopy(BASE);s['outcomes']['send']=False;self.assertEqual(self.check(s)['decision'],'reask')
 def test_missing_dominated_branch_conservative(self):
  s=deepcopy(BASE);del s['facts']['override'];r=self.check(s);self.assertIs(r['guard_truth'],True);self.assertEqual(r['decision'],'hold')
 def test_bad_signature_or_anchor(self):
  self.assertEqual(self.check(pub=OTHER_PUB)['decision'],'hold');self.assertEqual(self.check(anchor='0'*64)['decision'],'hold')
 def test_unknown_predicate(self):
  self.assertEqual(self.check(tree={'threshold':2})['decision'],'hold')
 def test_no_confirmation_without_evidence(self):
  with self.assertRaises(ValueError):signed_confirm('Q','A','r','v1',self.tree,{},KEY)

class WorkflowWireTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.entry=next(e for e in manifest() if e['case'].get('group')=='workflow');cls.body=compute_body(cls.entry);cls.record=seal(cls.body)
 def test_all_formats(self):
  for f in FORMATS:
   with self.subTest(f=f):self.assertEqual(decode_record(encode_record(self.record,f),f,self.body),self.body)
 def test_changed_context(self):
  altered=deepcopy(self.body);altered['context_digest']='0'*64
  for f in FORMATS:
   with self.assertRaises(ValueError):decode_record(encode_record(self.record,f),f,altered)
 def test_wrong_format(self):
  with self.assertRaises(ValueError):decode_record(encode_record(self.record,'native'),'compact_json',self.body)
 def test_tampered_signature(self):
  r=deepcopy(self.record);r['body']['authorized']=True
  with self.assertRaises(ValueError):decode_record(encode_record(r,'native'),'native',self.body)
