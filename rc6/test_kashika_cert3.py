import unittest
from rc6.kashika_cert3 import LiteralDeriver, LiteralBridge,partial_filter,classify
from rc6.kashika_cert import call,tokens
class Cert3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=LiteralDeriver();cls.b=LiteralBridge(cls.d)
    def parse(self,s):
        n,args=call([x for x,_ in tokens(s)]);return self.b.request(n,args,{})
    def test_explicit_root(self):
        r,e=self.parse('assert_has_tip(&[], &d("BU", Bhvadi), Lat, &["Bavati"])')
        self.assertEqual(r['literal_root'],dict(aupadeshika='BU',gana='Bhvadi',antargana=None))
        self.assertEqual({v['surface_slp1'] for v in self.d.derive(r)['variants']},set(e))
    def test_explicit_antargana(self):
        r,e=self.parse('assert_has_tip(&[], &d_kutadi("BU", Bhvadi), Lat, &["Bavati"])')
        self.assertEqual(self.d.root(r).antargana.name,'Kutadi')
    def test_nested_taddhita(self):
        r,e=self.parse('assert_has_sup_1s(&taddhitanta("kASi", T::WaY), Stri, &["kASikI"])')
        self.assertEqual(r['stem_expr']['mode'],'taddhita')
        self.assertEqual({v['surface_slp1'] for v in self.d.derive(r)['variants']},set(e))
    def test_no_semantic_weakening(self):
        with self.assertRaises(ValueError):self.parse('assert_has_artha_taddhita("aSvala", Gotra, T::Pak, &["ASvalAyana"])')
    def test_filter_exactly_surface_conditions(self):
        vs=[dict(surface_slp1=x) for x in ['akArzId','akArzIt','cS','abcd','aM','an']]
        self.assertEqual([x['surface_slp1'] for x in partial_filter('tinanta',vs)],['akArzIt','aM','an'])
        self.assertEqual(partial_filter('taddhita',vs),vs)
        self.assertEqual([x['surface_slp1'] for x in partial_filter('krdanta',vs)],['akArzId','akArzIt','abcd','aM','an'])
    def test_unsupported_not_pass(self):
        self.assertEqual(classify([],[],'unsupported_request'),'unsupported_request')
    def test_rule_choice_is_not_dropped(self):
        vs=[dict(surface_slp1='saMgacCati',history=[dict(canonical_rule_id='8.4.59')])]
        self.assertEqual(partial_filter('tinanta',vs),vs)
