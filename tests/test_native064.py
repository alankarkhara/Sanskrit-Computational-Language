import unittest,json
from scl import compile_source,run
from grammar.native064 import derive,certificate,verify
class Native064Tests(unittest.TestCase):
 def test_sandhi(self):
  self.assertEqual(derive('dadhi','indraḥ')['output'],'dadhīndraḥ')
  self.assertEqual(derive('dadhi','atra')['output'],'dadhyatra')
 def test_suppression(self):self.assertIn('6.1.77',derive('dadhi','indraḥ')['apavāda_suppresses'])
 def test_native(self):
  s='darśaya(sandhi_pramāṇa("dadhi","indraḥ"));';c=certificate(s)
  self.assertEqual(len(c['payload']['nodes']),1)
  self.assertTrue(verify(s,c));self.assertFalse(verify(s+' ',c))
 def test_rejected(self):
  with self.assertRaises(ValueError):certificate('darśaya(sandhi_pramāṇa("x", "z"));')
 def test_tamper(self):
  s='darśaya(sandhi_pramāṇa("dadhi","atra"));';c=certificate(s);c['payload']['nodes'][0]['analysis']['output']='wrong';self.assertFalse(verify(s,c))
 def test_runtime(self):
  output=[];run('darśaya(sandhi_pramāṇa("dadhi","atra"));',output=lambda *a:output.extend(a),rewrite_policy='certified')
  self.assertEqual(output,['dadhyatra'])
