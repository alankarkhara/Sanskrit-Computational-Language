import json,unittest
from pathlib import Path
from close92 import plans,HERE
from vedic92 import plans as vedic
class Test92(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=plans()
    def test_snapshot(self):
        self.assertEqual(self.p,json.loads((HERE/'fixture-plans.json').read_text()))
    def test_identity(self):
        self.assertEqual((len(self.p['rows']),len(self.p['blocked'])),(78,5))
        self.assertEqual(len({(r['file'],r['current_line'],r['helper']) for r in self.p['rows']+self.p['blocked']}),83)
    def test_no_invented_root(self):
        self.assertTrue(all('empty source root' in r['reason'] and 'request' not in r for r in self.p['blocked']))
    def test_vedic_routes(self):
        p=vedic();self.assertEqual(len(p),38);self.assertEqual(len({r['source_row'] for r in p}),19)
        self.assertEqual({r['request']['frame']['voice'] for r in p},{'active','middle'})
    def test_composite(self):
        self.assertEqual(sum(len(r.get('additional_checks',[])) for r in self.p['rows']),19)
