import json,os,unittest
from copy import deepcopy
from pathlib import Path
from closure_ledger import summarize
HERE=Path(__file__).resolve().parent
class Ledger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior=json.loads((HERE.parent/'cert71/closure-result.json').read_text())
        cls.native=json.loads(Path(os.environ['CERT72_NATIVE_EVIDENCE']).read_text())
    def test_exact(self):
        r=summarize(self.prior,self.native)
        self.assertEqual((r['bounded_substantive'],r['safe_operational_dispositions'],r['bounded_adjudication_open']),(47,47,0))
        self.assertEqual(r['independent_approvals'],0)
        self.assertFalse(r['universal_normative_inventory_certified'])
        self.assertFalse(r['historical_scores_adjusted'])
    def test_missing(self):
        n=deepcopy(self.native);n['rows'].pop()
        with self.assertRaises(ValueError):summarize(self.prior,n)
    def test_scope_mislabel(self):
        n=deepcopy(self.native);n['rows'][0]['report']['profiles']['kasika_cited_examples']['source_scope']='normative_exhaustive'
        with self.assertRaises(ValueError):summarize(self.prior,n)
    def test_altered_inventory(self):
        n=deepcopy(self.native)
        for key in ('actual','expected'):n['rows'][0][key]['profiles']['kasika_cited_examples'].append('invented')
        with self.assertRaises(ValueError):summarize(self.prior,n)
    def test_unauthorized(self):
        n=deepcopy(self.native);n['rows'][0]['report']['normative_authorized']=True
        with self.assertRaises(ValueError):summarize(self.prior,n)
