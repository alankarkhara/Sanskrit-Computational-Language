"""Explicit constraint translation and safety diagnostics."""
import unittest
from rc6.bridge_translate88 import Translator88, _tokens
from rc6.kashika_cert import call
from rc6.bridge_translate87 import Translator87
def tx(file='kashika_2_1.rs',**bindings):
    return Translator88(file,{k:_tokens(v) for k,v in bindings.items()})
class Cert88(unittest.TestCase):
    def test_krdanta(self):
        s=tx().stem(_tokens('create_krdanta("BUta", &[], &d("BU", Bhvadi), Krt::kta)'))
        self.assertIn('(require BUta)',s)
        self.assertIn('(:DAtu (BU Bhvadi)',s)
    def test_legacy_rejects(self):
        with self.assertRaises(ValueError):Translator87('kashika_2_1.rs',{}).stem(_tokens('create_krdanta("BUta", &[], &d("BU", Bhvadi), Krt::kta)'))
    def test_kta(self):
        s=tx().stem(_tokens('create_kta("BUta", &[], &d("BU", Bhvadi))'))
        self.assertIn('kta (require BUta)',s)
    def test_upapada(self):
        s=tx().stem(_tokens('create_upapada_krdanta("x", "go", &[], &d("pac", Bhvadi), Krt::kta)'))
        self.assertIn('(upapada (:sup (:prAtipadika go) Pum Prathama Eka)) (require x)',s)
    def test_taddhita(self):
        s=tx().stem(_tokens('create_taddhitanta("kanizWa", "yuvan", T::izWan)'))
        self.assertEqual(s,'(:tadDita (:prAtipadika yuvan) izWan (require kanizWa))')
    def test_chain(self):
        s=tx().stem(_tokens('taddhitanta("yuvan", T::izWan).with_require("kanizWa")'))
        self.assertEqual(s,'(:tadDita (:prAtipadika yuvan) izWan (require kanizWa))')
    def test_stri_artha(self):
        s=tx().stem(_tokens('create_stryanta("kumArI", "kumAra").with_artha(StriArtha::VayasiPrathame)'))
        self.assertEqual(s,'(:strI (:prAtipadika kumAra) (require kumArI) (arTa VayasiPrathame))')
    def test_exact_source_pin_not_target(self):
        t=tx(b='create_krdanta("BUta", &[], &d("BU", Bhvadi), Krt::kta)')
        x,e=t.request(*call(_tokens('assert_has_sup_1s(&b, Pum, &["BUtaH"])')))
        y,f=t.request(*call(_tokens('assert_has_sup_1s(&b, Pum, &["other"])')))
        self.assertEqual(x,y);self.assertNotEqual(e,f)
    def test_nonliteral_pin(self):
        for s in ['other','"Būta"','""','"BUtaH!"']:
            with self.assertRaises(ValueError):tx().stem(_tokens(f'create_krdanta({s}, &[], &d("BU", Bhvadi), Krt::kta)'))
    def test_double_pin(self):
        with self.assertRaises(ValueError):tx().stem(_tokens('create_taddhitanta("kanizWa", "yuvan", T::izWan).with_require("yavizWa")'))
    def test_unsupported_base_pin(self):
        with self.assertRaises(ValueError):tx().stem(_tokens('phit("paca").with_require("paca")'))
    def test_shadowed_constructor(self):
        with self.assertRaises(ValueError):tx(create_krdanta='other').stem(_tokens('create_krdanta("BUta", &[], &d("BU", Bhvadi), Krt::kta)'))
    def test_label_distinct_from_constraint(self):
        s=tx().stem(_tokens('create_artha_taddhita("label", "vfka", AyudhaJiviSangha, T::weRyaR)'))
        self.assertNotIn('require',s)
        self.assertIn('(arTa AyudhaJiviSangha)',s)
    def test_fixture_inventory_no_target_conversion(self):
        # Census ledger is native input evidence, not a match count.
        import json
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        new=json.loads((root/'research/rc6/cert88/required-fixtures.json').read_text())
        self.assertEqual(len(new),220)
        self.assertTrue(all('(require ' in x['request']['expression'] for x in new))
    def test_filter_not_expected_dependent(self):
        import importlib.util
        from pathlib import Path
        p=Path(__file__).resolve().parents[1]/'research/rc6/cert88/audit.py'
        spec=importlib.util.spec_from_file_location('cert88_audit',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        row=dict(request=dict(mode='tinanta'),helper='assert_has_tip',expected=['arbitrary'])
        v=dict(surface_slp1='pacad',rule_choices=[])
        self.assertEqual(m.projection(row,v),['bad_final'])
        self.assertEqual(m.projection(dict(row,expected=['pacad']),v),['bad_final'])
        v=dict(surface_slp1='paca',rule_choices=[dict(rule='Ashtadhyayi("8.4.59")',decision='Decline')])
        self.assertEqual(m.projection(row,v),[])
        v['rule_choices'][0]['decision']='Accept'
        self.assertEqual(m.projection(row,v),['accepted_8.4.59'])
