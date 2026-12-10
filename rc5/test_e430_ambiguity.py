import unittest,json
from pathlib import Path
from rc5.e430_ambiguity import freeze,score,typed_solver,native
from rc5.e431_source_control import parse
class Tests(unittest.TestCase):
    def test_frozen_comparison(self):
        r=score(freeze())['summary'];self.assertEqual(r['scl_productive']['exact'],288);self.assertEqual(r['scl_productive']['missing'],0);self.assertEqual(r['scl_productive']['extra'],0);self.assertEqual(r['json_independent_relational'],r['scl_productive']);self.assertEqual(r['json_schema_ablation']['extra'],2106)
    def test_adapter(self):
        for c in freeze():self.assertEqual(parse(c['input']['source']),c['adapter']);self.assertEqual(typed_solver(c['input']['entities'],parse(c['input']['source'])),c['oracle'])
    def test_counterexamples(self):
        base='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: '
        for s in ['saḥ navā tat paṭhati.','sā saḥ tat paṭhati.','sā paṭhati.','sā tat tat paṭhati.','yadā e2 sampanna tadā sā tat paṭhati yāvat d.','sā tat unknown.']:
            with self.assertRaises(ValueError):parse(base+s)
    def test_changed_source(self):
        c=freeze()[0];x=c['input'];s=x['source'];self.assertNotEqual(parse(s),parse(s.replace('sā tat','saḥ tat')));self.assertEqual(parse(s.replace('sā tat','tat'))['reader_gender'],None)
