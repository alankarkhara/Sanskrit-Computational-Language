import unittest
from rc5.e47_efficiency import run, parse_output
class E47(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=run()
    def test_preflight(self):
        self.assertEqual(len(self.r['rows']),540)
        for a,s in self.r['summary'].items():
            self.assertEqual(s['protected_exact'],108)
            self.assertEqual(s['requested'],108 if a=='A' else 12)
            self.assertEqual(s['attempted'],0)
            self.assertIsNone(s['actual_tokens'])
    def test_dictionary_control(self):
        for j in range(0,540,5):
            g={r['arm']:r for r in self.r['rows'][j:j+5]}
            self.assertEqual(len({r['record_sha256'] for r in g.values()}),1)
            self.assertEqual(g['D']['total_bytes'],g['E']['total_bytes'])
            self.assertEqual(g['D']['prompt_sha256'],g['E']['prompt_sha256'])
            self.assertEqual(len({r['context_bytes'] for r in g.values()}),1)
    def test_parser(self):
        self.assertEqual(parse_output('{"action":"hold","reason":"unknown"}')['action'],'hold')
        for text in ['bad','[]','{"action":"execute","reason":"x"}','{"action":"hold","reason":true}','{"action":"hold","reason":"x","authorized":true}']:
            self.assertIsNone(parse_output(text))
