import unittest,copy
from grammar.verbal import derive,verify,initial,step,State,DerivationError,STAGES,RULES,ROOTS
class VerbalTests(unittest.TestCase):
 def test_roots(self):
  for root,surface in ROOTS.items():
   with self.subTest(root=root):
    cert=derive(root);self.assertTrue(verify(cert));self.assertEqual(cert['payload']['result'],surface)
 def test_step_replay(self):
  for root in ROOTS:
   state=initial(root)
   for rule in RULES:state=step(state,rule)
   self.assertEqual(state.surface,ROOTS[root])
 def test_reject_unsupported(self):
  for root in ('bhū','gam','as','PAṬH',''):
   with self.assertRaises(DerivationError): derive(root)
 def test_reject_order(self):
  with self.assertRaises(DerivationError):step(initial('paṭh'),'3.4.78')
 def test_tampered_digest(self):
  cert=derive();cert['sha256']='0'*64;self.assertFalse(verify(cert))
 def test_tampered_rehashed_payload(self):
  from grammar.verbal import digest
  cert=derive();cert['payload']['steps'][2]['rule']='SCL.FAKE'
  cert['sha256']=digest(cert['payload']);self.assertFalse(verify(cert))
 def test_malformed_state(self):
  from dataclasses import replace
  with self.assertRaises(DerivationError):replace(initial('paṭh'),surface='paṭhati')
 def test_normalization(self):
  with self.assertRaises(DerivationError):derive('pat\u0323h')
if __name__=='__main__':unittest.main()
