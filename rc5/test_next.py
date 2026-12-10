import unittest,json
from rc5 import morph_next as m
from rc5.next_benchmark import CASES
from rc5.e2_comparison import run,messages,ARMS
from rc5.e2 import manifest
from rc5.canonical import compile_clause
class Next(unittest.TestCase):
    def test_reports(self):
        for k,s,c,e in CASES:
            w,r=m.pack_report(k,s,c);self.assertEqual(m.unpack_report(w),r);self.assertEqual(r['status'],e)
    def test_mutation_isolation(self):
        ir=compile_clause('rāmaḥ pustakam paṭhati')['candidates'][0]; w=m.encode(ir); m.decode(w)['roles'].clear();self.assertEqual(m.decode(w),ir)
    def test_ambiguous_rejected(self):
        with self.assertRaises(ValueError):m.decode('rāmau devau paṭhataḥ')
    def test_invalid_report(self):
        with self.assertRaises(ValueError):m.unpack_report('R5.2|["tam", "x", {}]')
    def test_equivalent_json(self):
        for c in manifest():self.assertEqual(messages(c,'rc5'),messages(c,'json_equivalent_tools'))
    def test_missing_observations(self):
        r=run(manifest());self.assertEqual(len(r['rows']),700);self.assertTrue(all(x['accuracy'] is None for x in r['totals'].values()));self.assertTrue(all(x['outcome']=='not_evaluated' for x in r['rows']))
    def test_failed_output(self):
        r=run(manifest()[:1],lambda _:dict(text='not json'));self.assertEqual(len(r['rows']),5);self.assertTrue(all(x['correct'] is False for x in r['rows']))
