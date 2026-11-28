import copy, unittest
from core080.resource084 import certify,verify,observe
from core080.agents084 import Channel, ProtocolError,verify_transcript
from core080.language import compile_program

SOURCE='(krama (darśaya (yoga 0 1)))'
class ResourceAgentTests(unittest.TestCase):
    def test_resource_exhaustion_is_explicit(self):
        ir=compile_program(SOURCE)
        self.assertEqual(observe(ir,2)['error'],'fuel_exhausted')
        self.assertEqual(observe(ir,3)['output'],[1])
    def test_counters_show_optimization_difference(self):
        c=certify(SOURCE,[1,2,3,4])
        self.assertFalse(c['preserved_on_declared_budgets'])
        self.assertTrue(verify(SOURCE,c))
        self.assertTrue(any(not r['preserved'] for r in c['evaluations']))
    def test_explicit_coarser_preservation(self):
        c=certify(SOURCE,[3,4],fields=['status','output','error'])
        self.assertTrue(c['preserved_on_declared_budgets'])
        self.assertTrue(verify(SOURCE,c))
        c2=certify(SOURCE,[3,4],fields=['status','output','error','fuel_used'])
        self.assertFalse(c2['preserved_on_declared_budgets'])
    def test_tamper_and_source_mismatch(self):
        c=certify(SOURCE,[3])
        self.assertTrue(verify(SOURCE,c))
        changed=copy.deepcopy(c);changed['evaluations'][0]['target']['output']=[999]
        self.assertFalse(verify(SOURCE,changed))
        self.assertFalse(verify(SOURCE+' ',c))
    def test_fail_invalid_budgets(self):
        with self.assertRaises(ValueError):certify(SOURCE,[1,1])
    def test_agent_exchange(self):
        c=Channel();claim={'operator':'add','lhs':3,'rhs':5,'expected':8}
        c.append(c.make('AgentA','propose','p1',claim))
        c.append(c.make('AgentB','challenge','p1'))
        c.append(c.make('AgentB','accept','p1'))
        self.assertTrue(verify_transcript(c.log))
        self.assertEqual(c.decisions['p1'],'accept')
    def test_false_claim_rejected(self):
        c=Channel();claim={'operator':'add','lhs':3,'rhs':5,'expected':9}
        c.append(c.make('AgentA','propose','p1',claim))
        with self.assertRaises(ProtocolError):c.append(c.make('AgentB','accept','p1'))
        c.append(c.make('AgentB','reject','p1'))
        self.assertTrue(verify_transcript(c.log))
    def test_replay_and_route_rejected(self):
        c=Channel();claim={'operator':'equal','lhs':4,'rhs':4,'expected':True}
        msg=c.make('AgentA','propose','x',claim);c.append(msg)
        with self.assertRaises(ProtocolError):c.append(msg)
        m=c.make('AgentB','accept','x');m['recipient']='AgentB'
        with self.assertRaises(ProtocolError):c.append(m)
    def test_changed_transcript_rejected(self):
        c=Channel();claim={'operator':'multiply','lhs':6,'rhs':7,'expected':42}
        c.append(c.make('AgentA','propose','x',claim));c.append(c.make('AgentB','accept','x'))
        altered=copy.deepcopy(c.log);altered[0]['claim']['lhs']=4
        self.assertFalse(verify_transcript(altered))
    def test_unknown_payload_keys_rejected(self):
        c=Channel();m=c.make('AgentA','propose','x',{'operator':'add','lhs':1,'rhs':2,'expected':3})
        m['secret']='bad'
        with self.assertRaises(ProtocolError):c.append(m)
if __name__=='__main__':unittest.main()
