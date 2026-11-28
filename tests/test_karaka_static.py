import unittest
from scl import run, SCLError

class KarakaAndStaticTests(unittest.TestCase):
    def capture(self, src):
        out=[]
        run(src, output=lambda *args: out.append(' '.join(map(str,args))))
        return out
    def test_role_alias_order_independence(self):
        src='''kāryam ghaṭana(x: saṅkhyā @kartā, y: saṅkhyā @karma) -> saṅkhyā {
           pratyāvartaya x - y
        }
        darśaya(ghaṭana(karma=3, kartā=12))
        darśaya(ghaṭana(kartā=12, karma=3))'''
        self.assertEqual(self.capture(src),['9','9'])
    def test_mixed_name_and_role(self):
        src='kāryam f(x: saṅkhyā @kartā,y: saṅkhyā @karma)->saṅkhyā {pratyāvartaya x+y} darśaya(f(x=2,karma=4))'
        self.assertEqual(self.capture(src),['6'])
    def test_duplicate_role(self):
        with self.assertRaisesRegex(SCLError,'Duplicate kāraka'):
            self.capture('kāryam f(a: saṅkhyā @karma,b: saṅkhyā @karma) {}')
    def test_unknown_role(self):
        with self.assertRaisesRegex(SCLError,'Unknown kāraka'):
            self.capture('kāryam f(a: saṅkhyā @devatā) {}')
    def test_ambiguous_role_name_collision(self):
        with self.assertRaisesRegex(SCLError,'Ambiguous role alias'):
            self.capture('kāryam f(karma: saṅkhyā, x: saṅkhyā @karma) {}')
    def test_duplicate_role_binding(self):
        with self.assertRaisesRegex(SCLError,'Duplicate argument or role'):
            self.capture('kāryam f(x: saṅkhyā @karma) {} f(x=2,karma=3)')
    def test_static_type_before_side_effects(self):
        out=[]
        with self.assertRaisesRegex(SCLError,'Static type error'):
            run('darśaya("should not print") mūlyam x: saṅkhyā = "wrong"',output=lambda *args:out.append(args))
        self.assertEqual(out,[])
    def test_invalid_condition(self):
        with self.assertRaisesRegex(SCLError,'Static type error'):
            self.capture('yadi 4 { darśaya(1) }')
    def test_return_type(self):
        with self.assertRaisesRegex(SCLError,'Static type error'):
            self.capture('kāryam f()->saṅkhyā {pratyāvartaya "word"} f()')
    def test_call_type(self):
        with self.assertRaisesRegex(SCLError,'Static type error'):
            self.capture('kāryam f(x: saṅkhyā) {darśaya(x)} f("word")')
    def test_assignment_type(self):
        with self.assertRaisesRegex(SCLError,'Static type error'):
            self.capture('parivartya x: saṅkhyā=3 x="no"')
    def test_role_unknown_argument(self):
        with self.assertRaisesRegex(SCLError,'Unknown or ambiguous argument'):
            self.capture('kāryam f(x: saṅkhyā @karma) {} f(karaṇa=1)')

if __name__=='__main__': unittest.main()
