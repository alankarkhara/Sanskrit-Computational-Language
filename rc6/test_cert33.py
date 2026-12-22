"""CERT33 translation and evidence integrity regression tests."""
from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from rc6.bridge_translate33 import Translator,translate
from rc6.accent_translate33 import translate as accent
from rc6.kashika_cert import tokens
from rc6.native_audit33 import replay

def t(s):
    return [v for v,_ in tokens(s)]

class Cert33(unittest.TestCase):
    def test_nama_and_nested_compound(self):
        x=Translator('kashika_1_4.rs',{})
        q,e=x.request('assert_has_tip',[t('&[]'),t('&Dhatu::nama(p("rAjan"), Some(Sanadi::kyac))'),t('Lat'),t('&["rAjIyati"]')])
        self.assertIn('(:nAmaDAtu (:prAtipadika rAjan) kyac)',q['expression']);self.assertEqual(e,['rAjIyati'])
        x=Translator('kashika_4_1.rs',{})
        q,e=x.request('assert_has_taddhita',[t('&dvigu("dvi","mAtf",false)'),t('T::aR'),t('&["dvEmAtura"]')])
        self.assertIn('(:samAsa dvigu',q['expression'])
        q2,_=x.request('assert_has_taddhita',[t('&dvigu("dvi","mAtf",true)'),t('T::aR'),t('&["dvEmAtura"]')])
        self.assertIn('samAhAradvigu',q2['expression']);self.assertNotEqual(q,q2)
    def test_qualified_semantics(self):
        x=Translator('kashika_6_3.rs',{'samjna':t('SamasaArtha::Samjnayam')})
        q,_=x.request('assert_has_artha_tatpurusha',[t('"tvac"'),t('"sAra"'),t('Saptami'),t('samjna'),t('&["tvacisAra"]')])
        self.assertIn('Pum Saptami Eka',q['expression']);self.assertIn('(arTa Samjnayam)',q['expression'])
    def test_reject_surface_constraints_and_unknown_alias(self):
        x=Translator('kashika_1_1.rs',{})
        for val in ['create_krdanta("x",&[],&d("BU",Bhvadi),Krt::kta)','create_upapada_krdanta("x","y",&[],&d("BU",Bhvadi),Krt::kta)','evil("x")']:
            with self.assertRaises(ValueError):x.stem(t(val))
        with self.assertRaises(ValueError):x.krt(t('kta'))
        x=Translator('kashika_1_1.rs',{'a':['b'],'b':['a']})
        with self.assertRaises(ValueError):x.resolve(['a'])
    def test_verified_fixed_gana_closure(self):
        x=Translator('kashika_7_2.rs',{'kutadi':t('|u| d_kutadi(u, Tudadi)')})
        s=x.root(t('kutadi("RU")'));self.assertIn('(antargana Kutadi)',s)
        self.assertIn('(RU Tudadi)',s)
        with self.assertRaises(ValueError):Translator('x',{'f':t('|u| arbitrary(u)')}).root(t('f("RU")'))
    def test_ignored_and_panics_separate(self):
        s='''#[test]
fn sutra_1_1_1() { assert_has_tip(&[], &d("BU",Bhvadi), Lat, &["Bavati"]); }
#[ignore]
#[test]
fn sutra_1_1_2() { assert_has_tip(&[], &d("BU",Bhvadi), Lat, &["Bavati"]); }
#[should_panic]
#[test]
fn sutra_1_1_3() { assert_has_tip(&[], &d("BU",Bhvadi), Lat, &["Bavati"]); }
'''
        rows=[dict(file='kashika_1_1.rs',line=i*3-1 if i==1 else (5 if i==2 else 8),function=f'sutra_1_1_{i}',helper='assert_has_tip',source_rule_id=f'1.1.{i}') for i in (1,2,3)]
        with tempfile.TemporaryDirectory() as d:
            Path(d,'kashika_1_1.rs').write_text(s)
            a,_=translate(d,rows,True);self.assertEqual([r['source_ignored'] for r in a],[False,True])
            a,_=translate(d,rows,False);self.assertEqual(len(a),1)
    def test_accent_flag_and_reject_unknown_tester(self):
        s='''#[test]
fn sutra_6_1_211() {
 let s = get_tester();
 s.assert_has_sup_6s("asmad", Pum, &["ma/ma", "me/"]);
}
#[test]
fn sutra_6_1_212() {
 let s = unknown();
 s.assert_has_sup_6s("asmad", Pum, &["ma/ma"]);
}
'''
        with tempfile.TemporaryDirectory() as d:
            for name in ('kashika_1_1.rs','kashika_3_1.rs','kashika_6_2.rs'):Path(d,name).touch()
            Path(d,'kashika_6_1.rs').write_text(s)
            a=accent(d,[]);self.assertEqual(len(a),1);self.assertTrue(a[0]['request']['svaras']);self.assertEqual(a[0]['expected'],['ma/ma','me/'])
    def test_native_ledger_strata_and_mismatch(self):
        ids=[f'1.1.{i}' for i in range(1,3984)]
        ledger=[dict(rule_id=i,cert32_combined_native_evidence=str(n<2670)) for n,i in enumerate(ids)]
        import json
        rows=[dict(request={'mode':'subanta','expression':str(j)},expected=['x'],source_ignored=j==1) for j in range(3)]
        answers={}
        for j,row in enumerate(rows):
            answers[json.dumps(row['request'],sort_keys=True)]=dict(status='derived',variants=[dict(surface_slp1='y' if j==2 else 'x',history=[dict(code=ids[2670+j],source='Ashtadhyayi')])])
        with tempfile.NamedTemporaryFile() as f,patch('rc6.native_audit33.run',return_value=(answers,answers)):
            s,w,_,_,rem=replay(f.name,rows,ledger)
        self.assertEqual(s['native_gain'],1);self.assertEqual(s['separate_forced_new_ids'],1)
        self.assertIn(ids[2671],rem);self.assertIn(ids[2672],rem)
    def test_gap_index_no_false_certification(self):
        from rc6.gap_index33 import index
        with tempfile.TemporaryDirectory() as d:
            Path(d,'a.rs').write_text('// "1.1.1"\np.run("1.1.2", |_| {});\n')
            r=index(d,['1.1.1','1.1.2','1.1.3'],[dict(source_rule_id='1.1.1',file='f.rs',line=3,status='not_translated',helper='assert_x')],[dict(rule_id=f'1.1.{i}',source_taxonomy=['vidhi']) for i in (1,2,3)])
            self.assertEqual([x['category'] for x in r],['fixture_available_no_code_literal','candidate_native_source','no_literal_or_indexed_fixture'])
            self.assertFalse(any(x['independent_normative_certified'] for x in r))
    def test_documentation_generator_is_deterministic(self):
        from rc6.code_docs33 import generate
        with tempfile.TemporaryDirectory() as d:
            Path(d,'f.py').write_text('"""Example."""\nfrom rc6.review import fingerprint\nclass X:\n def run(self, a=1):\n  """Execute fixture."""\n  return a\n')
            a=generate(d);self.assertEqual(a,generate(d));self.assertIn('X.run(self, a=1)',a);self.assertIn('rc6.review',a)
