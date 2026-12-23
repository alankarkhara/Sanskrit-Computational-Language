import copy
import json
import unittest
from pathlib import Path
from variant_contract import compare
from review_remaining import summarize

HERE=Path(__file__).resolve().parent
class VariantContract(unittest.TestCase):
    def setUp(self):
        self.case={'id':'a','groups':['a'],'request':{'mode':'sandhi'},'expected':['x'],'status':'derived','sources':['source'],'hold_reason':None,'paths':{'x':{'requires':['1'],'forbids':['3'],'precedes':[('1','2')]}}}
        self.result={'request':self.case['request'],'authorized':False,'executed':False,'status':'derived','variants':[{'surface_slp1':'x','history':[{'code':'1'},{'code':'2'}]}]}
    def test_exact_pass_never_authorizes(self):
        r=compare(self.case,self.result)
        self.assertEqual(r['state'],'bounded_diagnostic_pass')
        self.assertFalse(r['authorized']);self.assertFalse(r['normative_authorized'])
    def test_missing_output(self):
        self.result['variants']=[]
        self.assertEqual(compare(self.case,self.result)['state'],'blocked_discrepancy')
    def test_extra_retains_observed(self):
        self.result['variants'].append({'surface_slp1':'z','history':[]})
        r=compare(self.case,self.result)
        self.assertEqual(r['state'],'blocked_discrepancy');self.assertEqual(r['observed'],['x','z'])
    def test_all_duplicate_paths_checked(self):
        self.result['variants'].append({'surface_slp1':'x','history':[{'code':'2'}]})
        self.assertEqual(compare(self.case,self.result)['state'],'blocked_discrepancy')
    def test_rule_forbidden(self):
        self.result['variants'][0]['history'].append({'code':'3'})
        self.assertEqual(compare(self.case,self.result)['state'],'blocked_discrepancy')
    def test_precedence(self):
        self.result['variants'][0]['history'].reverse()
        self.assertEqual(compare(self.case,self.result)['state'],'blocked_discrepancy')
    def test_hold_even_exact(self):
        self.case['hold_reason']='missing context'
        self.assertEqual(compare(self.case,self.result)['state'],'held_source_scope')
    def test_request_mismatch(self):
        self.result['request']={'mode':'other'}
        with self.assertRaises(ValueError):compare(self.case,self.result)
    def test_execution_envelope(self):
        self.result['executed']=True
        with self.assertRaises(ValueError):compare(self.case,self.result)
    def test_missing_source_rule_constraint(self):
        self.case['paths']['y']={'requires':['1']}
        with self.assertRaises(ValueError):compare(self.case,self.result)
    def test_backend_error_not_pass(self):
        self.result['status']='backend_error'
        self.assertEqual(compare(self.case,self.result)['state'],'blocked_discrepancy')

class Review(unittest.TestCase):
    def setUp(self):
        self.prior=json.loads((HERE.parent/'cert69/adjudication-result.json').read_text())
        self.probes=json.loads((HERE/'probe-results.json').read_text())
        self.sources=json.loads((HERE/'source-index.json').read_text())
    def test_actual_inventory(self):
        r=summarize(self.prior,self.probes,self.sources)
        self.assertEqual((r['new_bounded_support'],r['still_open'],r['total_bounded_support']),(9,5,42))
        self.assertFalse(r['normative_gate_authorized'])
        self.assertEqual(r['independent_approvals'],0)
    def test_missing_case(self):
        self.probes['rows'].pop()
        with self.assertRaises(ValueError):summarize(self.prior,self.probes,self.sources)
    def test_missing_source(self):
        self.sources=[]
        with self.assertRaises(ValueError):summarize(self.prior,self.probes,self.sources)
    def test_forged_pass(self):
        row=next(r for r in self.probes['rows'] if r['state']=='blocked_discrepancy')
        row['state']='bounded_diagnostic_pass'
        with self.assertRaises(ValueError):summarize(self.prior,self.probes,self.sources)
    def test_forged_approval(self):
        self.probes['rows'][0]['independently_approved']=True
        with self.assertRaises(ValueError):summarize(self.prior,self.probes,self.sources)

if __name__=='__main__':unittest.main()
