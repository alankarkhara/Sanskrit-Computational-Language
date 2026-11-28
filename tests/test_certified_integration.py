import unittest
from scl import compile_source,run
from proof_kernel.integration import certify_local,verify_local,verify_ir_certificates,to_f0,OutsideF0

class IntegrationTests(unittest.TestCase):
    def source(self,expr):return f"niyama r prādhānya 10: x + 0 => x; darśaya({expr});"
    def test_certified_equivalent(self):
        ir=compile_source(self.source('((2 * 3) + 0)'),rewrite_policy='certified')
        self.assertEqual(ir['rewrite_count'],1)
        self.assertTrue(verify_ir_certificates(ir))
        self.assertEqual(ir['certificates'][0]['value'],6)
    def test_reject_open_terms(self):
        ir=compile_source('niyama r prādhānya 10: x + 0 => x; mūlyam a = 4; darśaya(a + 0);',rewrite_policy='certified')
        self.assertEqual(ir['rewrite_count'],0)
        self.assertTrue(verify_ir_certificates(ir))
    def test_no_zero_division_erasure(self):
        src='niyama r prādhānya 10: x * 0 => 0; darśaya((1 / 0) * 0);'
        ir=compile_source(src,rewrite_policy='certified')
        self.assertEqual(ir['rewrite_count'],0)
    def test_reject_false_rule(self):
        ir=compile_source('niyama r prādhānya 10: x + 0 => 99; darśaya(4 + 0);',rewrite_policy='certified')
        self.assertEqual(ir['rewrite_count'],0)
    def test_tamper_detected(self):
        ir=compile_source(self.source('9 + 0'),rewrite_policy='certified')
        ir['certificates'][0]['value']=100
        self.assertFalse(verify_ir_certificates(ir))
    def test_existing_example(self):
        from pathlib import Path
        ir=compile_source(Path('examples/niyama.scl').read_text(encoding='utf-8'),rewrite_policy='certified')
        self.assertTrue(verify_ir_certificates(ir))
    def test_type_mismatch(self):
        self.assertIsNone(certify_local(('literal',2),('literal',True)))
    def test_float_rejected(self):
        self.assertIsNone(certify_local(('literal',2.0),('literal',2.0)))
    def test_certificate_count(self):
        ir=compile_source(self.source('2 + 0'),rewrite_policy='certified')
        ir['rewrite_count']+=1
        self.assertFalse(verify_ir_certificates(ir))
    def test_idempotent_rewrite(self):
        ir=compile_source('niyama r prādhānya 1: x + 0 => x; darśaya(0 + 0);',rewrite_policy='certified')
        self.assertTrue(verify_ir_certificates(ir))
