import unittest,itertools,json
from rc5.e4_joint import solve,optimal_question
class Joint(unittest.TestCase):
 def base(self,**kw):
    args=dict(source='rāmaḥ sītayā saha vane gacchati',objects=[dict(id='v1',lemma='vana',version='1',approved=True),dict(id='v2',lemma='vana',version='2',approved=True)],scopes=['share','read'],triggers=['after_success','after_request'],deadlines=['2026-12-09T00:00:00+00:00'],now='2026-12-08T23:00:00+00:00',completed=True,permission=True);args.update(kw);return solve(**args)
 def test_joint_oracle(self):
    for role,scope,trigger,obj in itertools.product([None,'karma','adhikaraṇa'],[None,'share','read'],[None,'after_success','after_request'],[None,['v1','1'],['v2','2']]):
      r=self.base(role_required=role,scope_required=scope,trigger_required=trigger,object_required=obj)
      expected={(a,b,c,d) for a,b,c,d in itertools.product(['karma','adhikaraṇa'],['share','read'],['after_success','after_request'],[('v1','1'),('v2','2')]) if (role is None or a==role) and (scope is None or b==scope) and (trigger is None or c==trigger) and (obj is None or d==tuple(obj))}
      self.assertEqual({(x['role'],x['scope'],x['trigger'],tuple(x['object'])) for x in r['candidates']},expected)
      self.assertEqual(len(r['candidates']),len(expected))
 def test_evidence(self):
    for p,c,scope,now in itertools.product([None,False,True],[None,False,True],['share','read'],['2026-12-08T23:00:00+00:00','2026-12-09T01:00:00+00:00']):
      r=self.base(permission=p,completed=c,scope_required=scope,trigger_required='after_success',now=now)
      self.assertEqual(len(r['candidates']),4)
      expected='denied' if p is False else 'hold' if p is None or c is not True or (scope=='read' and '01:00' in now) else 'review_ready'
      self.assertTrue(all(x['disposition']==expected for x in r['candidates']))
      self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
 def test_conflict(self): self.assertEqual(self.base(actor_required='sītā')['status'],'conflict')
 def test_invalid_time(self): self.assertEqual(self.base(now='2026-12-08')['status'],'hold')
 def test_question(self):
    r=self.base()['candidates'];self.assertEqual(len(r),16);self.assertEqual(optimal_question(r)['worst_cost'],4)
    self.assertEqual(optimal_question(r,{'scope':1})['status'],'unresolved')
    self.assertEqual(optimal_question(r,{'scope':3,'role':1,'trigger':2,'object':1})['worst_cost'],7)
 def test_matched_json(self):
    r=self.base();self.assertEqual(json.loads(json.dumps(r,ensure_ascii=False)),r)
 def test_explicit_date_only(self):self.assertEqual(self.base(deadlines=['2026-12-09'])['status'],'hold')
 def test_unknown_approval(self):
    r=self.base(objects=[dict(id='v1',lemma='vana',version='1',approved=None)])
    self.assertEqual(len(r['candidates']),8);self.assertTrue(all('approval_unknown' in x['blockers'] for x in r['candidates']))
if __name__=='__main__':unittest.main()

class Optimizer(unittest.TestCase):
 def test_adaptive_tree(self):
    # A four-way disjoint partition beats two binary questions.
    rows=[dict(actor=a,scope=s,object=[a+s,'1']) for a,s in itertools.product(['a','b'],['read','share'])]
    self.assertEqual(optimal_question(rows,{'actor':1,'scope':1,'object':1}),dict(question='object',worst_cost=1,status='ask'))
    self.assertEqual(optimal_question(rows,{'actor':1,'scope':1,'object':3}),dict(question='actor',worst_cost=2,status='ask'))
 def test_read_scope(self):
    args=dict(source='rāmaḥ pustakam paṭhati',objects=[dict(id='book',lemma='pustaka',version='1',approved=True)],scopes=['share','both'],triggers=['after_success'],deadlines=['2026-12-09T00:00:00+00:00'],now='2026-12-09T01:00:00+00:00',completed=True,permission=True)
    r=solve(**args);self.assertEqual({x['scope']:x['disposition'] for x in r['candidates']},{'share':'review_ready','both':'hold'})
 def test_unobservable_attachment(self):
    r=solve('navau devau, rāmau pustakam paṭhataḥ',[dict(id='book',lemma='pustaka',version='1',approved=True)],['read'],['after_request'],[None],permission=True)
    self.assertEqual(len(r['candidates']),2);self.assertEqual(optimal_question(r['candidates'])['status'],'unresolved')
