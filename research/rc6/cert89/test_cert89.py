"""CERT89 source identity and ledger invariants."""
import json,unittest
from pathlib import Path
from replay import Translator89,plans
from rc6.bridge_translate87 import _tokens
ROOT=Path(__file__).resolve().parent
class Cert89(unittest.TestCase):
    def test_enum_collision(self):
        t=Translator89('kashika_6_4.rs',{})
        self.assertEqual(t.krt(_tokens('Unadi::ati')),'uRAdi:ati~')
        self.assertEqual(t.krt(_tokens('Unadi::ati_')),'uRAdi:ati')
    def test_requirement_preserved(self):
        t=Translator89('kashika_6_4.rs',{})
        s=t.stem(_tokens('create_krdanta("mahat", &[], &d("maha~", Bhvadi), Unadi::ati)'))
        self.assertIn('uRAdi:ati~ (require mahat)',s)
    def test_corrected_census(self):
        old,new,changed=plans()
        self.assertEqual((len(old),len(new),len(changed)),(220,220,4))
        self.assertEqual([a['expected'] for a in old],[a['expected'] for a in new])
    def test_ledger(self):
        r=json.loads((ROOT/'inventory.json').read_text());b=r['bridge'];v=r['vedic']
        self.assertEqual(b['total'],b['original_translated']+sum(x['new'] for x in b['stages'].values())+b['remaining'])
        self.assertEqual((b['total'],b['remaining'],len(b['residual']),len(b['outside'])),(10118,636,636,67))
        self.assertEqual((v['strict_exact'],v['strict_remaining'],v['diagnostic_raw_accounted'],v['encoding_counterfactual']),(1430,183,182,1))
        self.assertEqual(len({(x['group'],x['source_row']) for x in v['rows']}),183)
    def test_frozen_raw(self):
        r=json.loads((ROOT/'cert88-ci-results.json').read_text())
        self.assertEqual(r['controls_passed'],13)
        self.assertEqual(sum(x['classification']=='exact' for x in r['raw_results']),210)
        self.assertEqual(sum(x['classification']=='extra_only' for x in r['raw_results']),6)
        self.assertEqual(sum(x['classification']=='different' for x in r['raw_results']),4)
if __name__=='__main__':unittest.main()
