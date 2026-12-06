import unittest,json
from pathlib import Path
from gate.migration import migrate,MigrationError
from gate.symbolic_guard import assess,EvidenceError
from gate.schemas import validate
class AssuranceTests(unittest.TestCase):
 def test_schema_unchanged(self):
  obj=json.loads(Path('sample_certificate.json').read_text())
  # Historical certificates must not be guessed into a new format.
  if validate(obj,obj.get('schema')):
   self.assertEqual(migrate(obj),obj)
  else:
   with self.assertRaises(MigrationError): migrate(obj)
 def test_schema_reject(self):
  with self.assertRaises(MigrationError): migrate({'schema':'unknown'})
 def test_no_invented_schema_migration(self):
  from gate.schemas import SUPPORTED
  obj={'schema':'scl.gate/1','source_sha256':'0'*64,'ir_sha256':'0'*64,'policy':'certified','certificates':[],'grammar_requests':[],'grammar_digest':'0'*64}
  self.assertEqual(migrate(obj),obj)
  with self.assertRaises(MigrationError): migrate(obj,'scl.gate.grammar/1')
 def test_no_proof_by_attestation(self):
  evidence=dict(type_checked=True,effects=['pure','total'],binding_closed=True,integer_semantics=True,symbolic_identity=True,source_ir_bound=True)
  self.assertFalse(assess(evidence)['authorized_for_codegen'])
  for k in ['type_checked','binding_closed','integer_semantics','symbolic_identity','source_ir_bound']:
   x=dict(evidence);x[k]=False
   with self.assertRaises(EvidenceError): assess(x)
 def test_reject_effect(self):
  x=dict(type_checked=True,effects=['io'],binding_closed=True,integer_semantics=True,symbolic_identity=True,source_ir_bound=True)
  with self.assertRaises(EvidenceError):assess(x)
 def test_corpus_review_all_pending(self):
  c=json.loads(Path('grammar/review_corpus.json').read_text())
  ids=[x['id'] for x in c['cases']]
  self.assertEqual(len(ids),len(set(ids)))
  self.assertGreaterEqual(len(ids),11)
  self.assertTrue(all(x['review']['status']=='PENDING_EXTERNAL_SANSKRIT_EXPERT' for x in c['cases']))
if __name__=='__main__':unittest.main()
