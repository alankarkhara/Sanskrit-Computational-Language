import unittest
from rc5.model_transport_trial import *

class Trial(unittest.TestCase):
    def fixture(self,mutate=False):
        data=manifest(); wires={compact_json(compile_clause(c['source'])['candidates'][0]):c['source'] for c in data['cases']}
        state={}
        def call(messages):
            system=messages[0]['content']; src=messages[1]['content']
            if 'Incoming format:' in system:
                return dict(text='null' if mutate else state['json'],usage=None)
            ir=decode_compact_json(src) if src in wires else compile_clause(src)['candidates'][0]
            state['json']=compact_json(ir)
            if FORMATS['rc5'] in system: wire=encode(ir)
            elif FORMATS['typed_json'] in system: wire=compact_json(ir)
            elif FORMATS['rc4'] in system: wire=wires[state['json']]
            else: wire='Fixture prose (not a model interpretation)'
            return dict(text=wire,usage=None)
        return run(data,call,model='fixture',fixture=True)
    def test_fixture(self):
        r=self.fixture(); self.assertEqual(len(r['rows']),20);self.assertTrue(all(x['outcome']=='correct_usable' and len(x['stages'])==6 for x in r['rows']));self.assertTrue(all(v['tokens'] is None for v in r['totals'].values()))
    def test_hold(self):
        r=self.fixture(True);self.assertTrue(all(x['outcome']=='inappropriate_hold' for x in r['rows']))
    def test_failures(self):
        r=run(manifest(),lambda _:dict(text='bad',usage=None),model='fixture',fixture=True);self.assertEqual(len(r['rows']),20);self.assertTrue(all(x['outcome']=='failed_representation' for x in r['rows']))
    def test_gold_not_sent(self):
        r=self.fixture();self.assertTrue(all('expected' not in m for row in r['rows'] for stage in row['stages'] for m in stage['messages']))
if __name__=='__main__':unittest.main()
