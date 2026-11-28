import unittest
from grammar import ContextEngine,ContextError,GRAMMAR_RULES
from scl import run,SCLError

class ContextBetaTests(unittest.TestCase):
    def setUp(self): self.c=ContextEngine()
    def test_ambiguous_before_context(self):
        self.assertEqual(len(self.c.morphology.analyze('rāmābhyām')),3)
    def test_predicate_resolves_dative(self):
        c=self.c.candidates('rāmābhyām','dadāti')
        self.assertEqual([(x.vibhakti,x.karaka) for x in c],[('caturthī','sampradāna')])
    def test_different_predicate_resolves_ablative(self):
        c=self.c.candidates('rāmābhyām','gacchati')
        self.assertEqual([(x.vibhakti,x.karaka) for x in c],[('pañcamī','apādāna')])
    def test_instrument_resolves_instrumental(self):
        c=self.c.candidates('rāmābhyām','karoti')
        self.assertEqual([(x.vibhakti,x.karaka) for x in c],[('tṛtīyā','karaṇa')])
    def test_role_not_in_frame_rejected(self):
        with self.assertRaises(ContextError):self.c.candidates('rāmam','paṭhati','karaṇa')
    def test_unknown_form_not_invented(self):self.assertEqual(self.c.candidates('anupalabdha','dadāti'),())
    def test_provenance_registry(self):
        c=self.c.candidates('rāmam','paṭhati','karma')
        self.assertEqual(len(c),1)
        self.assertTrue(all(k in GRAMMAR_RULES for k in c[0].provenance[1:]))
        self.assertTrue(all(v['sutra_reference'] is None for v in GRAMMAR_RULES.values()))
    def test_unicode_nfc(self):self.assertEqual(self.c.candidates('ra\u0304mam','paṭhati'),self.c.candidates('rāmam','paṭhati'))
    def test_builtin_count(self):
        out=[];run('darśaya(kārakasaṅkhyā("rāmābhyām", "dadāti"));',output=lambda *a:out.append(a))
        self.assertEqual(out,[(1,)])
    def test_builtin_role(self):
        out=[];run('darśaya(kārakaparīkṣā("rāmābhyām", "dadāti", "sampradāna"));',output=lambda *a:out.append(a))
        self.assertEqual(out,[(True,)])
    def test_bad_role_rejected(self):
        with self.assertRaises(SCLError):run('darśaya(kārakaparīkṣā("rāmam", "paṭhati", "karaṇa"));')
    def test_builtin_arity(self):
        with self.assertRaises(SCLError):run('darśaya(kārakasaṅkhyā("rāmam"));')
