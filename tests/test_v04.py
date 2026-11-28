import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scl import run, compile_source, SCLError, analyze_form
class VersionFour(unittest.TestCase):
    def out(self,source):
        got=[];run(source, output=lambda *a: got.append(' '.join(map(str,a))));return got
    def test_morphology(self):
        self.assertEqual(analyze_form('rāmeṇa')['case'],'tṛtīyā')
        self.assertEqual(self.out('darśaya(vibhakti("rāmeṇa"));darśaya(mūlarūpa("rāmāya"));'),['tṛtīyā','rāma'])
    def test_nfc(self):
        self.assertEqual(analyze_form('ra\u0304men\u0323a')['case'],'tṛtīyā')
    def test_unsupported(self):
        with self.assertRaisesRegex(SCLError,'Unsupported Sanskrit form'): self.out('darśaya(vibhakti("nadī"));')
    def test_role_pass(self):
        self.assertEqual(self.out('kāryam f(x:pāṭha @karaṇa)->pāṭha {pratyāvartaya x;} darśaya(f(karaṇa=padam("rāmeṇa")));'), ['rāmeṇa'])
    def test_role_reject(self):
        with self.assertRaisesRegex(SCLError,'Grammatical role mismatch'):
            self.out('kāryam f(x:pāṭha @karaṇa)->pāṭha {pratyāvartaya x;} darśaya(f(karaṇa=padam("rāmam")));')
    def test_role_legacy_numbers(self):
        self.assertEqual(self.out('kāryam f(x:saṅkhyā @karaṇa)->saṅkhyā {pratyāvartaya x;} darśaya(f(karaṇa=4));'),['4'])
    def test_purity_skips_effectful_rule(self):
        src='niyama z prādhānya 20: x * 0 => 0; kāryam f()->saṅkhyā {darśaya("called");pratyāvartaya 3;} darśaya(f()*0);'
        self.assertEqual(self.out(src),['called','0'])
    def test_type_builtin(self):
        with self.assertRaisesRegex(SCLError,'Static type error'): compile_source('darśaya(vibhakti(2));')
    def test_ir_certificate(self):
        ir=compile_source('niyama n prādhānya 2: x + 0 => x; darśaya(3);')
        self.assertTrue(ir['rules'][0]['structural_termination_certificate'])
        self.assertEqual(ir['version'],'SCL-IR/0.4')
if __name__=='__main__':unittest.main()
