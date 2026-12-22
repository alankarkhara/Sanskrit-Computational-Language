import tempfile,unittest
from pathlib import Path
from rc6.kashika_cert import Bridge,scan,tokens,call,array,TIN
from rc6.g2_backend import Deriver
class KashikaBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=Deriver();cls.b=Bridge(cls.d)
    def parse(self,s,env=None):
        name,args=call([x for x,_ in tokens(s)])
        return self.b.request(name,args,env or {})
    def test_plain_tip(self):
        r,e=self.parse('assert_has_tip(&[], &d("BU", Bhvadi), Lat, &["Bavati"])')
        self.assertEqual(r['dhatu_pada'],'Parasmaipada')
        self.assertEqual({v['surface_slp1'] for v in self.d.derive(r)['variants']},set(e))
    def test_sanadi(self):
        r,e=self.parse('assert_has_lat(&[], &nic(&d("BU", Bhvadi)), Lat, &["BAvayati"])'.replace(', Lat',''))
        self.assertEqual(r['sanadi'],['Ric'])
    def test_nominal(self):
        r,e=self.parse('assert_has_sup_2d("rAma", Pum, &["rAmO"])')
        self.assertEqual((r['vibhakti'],r['vacana']),('Dvitiya','Dvi'))
    def test_semantic_not_weakened(self):
        with self.assertRaises(ValueError):self.parse('assert_has_artha_taddhita("aSvala", Gotra, T::Pak, &["ASvalAyana"])')
    def test_nonliteral_root_rejected(self):
        with self.assertRaises(ValueError):self.parse('assert_has_tip(&[], &d_kutadi("BU", Bhvadi), Lat, &["Bavati"])')
    def test_comments_and_ignore(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'kashika_1_1.rs';p.write_text('// fn sutra_1_1_5() {}\n#[test]\n#[ignore]\nfn sutra_1_1_1() { assert_has_tip(&[], &d("BU", Bhvadi), Lat, &["Bavati"]); }')
            row=list(scan(p));self.assertEqual(len(row),1);self.assertTrue(row[0][-1])
    def test_nonliteral_expected(self):
        with self.assertRaises(ValueError):self.parse('assert_has_tip(&[], &d("BU", Bhvadi), Lat, expected)')
    def test_passive(self):
        self.assertEqual(TIN['ta_k']['prayoga'],'Karmani')
if __name__=='__main__':unittest.main()
