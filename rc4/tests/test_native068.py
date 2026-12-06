import unittest,copy
from pathlib import Path
from grammar.native068 import certificate,verify
from scl import compile_source
class Native068(unittest.TestCase):
 def setUp(self):self.source=Path('examples/native_068.scl').read_text()
 def test_certification(self):
  c=certificate(self.source);self.assertTrue(verify(self.source,c));self.assertEqual({n['kind'] for n in c['payload']['nodes']},{'nominal-generation','nominal-analysis','verbal-generation','sandhi'})
 def test_tamper(self):
  c=certificate(self.source);c['payload']['nodes'][0]['path']=[777];self.assertFalse(verify(self.source,c))
 def test_source_binding(self):
  c=certificate(self.source);self.assertFalse(verify(self.source.replace('bhū','gam'),c))
 def test_unsourced_verbal_rejected(self):
  from grammar.native068 import AdmissionError
  cert=certificate('darśaya(tiṅrūpam("bhū", 3, "pl"));')
  self.assertNotIn('BOUNDARY_A',cert['payload']['nodes'][0]['evidence']['rules'])
 def test_nonliteral_failclosed(self):
  from grammar.native068 import AdmissionError
  with self.assertRaises(AdmissionError):certificate('mūlyam x = "bhū"; darśaya(tiṅrūpam(x, 3, "sg"));')
