import unittest
from rc5.e13 import *
class E13(unittest.TestCase):
    def test_all_codecs(self):
        for c in manifest()['cases']:
            ir=unique(c['source']); self.assertEqual(project(ir),c['expected'])
            for a in ARMS:self.assertEqual(decode_wire(a,render(a,ir)),ir)
    def test_equal_model_boundary(self):
        for c in manifest()['cases']:
            ir=unique(c['source']); self.assertTrue(all(messages(decode_wire(a,render(a,ir)))==messages(ir) for a in ARMS))
    def test_invalid_prose(self):
        with self.assertRaises(ValueError):decode_wire('plain_text','Rama reads.')
    def test_fixture(self):
        r=run(manifest(),lambda m:dict(text=m[-1]['content'],usage={'total_tokens':10}),fixture=True)
        self.assertEqual(len(r['rows']),25);self.assertTrue(all(x['outcome']=='correct_usable' for x in r['rows']));self.assertTrue(all(v['calls']==15 for v in r['totals'].values()))
    def test_wrong(self):
        r=run(manifest(),lambda m:dict(text=canonical(manifest()['cases'][0]['expected'])),fixture=True)
        self.assertEqual(sum(x['ever_wrong'] for x in r['rows']),20)
    def test_invalid_and_hold(self):
        for response,outcome in [('bad','failed_representation'),('null','inappropriate_hold')]:
            r=run(manifest(),lambda m:dict(text=response),fixture=True);self.assertTrue(all(x['outcome']==outcome for x in r['rows']))
    def test_runtime_error(self):
        def fail(m):raise RuntimeError('fixture failure')
        r=run(manifest(),fail,fixture=True);self.assertTrue(all(x['outcome']=='inference_error' for x in r['rows']))

    def test_morph_payload(self):
        r=run(manifest(),lambda m:dict(text=m[-1]['content']),fixture=True)
        self.assertEqual(r['totals']['rc5_morph']['wire_bytes'],417)
        self.assertEqual(r['totals']['rc5']['wire_bytes'],606)
        self.assertEqual(r['totals']['typed_json']['wire_bytes'],894)
        self.assertIsNone(r['totals']['rc5_morph']['tokens'])
