import unittest
from rc5.e11 import *
class E11(unittest.TestCase):
    def test_roundtrip(self):
        for c in manifest()['cases']:
            ir=unique(c['source']);self.assertEqual(project(ir),c['expected']);self.assertEqual(from_projection(project(ir)),ir)
            for a in ARMS[1:]:self.assertEqual(check_wire(a,render(a,ir)),ir)
    def test_prompts(self):
        for a in ('plain_text','rc4'):
            s=prompt(a,'sender',manifest()['cases'][0]['source'])[0]['content'];self.assertNotIn('S5',s);self.assertNotIn('Example response',s)
        for a in ARMS:self.assertEqual(prompt(a,'sender','x')[0]['content'].count('Example input:'),2)
    def test_failures_counted(self):
        for mode in ('free','controlled'):
            r=run(manifest(),lambda m:dict(text='[bad]',usage={'total_tokens':10}),mode,fixture=True)
            self.assertEqual(len(r['rows']),20)
            for a in ARMS:self.assertEqual(r['totals'][a]['outcomes']['failed_representation'],5);self.assertEqual(r['totals'][a]['tokens'],50)
    def test_controlled_oracle(self):
        mapping={render(a,unique(c['source'])):canonical(c['expected']) for c in manifest()['cases'] for a in ARMS}
        r=run(manifest(),lambda m:dict(text=mapping[m[-1]['content']],usage=None),'controlled',fixture=True)
        self.assertTrue(all(x['outcome']=='correct_usable' and len(x['stages'])==3 for x in r['rows']))
    def test_wrong_meaning(self):
        p=canonical(manifest()['cases'][1]['expected']);r=run(manifest(),lambda m:dict(text=p,usage=None),'controlled',fixture=True)
        self.assertEqual(sum(x['outcome']=='wrong_plan' for x in r['rows']),16)
    def test_hold(self):
        r=run(manifest(),lambda m:dict(text='null',usage=None),'controlled',fixture=True)
        self.assertTrue(all(x['outcome']=='inappropriate_hold' for x in r['rows']))
