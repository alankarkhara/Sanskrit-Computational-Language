import json,unittest
from collections import Counter
from pathlib import Path
from replay90 import plans,key
from translate import Translator90
from rc6.bridge_translate87 import _tokens
HERE=Path(__file__).resolve().parent
class Cert90(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows,cls.left=plans()
    def test_partition(self):
        parent=json.loads((HERE.parent/'cert89/inventory.json').read_text())['bridge']
        self.assertEqual({key(x) for x in self.rows+self.left},{key(x) for x in parent['residual']})
        self.assertEqual((parent['translated']+len(self.rows),len(self.left)),(9802,316))
    def test_scope(self):
        self.assertEqual(Counter(x['source_ignored'] for x in self.rows),{True:27,False:293})
    def test_enum_identity(self):
        t=Translator90('kashika_6_4.rs',{})
        self.assertEqual(t.krt(_tokens('Unadi::ati')),'uRAdi:ati~')
        self.assertEqual(t.krt(_tokens('Unadi::ati_')),'uRAdi:ati')
    def test_sandhi_disagreement_preserved(self):
        contradictions=[x for x in self.rows if x['file']=='kashika_8_3.rs' and x['current_line'] in (25,26,27)]
        self.assertEqual(len(contradictions),3)
        self.assertEqual([x['request']['words'] for x in contradictions],[['pum','putraH']]*3)
        self.assertEqual(len({tuple(x['expected']) for x in contradictions}),3)
    def test_archive(self):
        archive=json.loads((HERE/'archived-replay.json').read_text())
        self.assertEqual(archive['counts'],dict(exact=298,extra_only=12,different=6,missing_only=2,unsupported=2))
        self.assertEqual([tuple(x['identity']) for x in archive['rows']],[key(x) for x in self.rows])
    def test_vedic_baseline(self):
        b=json.loads((HERE/'vedic-baseline.json').read_text())
        self.assertEqual(b['counts'],dict(exact=1430,mismatch=183))
        self.assertEqual(len({(r['group'],r['source_row']) for r in b['ledger']}),1613)
        self.assertEqual(len(b['residual_routes']),183)
        self.assertEqual(sum(len(r['candidates']) for r in b['residual_routes']),397)
        self.assertEqual(Counter(r['group'] for r in b['residual_routes']),b['by_group'])
if __name__=='__main__':unittest.main()
