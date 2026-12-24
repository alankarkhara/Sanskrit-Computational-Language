"""Inventory invariants and target-independent Vedic request construction."""
import json,unittest
from pathlib import Path
from replay91 import plans,identity
from vedic_root import plans as vedic_plans,request
HERE=Path(__file__).resolve().parent

class Cert91(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows,cls.left=plans()
    def test_partition(self):
        parent=json.loads((HERE.parent/'cert90/fixture-plans.json').read_text())
        self.assertEqual({tuple(identity(x)) for x in parent['remaining']},{tuple(identity(x)) for x in self.rows+self.left})
        self.assertEqual((len(self.rows),len(self.left)),(233,83))
    def test_multi_assertions(self):
        a=[x for x in self.rows if x.get('additional_checks')]
        self.assertEqual(len(a),9)
        self.assertTrue(all(len(r['additional_checks'])==1 and r['additional_checks'][0]['expected']==[] and ' wa ' in r['additional_checks'][0]['request']['expression'] for r in a))
    def test_rule_predicates(self):
        a=[x for x in self.rows if x.get('rule_checks')]
        self.assertEqual(len(a),3)
        self.assertTrue(all(x['rule_checks']['nonempty'] and x['rule_checks']['every_variant_uses']!=x['rule_checks']['every_variant_excludes'] for x in a))
    def test_augment(self):
        a=[x for x in self.rows if 'no_agama' in x['helper']]
        self.assertEqual(len(a),8)
        self.assertTrue(all('(mANyoge true)' in x['request']['expression'] for x in a))
    def test_vakya_typed_not_target(self):
        a=[x for x in self.rows if x['request']['mode']=='vakya']
        self.assertEqual(len(a),25)
        r=next(x for x in a if x['file']=='kashika_1_1.rs' and x['current_line']==165)
        self.assertIn('(:prAtipadika hari)',r['request']['expression'])
        self.assertNotIn('harI',r['request']['expression'])
    def test_frozen_vedic(self):
        p=vedic_plans()
        self.assertEqual(p,json.loads((HERE/'vedic-root-plans.json').read_text()))
        self.assertEqual((len(p),len({(r['group'],r['source_row']) for r in p})),(397,183))
        self.assertTrue(all(set(r['request'])=={'mode','expression','chandasi','frame'} and r['request']['frame']['profile']=='vedic_subjunctive' for r in p))
    def test_root_request_is_closed(self):
        c=vedic_plans()[0]['candidate']
        with self.assertRaises(ValueError):request('लट्-stem','3','1',c+'/unknown')
        self.assertNotEqual(request('लट्-stem','3','1',c),request('लुङ्-stem','3','1',c))
    def test_archive_keeps_distinct_lanes(self):
        r=json.loads((HERE/'archived-replay.json').read_text())
        self.assertEqual(r['bridge']['counts'],dict(exact=162,unsupported=54,extra_only=16,different=1))
        self.assertEqual(r['prior90']['counts'],dict(helper_exact=11,ignored_raw_nonmatch=8,competing_derivation=1))
        self.assertEqual(r['prior90']['historical_raw_exact'],298)
if __name__=='__main__':unittest.main()
