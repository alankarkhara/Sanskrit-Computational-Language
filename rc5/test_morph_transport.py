import unittest
from rc5.morph_transport import encode,decode
from rc5.morph_benchmark import run
from rc5.canonical import compile_clause
from rc5.extended_canonical import compile_extended
from rc5.e2 import manifest,component_run

class MorphTests(unittest.TestCase):
    def test_all_candidates(self):
        rows=run();self.assertEqual(len(rows),34)
        for r in rows:
            for c in r['candidates']:
                self.assertTrue(c['exact'],r)
                self.assertLessEqual(c['bytes'],c['prior_bytes'])
    def test_ambiguity(self):
        s='rāmau devau paṭhataḥ';r=compile_clause(s)
        self.assertEqual(r['status'],'ambiguous')
        with self.assertRaises(ValueError):decode(s)
        for ir in r['candidates']:
            w=encode(ir);self.assertTrue(w.startswith('S5|'));self.assertEqual(decode(w),ir)
    def test_unknown(self):
        with self.assertRaises(ValueError):decode('rāmaḥ nonsense paṭhati')
    def test_extended(self):
        for s in ('navam rāmaḥ pustakam paṭhati','rāma, sītā pustakam paṭhati','rāmaḥ sītayā saha grāmam gacchati','sītā rāmāt vinā grāmam gacchati'):
            ir=compile_extended(s)['candidates'][0];self.assertEqual(decode(encode(ir)),ir)
    def test_e2(self):
        cases=manifest();self.assertEqual(len(cases),140)
        self.assertEqual(len({c['id'] for c in cases}),140)
        for r in component_run(cases):self.assertTrue(r['correct'],r)
