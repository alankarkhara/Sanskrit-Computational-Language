import unittest
from scl import compile_source,SCLError
from proof_kernel.symbolic import certify_symbolic,verify_symbolic
from proof_kernel.integration import verify_all_certificates,verify_source_ir

def expr(s):
    from scl import Parser,lex
    return Parser(lex('darśaya('+s+');')).program()[0][-1][2][0]
class NewTests(unittest.TestCase):
    def test_identity(self):
        c=certify_symbolic(expr('(a+b)*(a-b)'),expr('a*a-b*b'))
        self.assertIsNotNone(c);self.assertTrue(verify_symbolic(c))
    def test_false_identity(self):self.assertIsNone(certify_symbolic(expr('a+b'),expr('a-b')))
    def test_numeric_fragment_exclusion(self):self.assertIsNone(certify_symbolic(expr('a/2'),expr('a')))
    def test_forgery(self):
        c=certify_symbolic(expr('a+0'),expr('a'));c['canonical']=[]
        self.assertFalse(verify_symbolic(c))
    def test_open_rewrite(self):
        s='niyama r prādhānya 1: x + 0 => x; mūlyam a = 4; darśaya(a+0);'
        ir=compile_source(s,rewrite_policy='symbolic');self.assertEqual(ir['rewrite_count'],1)
        self.assertTrue(verify_all_certificates(ir));self.assertTrue(verify_source_ir(s,ir))
    def test_reject_bad_rule(self):
        s='niyama r prādhānya 1: x + 0 => 99; mūlyam a = 4; darśaya(a+0);'
        self.assertEqual(compile_source(s,rewrite_policy='symbolic')['rewrite_count'],0)
    def test_confluence_empty(self):
        self.assertTrue(compile_source('darśaya(2);',rewrite_policy='symbolic-confluent')['formal']['confluence']['confluence_certified'])
    def test_confluence_single(self):
        s='niyama r prādhānya 1: x + 0 => x; darśaya(3+0);'
        self.assertTrue(compile_source(s,rewrite_policy='symbolic-confluent')['formal']['confluence']['confluence_certified'])
    def test_confluence_reject_overlap(self):
        s='niyama a prādhānya 1: x + 0 => x; niyama b prādhānya 1: x + 0 => 0; darśaya(3+0);'
        with self.assertRaises(SCLError):compile_source(s,rewrite_policy='symbolic-confluent')
    def test_ir_tamper(self):
        s='niyama r prādhānya 1: x + 0 => x; darśaya(3+0);'
        ir=compile_source(s,rewrite_policy='symbolic');ir['statements']=[]
        self.assertFalse(verify_source_ir(s,ir))
