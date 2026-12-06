import unittest
from pathlib import Path
from core080.native_agents085 import compile_dialogue,verify_dialogue,NativeAgentError
EXAMPLE=(Path(__file__).resolve().parents[1]/'core080/examples/native_agents_085.scl').read_text(encoding='utf8')
class NativeAgentTests(unittest.TestCase):
    def test_full_scl_dialogue(self):
        c=compile_dialogue(EXAMPLE);self.assertEqual(c['decisions'],{'claim1':'accept','claim2':'reject'});self.assertEqual(len(c['messages']),5)
        self.assertTrue(verify_dialogue(EXAMPLE,c))
    def test_tampering(self):
        c=compile_dialogue(EXAMPLE);c['messages'][0]['claim']['expected']=777
        self.assertFalse(verify_dialogue(EXAMPLE,c))
    def test_false_accept(self):
        self.assertRaises(NativeAgentError,compile_dialogue,EXAMPLE.replace('(asvīkāra','(svīkāra'))
    def test_missing_agent(self):
        self.assertRaises(NativeAgentError,compile_dialogue,EXAMPLE.replace('(abhikartṛ AgentB)',''))
    def test_wrong_recipient(self):
        self.assertRaises(NativeAgentError,compile_dialogue,EXAMPLE.replace('(pratigrahītṛ AgentB)','(pratigrahītṛ AgentA)',1))
    def test_unknown_claim(self):
        changed=EXAMPLE.replace('(viṣaya claim1))\n  (svīkāra','(viṣaya other))\n  (svīkāra')
        self.assertRaises(NativeAgentError,compile_dialogue,changed)
    def test_duplicate_claim(self):
        self.assertRaises(NativeAgentError,compile_dialogue,EXAMPLE.replace('(viṣaya claim2)','(viṣaya claim1)'))
    def test_source_binding(self):
        self.assertFalse(verify_dialogue(EXAMPLE.replace('(yoga 3 5)','(yoga 3 6)'),compile_dialogue(EXAMPLE)))
    def test_bad_operation(self):
        self.assertRaises(NativeAgentError,compile_dialogue,EXAMPLE.replace('(yoga 3 5)','(bhāga 3 5)'))
    def test_malformed_scl(self):
        self.assertRaises(Exception,compile_dialogue,'(saṃvāda (abhikartṛ A)')
