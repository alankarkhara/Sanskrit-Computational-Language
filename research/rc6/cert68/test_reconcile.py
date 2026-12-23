import copy
import tempfile
import unittest
from pathlib import Path
from reconcile import check_sources, digest, parse, reconcile

class Reconciliation(unittest.TestCase):
    def setUp(self):
        self.register = {'historical_observed_ids':['old','closed'],
            'rows':[{'id':'old','classification':'historical_open',
                     'replacement_tests':['typed'],'scope':'developer_diagnostic_only',
                     'review_status':'pending_independent_review','provenance':'proposal'},
                    {'id':'staged','classification':'staged_open',
                     'replacement_tests':['typed2'],'scope':'developer_diagnostic_only',
                     'review_status':'pending_independent_review','provenance':'supersession'}]}
        self.forced = {'old':'FAILED','closed':'ok','staged':'FAILED','typed':'ok','typed2':'ok'}
        self.enabled = dict(self.forced,old='ignored',staged='ignored')

    def test_distinct_metrics(self):
        r = reconcile(self.register,self.enabled,self.forced)
        self.assertEqual((r['historical_raw_open'],r['staged_raw_open'],r['developer_reconciled_failure_ids']),(1,1,2))
        self.assertEqual(r['historical_original_now_passing'],1)
        self.assertEqual(r['independent_approvals'],0)
        self.assertFalse(r['normative_gate_authorized'])
        self.assertFalse(r['historical_score_adjusted'])

    def test_missing_row(self):
        self.register['rows'].pop()
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_duplicate_row(self):
        self.register['rows'].append(self.register['rows'][0])
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_missing_replacement(self):
        self.register['rows'][0]['replacement_tests']=['absent']
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_failed_replacement(self):
        self.register['rows'][0]['replacement_tests']=['staged']
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_enabled_replacement_ignored(self):
        self.enabled['typed']='ignored'
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_forged_approval(self):
        self.register['rows'][0]['review_status']='approved'
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_classification_swap(self):
        self.register['rows'][0]['classification']='staged_open'
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_scope_escalation(self):
        self.register['rows'][0]['scope']='normative'
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_raw_regression(self):
        self.forced['closed']='FAILED'
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_forced_skip(self):
        self.forced['old']='ignored'
        with self.assertRaises(ValueError): reconcile(self.register,self.enabled,self.forced)

    def test_complete_parse(self):
        self.assertEqual(parse('test a ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out;'),{'a':'ok'})

    def test_duplicate_transcript(self):
        with self.assertRaises(ValueError): parse('test a ... ok\ntest a ... ok\ntest result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out;')

    def test_filtered_transcript(self):
        with self.assertRaises(ValueError): parse('test a ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out;')

    def test_source_binding(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source'; p.write_bytes(b'original+candidate')
            r={'source_commit':'commit','frozen_prefixes':{'source':{'bytes':8,'sha256':digest(b'original')}}}
            m={'github_commit':'commit','files':[{'path':'source','candidate_sha256':digest(p.read_bytes())}]}
            check_sources(d,r,m)
            p.write_bytes(b'original+changed')
            with self.assertRaises(ValueError): check_sources(d,r,m)
            p.write_bytes(b'modified+candidate')
            with self.assertRaises(ValueError): check_sources(d,r,m)

    def test_wrong_source_checkpoint(self):
        with self.assertRaises(ValueError): check_sources('.',{'source_commit':'expected'},{'github_commit':'wrong'})

if __name__=='__main__':
    unittest.main()
