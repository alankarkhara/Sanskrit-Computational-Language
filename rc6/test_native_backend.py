import os,unittest
from rc6.native_backend import NativeBackend
@unittest.skipUnless(os.environ.get('SCL_NATIVE_BINARY'),'native research binary not configured')
class NativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=NativeBackend(os.environ['SCL_NATIVE_BINARY'])
    def check(self,r,expected):
        a=self.d.derive(r); self.assertEqual(a['status'],'derived' if expected else 'no_derivation_returned')
        self.assertEqual({v['surface_slp1'] for v in a['variants']},set(expected))
        self.assertFalse(a['authorized']);self.assertFalse(a['executed'])
        for v in a['variants']:self.assertTrue(v['history']);self.assertIn('rule_choices',v)
        return a
    def test_verb(self):
        self.check(dict(mode='tinanta',expression='(tiN (:DAtu (BU BvAdi)) (Lat kartari Prathama Eka))',dhatu_pada='Parasmaipada'),['Bavati'])
    def test_artha(self):
        self.check(dict(mode='taddhita',expression='(tadDita (:prAtipadika upagu) aR (arTa TasyaApatyam))'),['Opagava'])
    def test_artha_negative(self):
        self.check(dict(mode='taddhita',expression='(tadDita (:prAtipadika SuBamyA) iY (arTa TasyaApatyam))'),[])
    def test_upapada(self):
        self.check(dict(mode='krdanta',expression=r'(kft (:DAtu (qukf\Y tanAdi)) aR (upapada kumBa))'),['kumBakAra'])
    def test_compound(self):
        self.check(dict(mode='samasa',expression='(samAsa avyayIBAva (:avyaya upa) (:sup (:nyAp kumArI) strI dvitIyA eka))'),['upakumAri'])
    def test_sandhi(self):
        self.check(dict(mode='sandhi',words=['rAma','iti']),['rAmeti'])
    def test_stri(self):
        self.check(dict(mode='stri',expression='(strI (:prAtipadika aja))'),['ajA'])
    def test_avyaya_explicit_slots(self):
        self.check(dict(mode='subanta',expression='(sup (:tadDita (:prAtipadika Sukla) cvi) Pum Saptami Bahu)'),['SuklI'])
    def test_vakya(self):
        self.check(dict(mode='vakya',expression='(vAkya (:sup (:prAtipadika rAma) puM praTamA eka) (:tiN (:DAtu (BU BvAdi)) (Lat kartari praTama eka)))'),['rAmoBavati'])
    def test_invalid_constraint_not_weakened(self):
        a=self.d.derive(dict(mode='taddhita',expression='(tadDita (:prAtipadika upagu) aR (arTa invented))'))
        self.assertEqual(a['status'],'unsupported_request');self.assertFalse(a['variants'])
    def test_closed_fields(self):
        a=self.d.derive(dict(mode='sandhi',words=['rAma','iti'],unknown=True))
        self.assertEqual(a['status'],'unsupported_request')
