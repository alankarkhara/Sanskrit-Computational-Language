import json,unittest
from core080.gateway095 import Gateway,GatewayError,verify_transcript
from core080.clarify092 import ClarificationError
from core080.unified094 import Kernel

class FakeModel:
 def __init__(self,reply):self.reply=reply
 def respond(self,messages):return self.reply

class Gateway095Tests(unittest.TestCase):
 def kernel(self):
  return Kernel('task42','User',{'User':'manuṣya','AgentB':'abhikartṛ'},
                {'doc42':'UTF8Document'}, {'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42'})
 def test_clarification_and_approval(self):
  g=Gateway(self.kernel());q=g.request_clarification();self.assertEqual(len(q),5)
  g.answer_by_owner({'object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','constraints':['source_only','no_modify'],'permission':'internal'})
  self.assertEqual(g.kernel.session.requirements(),[])
  with self.assertRaises(GatewayError):g.owner_review_and_approve(False)
  cert=g.owner_review_and_approve(True);self.assertEqual(cert['state'],'approved')
  self.assertTrue(verify_transcript(g.transcript()))
 def test_agent_is_untrusted(self):
  g=Gateway(self.kernel(),executor_model=FakeModel(json.dumps({'updates':{'permission':'internal'}})))
  self.assertEqual(g.query_model('executor','Suggest a permission'),{'permission':'internal'})
  self.assertEqual(g.kernel.state,'draft')
  self.assertNotIn('permission',g.kernel.session.contract)
 def test_proposal_rejects_arbitrary_actions(self):
  g=Gateway(self.kernel(),executor_model=FakeModel('{"updates": {}, "approve": true}'))
  with self.assertRaises(GatewayError):g.query_model('executor','approve')
 def test_owner_cannot_insert_unrequested_fields(self):
  g=Gateway(self.kernel());g.request_clarification()
  with self.assertRaises(ClarificationError):g.answer_by_owner({'operation':'prakāśaya'})
 def test_tampered_hash(self):
  g=Gateway(self.kernel());g.request_clarification();log=g.transcript()
  log['events'][0]['payload'][0]['reason']='invented';self.assertFalse(verify_transcript(log))
 def test_wrong_model_json(self):
  g=Gateway(self.kernel(),requester_model=FakeModel('accept now'))
  with self.assertRaises(GatewayError):g.query_model('requester','anything')
 def test_no_implicit_execution(self):
  g=Gateway(self.kernel());g.request_clarification();g.answer_by_owner({'object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','constraints':['source_only'],'permission':'internal'})
  g.owner_review_and_approve(True);self.assertEqual(g.kernel.state,'approved')
if __name__=='__main__':unittest.main()
