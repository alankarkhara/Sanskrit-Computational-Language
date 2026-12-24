"""Positive, negative, interaction, and precedence tests for exact helper expansion."""
import unittest
from rc6.bridge_translate87 import Translator87, _tokens
from rc6.kashika_cert import call

def tx(file='kashika_3_1.rs',**bindings):
    return Translator87(file,{k:_tokens(v) for k,v in bindings.items()})
def req(t,s):
    return t.request(*call(_tokens(s)))
class Cert87(unittest.TestCase):
    def test_nominal_suffixes(self):
        for n,aff in [('kyac','kyac'),('kyan','kyaN')]:
            self.assertEqual(tx().root(_tokens(f'{n}(p("putra"))')),f'(:nAmaDAtu (:prAtipadika putra) {aff})')
    def test_desiderative_closure(self):
        t=tx(san_d='|u, gana| san(&d(u, gana))')
        q,e=req(t,'assert_has_tip(&["pra"], &san_d("patx~", Bhvadi), Lat, &["arbitrary"])')
        self.assertIn('(upasarga pra) (sanAdi san)',q['expression'])
        q2,e2=req(t,'assert_has_tip(&["pra"], &san_d("patx~", Bhvadi), Lat, &["different"])')
        self.assertEqual(q,q2);self.assertNotEqual(e,e2)
    def test_causative_not_desiderative(self):
        t=tx(san='|u, gana| d(u, gana).with_sanadi(&[Sanadi::Ric])')
        self.assertIn('(sanAdi Ric)',t.root(_tokens('san("pac", Bhvadi)')))
    def test_nested_sanadi_order(self):
        t=tx(san_d='|u, gana| san(&d(u, gana))')
        self.assertIn('(sanAdi san Ric)',t.root(_tokens('nic(&san_d("pac", Bhvadi))')))
    def test_nama_closure_none(self):
        t=tx(nama='|prati| Dhatu::nama(p(prati), None)')
        self.assertEqual(t.root(_tokens('nama("putra")')),'(:nAmaDAtu (:prAtipadika putra))')
    def test_nama_closure_kamyac(self):
        t=tx(kamyac='|prati| Dhatu::nama(prati, Some(Sanadi::kAmyac))')
        self.assertIn('kAmyac',t.root(_tokens('kamyac(p("putra"))')))
    def test_unreviewed_closure_rejected(self):
        for c in ['|u, gana| san(&d(gana, u))','|u,gana| other(u,gana)']:
            with self.assertRaises(ValueError):tx(san_d=c).root(_tokens('san_d("pac", Bhvadi)'))
    def test_shadowed_helper_rejected(self):
        with self.assertRaises(ValueError):tx(d='|u,g| other(u,g)',san_d='|u, gana| san(&d(u, gana))').root(_tokens('san_d("pac", Bhvadi)'))
    def test_required_surface_never_dropped(self):
        for s in ['create_krdanta("x", &[], &d("pac", Bhvadi), Krt::kta)',
                  'create_taddhitanta("x", "a", T::aR)','create_stryanta("x", "a")',
                  'taddhitanta("a", T::aR).with_require("x")']:
            with self.assertRaises(ValueError):tx().stem(_tokens(s))
    def test_explicit_artha_retained(self):
        s=tx().stem(_tokens('create_artha_taddhita("label", "vfka", AyudhaJiviSangha, T::weRyaR)'))
        self.assertEqual(s,'(:tadDita (:prAtipadika vfka) weRyaR (arTa AyudhaJiviSangha))')
    def test_compound_label_ignored_only_by_helper(self):
        t=tx()
        x=t.stem(_tokens('create_bahuvrihi("x", "dvi", "pAda")'))
        self.assertEqual(x,t.stem(_tokens('create_bahuvrihi("y", "dvi", "pAda")')))
        self.assertIn('Prathama Bahu',x)
    def test_hi_scoped(self):
        s='assert_has_hi(&[], &d("hu", Juhotyadi), &["juhuDi"])'
        q,e=req(tx('kashika_6_4.rs'),s)
        self.assertIn('Lot kartari Madhyama Eka',q['expression'])
        with self.assertRaises(ValueError):req(tx(),s)
    def test_perfect_forwarding(self):
        t=tx('kashika_6_1.rs',assert_has_nal='|x, y, z| assert_has_tip(x, y, Lit, z)')
        q,e=req(t,'assert_has_nal(&[], &d("pac", Bhvadi), &["x"])')
        self.assertIn('Lit kartari Prathama Eka',q['expression'])
        with self.assertRaises(ValueError):req(tx('kashika_6_1.rs',assert_has_nal='|x,y,z| assert_has_tip(x,y,Lat,z)'), 'assert_has_nal(&[], &d("pac", Bhvadi), &["x"])')
    def test_vibhakti_upapada(self):
        s=tx().stem(_tokens('upapada_krdanta_with_vibhakti("go", Vibhakti::Dvitiya, &[], &d("pac", Bhvadi), Krt::kta)'))
        self.assertIn('(upapada (:sup (:prAtipadika go) Pum Dvitiya Eka))',s)
