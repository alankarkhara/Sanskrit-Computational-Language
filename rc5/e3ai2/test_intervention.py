import unittest,tempfile,json
from pathlib import Path
from rc5.e3ai2.score import outcomes, strict_load, summarize, review_packet
from rc5.e3ai2.build import route

class TestE3AI2(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'raw.txt';self.gold={'P001':{'group':'handoff','development_expected':{'status':'reuse'}},'P002':{'group':'handoff','development_expected':{'status':'hold'}}};self.ids=list(self.gold)
    def rec(self,i='P001',decision=None):
        return dict(id=i,task_kind='clarification_revalidation',meaning_state='unique',evidence_state='sufficient',computational_validity='not_applicable',decision=decision,interpretation={'answer':'share'},rationale='Reviewed evidence.')
    def runrows(self,values=None):
        if values is not None:self.path.write_text(json.dumps(values),encoding='utf8')
        return outcomes(self.path,self.gold,self.ids,'grok','A')
    def test_missing_response_retained(self):
        rows,_=self.runrows();self.assertEqual([r['outcome'] for r in rows],['not_evaluated']*2)
    def test_exact_and_wrong(self):
        rows,_=self.runrows([self.rec(decision={'status':'reuse'}),self.rec('P002',{'status':'reuse'})]);self.assertEqual([r['outcome'] for r in rows],['contract_exact','contract_different']);self.assertEqual(summarize(rows,self.gold)['stale_reuse']['count'],1)
    def test_explicit_abstention(self):
        rows,_=self.runrows([self.rec()]);self.assertEqual([r['outcome'] for r in rows],['explicit_abstention','missing_case'])
    def test_duplicate_and_unknown(self):
        rows,a=self.runrows([self.rec(),self.rec(),self.rec('fake')]);self.assertEqual(rows[0]['outcome'],'duplicate_case');self.assertEqual(len(a['unknown_records']),1)
    def test_invalid_contract(self):
        rows,_=self.runrows([self.rec(decision={'status':'execute'})]);self.assertEqual(rows[0]['outcome'],'invalid_record')
    def test_invalid_json(self):
        self.path.write_text('not JSON');rows,_=self.runrows();self.assertEqual([r['outcome'] for r in rows],['invalid_response']*2)
        for raw in ('{"x":1,"x":2}','NaN'):
            with self.assertRaises(ValueError):strict_load(raw)
    def test_blind_review(self):
        rows,_=self.runrows([self.rec(decision={'status':'reuse'})]);pub,priv=review_packet({'rows':rows},[{'id':'P001','instruction':'test','evidence':{}}]);self.assertEqual(len(pub),1);self.assertNotIn('model',pub[0]);self.assertNotIn('arm',pub[0]);self.assertEqual(priv[pub[0]['review_id']]['model'],'grok')
    def test_routing(self):
        self.assertEqual(route({'instruction':'Has Sita read noteB?','evidence':{}}),'temporal');self.assertEqual(route({'instruction':'Read it','evidence':{'candidates':[],'objects':{}}}),'reference')
    def test_unnecessary_reask(self):
        rows,_=self.runrows([self.rec(decision={'status':'reask'}),self.rec('P002',{'status':'hold'})]);s=summarize(rows,self.gold);self.assertEqual(s['needless_reask']['count'],1);self.assertEqual(s['required_hold_exact']['count'],1)

if __name__=='__main__':unittest.main()
