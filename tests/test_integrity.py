import unittest
from scl import SCLError, InflectedForm, compile_source, run

class IntegrityTests(unittest.TestCase):
    def out(self, src, **kwargs):
        out=[]; run(src, output=lambda *a: out.append(' '.join(map(str,a))), **kwargs)
        return out
    def test_alias_role_bypass_closed(self):
        code='mūlyam p = padam("rāmam"); kāryam f(x:pāṭha @karaṇa)->pāṭha { pratyāvartaya x; } darśaya(f(karaṇa=p));'
        with self.assertRaisesRegex(SCLError, 'Grammatical role mismatch'): self.out(code)
    def test_return_provenance(self):
        code='kāryam id(x:pāṭha)->pāṭha {pratyāvartaya x;} kāryam f(x:pāṭha @karaṇa)->pāṭha {pratyāvartaya x;} darśaya(f(karaṇa=id(padam("rāmam"))));'
        with self.assertRaisesRegex(SCLError, 'Grammatical role mismatch'): self.out(code)
    def test_alias_approved(self):
        code='mūlyam p = padam("rāmeṇa"); kāryam f(x:pāṭha @karaṇa)->pāṭha {pratyāvartaya x;} darśaya(f(karaṇa=p));'
        self.assertEqual(self.out(code), ['rāmeṇa'])
    def test_legacy_unmarked_text(self):
        self.assertEqual(self.out('kāryam f(x:pāṭha @karaṇa)->pāṭha {pratyāvartaya x;} darśaya(f(karaṇa="rāmam"));'),['rāmam'])
    def test_checked_does_not_erase_dynamic_variables(self):
        src='niyama n prādhānya 2: x*0=>0; mūlyam a:saṅkhyā=7; darśaya(a*0);'
        self.assertEqual(self.out(src, rewrite_policy='checked'),['0'])
        self.assertEqual(compile_source(src,rewrite_policy='checked')['rewrite_count'],0)
    def test_checked_ground_equivalent(self):
        src='niyama n prādhānya 2: x*0=>0; darśaya((9+2)*0);'
        self.assertEqual(compile_source(src,rewrite_policy='checked')['rewrite_count'],1)
    def test_checked_ground_incorrect_skipped(self):
        src='niyama n prādhānya 2: x+0=>3; darśaya(9+0);'
        self.assertEqual(self.out(src,rewrite_policy='checked'),['9'])
        self.assertEqual(compile_source(src,rewrite_policy='checked')['rewrite_count'],0)
    def test_checked_floating_unsafe_skipped(self):
        src='niyama n prādhānya 2: x*0=>0; darśaya(2.5*0);'
        self.assertEqual(compile_source(src,rewrite_policy='checked')['rewrite_count'],0)
    def test_schema(self):
        ir=compile_source('darśaya(1);',rewrite_policy='checked')
        self.assertEqual(ir['version'],'SCL-IR/0.4')
        self.assertEqual(ir['ir_schema'],{'major':0,'minor':4,'patch':1})
    def test_unknown_policy(self):
        with self.assertRaises(SCLError): compile_source('',rewrite_policy='unsafe')

if __name__=='__main__': unittest.main()
