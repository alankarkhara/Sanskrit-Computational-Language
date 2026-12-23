"""Independent structural negative controls for the closure accounting."""
import json,os,unittest
from copy import deepcopy
from pathlib import Path
from closure_ledger import summarize
HERE=Path(__file__).resolve().parent
class Ledger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.previous=json.loads((HERE.parent/'cert70/review-result.json').read_text())
        cls.prior=json.loads((HERE.parent/'cert69/adjudication-result.json').read_text())
        cls.native=json.loads(Path(os.environ['CERT71_NATIVE_EVIDENCE']).read_text())
    def test_exact_dispositions(self):
        r=summarize(self.previous,self.native,self.prior)
        self.assertEqual((r['bounded_substantive'],r['safe_operational_dispositions'],r['normative_inventory_open']),(45,47,2))
        self.assertEqual(r['independent_approvals'],0)
        self.assertFalse(r['historical_scores_adjusted'])
        self.assertFalse(r['release_authorized'])
    def test_duplicate_id(self):
        n=deepcopy(self.native);n['rows'][0]['id']=n['rows'][1]['id']
        with self.assertRaises(ValueError):summarize(self.previous,n,self.prior)
    def test_failed_result(self):
        n=deepcopy(self.native);n['rows'][0]['passed']=False
        with self.assertRaises(ValueError):summarize(self.previous,n,self.prior)
    def test_escalated_authority(self):
        n=deepcopy(self.native);n['rows'][0]['report']['normative_authorized']=True
        with self.assertRaises(ValueError):summarize(self.previous,n,self.prior)
    def test_missing_group(self):
        n=deepcopy(self.native)
        for r in n['rows']:r['groups']=[g for g in r['groups'] if g!='8.2.58']
        with self.assertRaises(ValueError):summarize(self.previous,n,self.prior)
    def test_prior_historical_identity(self):
        prior=deepcopy(self.prior);prior['rows'][1]['historical_id']=prior['rows'][0]['historical_id']
        with self.assertRaises(ValueError):summarize(self.previous,self.native,prior)
