import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scl import run, SCLError, compile_source
class AuditRegressions(unittest.TestCase):
    def output(self, source):
        out=[]
        run(source,output=lambda *x: out.append(' '.join(map(str,x))))
        return out
    def test_undefined_name_not_erased(self):
        with self.assertRaisesRegex(SCLError, 'Undefined variable'):
            compile_source('niyama z prādhānya 2: x * 0 => 0; darśaya(aparicita * 0);')
    def test_invalid_addition_not_masked(self):
        with self.assertRaises(SCLError):
            compile_source('niyama n prādhānya 2: x + 0 => x; darśaya("text" + 0);')
    def test_division_error_not_erased(self):
        with self.assertRaisesRegex(SCLError, "division by zero"):
            self.output('niyama z prādhānya 2: x * 0 => 0; darśaya((1 / 0) * 0);')
    def test_legacy_numeric_rewrite_preserved(self):
        self.assertEqual(self.output('niyama z prādhānya 2: x * 0 => 0; mūlyam a:saṅkhyā = 7; darśaya(a * 0);'), ['0'])
    def test_builtin_shadow_rejected(self):
        with self.assertRaisesRegex(SCLError,'reserved'):
            compile_source('kāryam padam(x:pāṭha)->pāṭha {pratyāvartaya x;}')
