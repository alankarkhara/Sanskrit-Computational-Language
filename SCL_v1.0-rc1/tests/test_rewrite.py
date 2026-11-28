import unittest
from scl import SCLError, compile_source, run

class RewriteTests(unittest.TestCase):
    def output(self,source):
        output=[]
        run(source,output=lambda *x:output.append(' '.join(map(str,x))))
        return output
    def test_basic(self):
        self.assertEqual(self.output('niyama n prādhānya 1: x + 0 => x; darśaya(9+0);'),['9'])
    def test_priority(self):
        s='niyama a prādhānya 1: x+0 => 111; niyama b prādhānya 2: x+0 => x; darśaya(8+0);'
        self.assertEqual(self.output(s),['8'])
    def test_ambiguity(self):
        s='niyama a prādhānya 1: x+0 => x; niyama b prādhānya 1: x+0 => 2; darśaya(8+0);'
        with self.assertRaisesRegex(SCLError,'Ambiguous'): compile_source(s)
    def test_cycle(self):
        s='niyama a prādhānya 1: x+0 => 0+x; niyama b prādhānya 1: 0+x => x+0; darśaya(8+0);'
        with self.assertRaisesRegex(SCLError,'cycle'): compile_source(s)
    def test_budget(self):
        s='niyama a prādhānya 1: x+0 => x; darśaya((8+0)+0);'
        with self.assertRaisesRegex(SCLError,'budget'): compile_source(s,max_rewrites=1)
    def test_free_var(self):
        with self.assertRaisesRegex(SCLError,'unbound'): compile_source('niyama a prādhānya 1: x+0 => y;')
    def test_ir(self):
        ir=compile_source('niyama a prādhānya 3: x+0 => x; darśaya(5+0);')
        self.assertEqual(ir['version'],'SCL-IR/0.4')
        self.assertEqual(ir['rewrite_count'],1)
    def test_repeat_pattern_variable(self):
        self.assertEqual(self.output('niyama a prādhānya 1: x-x => 0; darśaya(7-7);'),['0'])
        self.assertEqual(self.output('niyama a prādhānya 1: x-x => 0; darśaya(7-6);'),['1'])

if __name__=='__main__': unittest.main()
