import pathlib
import sys
import unittest
import unicodedata
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from scl import run,SCLError

class InterpreterTests(unittest.TestCase):
    def capture(self,source):
        lines=[]
        run(source,output=lambda *args: lines.append(' '.join(map(str,args))))
        return lines
    def test_math(self):
        self.assertEqual(self.capture('darśaya(2 + 3 * 4); darśaya((2 + 3) * 4);'),['14','20'])
    def test_unicode_nfc(self):
        name=unicodedata.normalize('NFD','saṅkhyā')
        self.assertEqual(self.capture(f'mūlyam {name} = 3; darśaya(saṅkhyā);'),['3'])
    def test_function(self):
        self.assertEqual(self.capture('kāryam varga(x: saṅkhyā) -> saṅkhyā { pratyāvartaya x*x } darśaya(varga(7))'),['49'])
    def test_named_arguments_any_order(self):
        code='kāryam yog(a: saṅkhyā @kartā, b: saṅkhyā @karma) -> saṅkhyā {pratyāvartaya a-b} darśaya(yog(b=2,a=9))'
        self.assertEqual(self.capture(code),['7'])
    def test_conditional_loop(self):
        self.assertEqual(self.capture('parivartya n: saṅkhyā = 0 yāvat n < 3 { n = n + 1 } yadi n == 3 { darśaya(satya) }'),['True'])
    def test_immutable(self):
        with self.assertRaisesRegex(SCLError,'immutable'): self.capture('mūlyam x=2 x=3')
    def test_types(self):
        with self.assertRaisesRegex(SCLError,'Expected saṅkhyā'): self.capture('mūlyam x: saṅkhyā = "a"')
    def test_missing_arg(self):
        with self.assertRaisesRegex(SCLError,'Missing'): self.capture('kāryam f(x: saṅkhyā) { darśaya(x) } f()')
    def test_step_limit(self):
        with self.assertRaisesRegex(SCLError,'step limit'): run('yāvat satya {}', max_steps=30)
    def test_division_zero(self):
        with self.assertRaisesRegex(SCLError,'division by zero'): self.capture('darśaya(1/0)')
    def test_comment_string(self):
        self.assertEqual(self.capture('darśaya("# hello") # comment'),['# hello'])
    def test_boolean(self):
        self.assertEqual(self.capture('darśaya(satya ca na asatya)'),['True'])
    def test_examples(self):
        root=pathlib.Path(__file__).resolve().parents[1]
        for f in (root/'examples').glob('*.scl'):
            with self.subTest(name=f.name): self.assertTrue(self.capture(f.read_text(encoding='utf-8')))

if __name__=='__main__': unittest.main()
