import unittest
from pathlib import Path
from core080.grounded088 import compile_contract,execute,verify,ContractError
ROOT=Path(__file__).resolve().parents[1]
SOURCE=(ROOT/'core080/examples/grounded_agents_088.scl').read_text()
class GroundedTests(unittest.TestCase):
    def test_execute(self):self.assertEqual(execute(SOURCE)['certificate']['result']['value'],42)
    def test_verify(self):self.assertTrue(verify(SOURCE,execute(SOURCE)['certificate']))
    def test_tamper(self):
        c=execute(SOURCE)['certificate'];c['result']['value']=999;self.assertFalse(verify(SOURCE,c))
    def test_object_change(self):
        self.assertFalse(verify(SOURCE.replace('mūlya 19','mūlya 18'),execute(SOURCE)['certificate']))
    def test_unknown_object(self):
        with self.assertRaises(ContractError):execute(SOURCE.replace('vāma quantity1','vāma missing'))
    def test_denied_authority(self):
        with self.assertRaises(ContractError):execute(SOURCE.replace('(kartṛ AgentB) (kriyā yoga) (prabhāva śuddha)', '(kartṛ AgentA) (kriyā yoga) (prabhāva śuddha)'))
    def test_effect_rejected(self):
        with self.assertRaises(ContractError):execute(SOURCE.replace('(prabhāva śuddha)\n    (anumati', '(prabhāva bāhya)\n    (anumati'))
    def test_duplicate_ref(self):
        with self.assertRaises(ContractError):execute(SOURCE.replace('(adhikāra ', '(vastu (id quantity1) (prakāra Int64) (mūlya 5))\n  (adhikāra ',1))
    def test_fuel(self):self.assertEqual(execute(SOURCE,0)['certificate']['result']['status'],'out_of_fuel')
    def test_overflow(self):self.assertEqual(execute(SOURCE.replace('mūlya 19','mūlya 9223372036854775807'))['certificate']['result']['status'],'overflow')
    def test_noncanonical(self):
        with self.assertRaises(ContractError): execute(SOURCE.replace('mūlya 19','mūlya 019'))
    def test_wrong_observations(self):
        c=execute(SOURCE)['certificate'];c['observations']=['value'];self.assertFalse(verify(SOURCE,c))
if __name__=='__main__':unittest.main()
