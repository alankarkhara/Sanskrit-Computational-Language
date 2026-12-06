import json, unittest
from core080 import compile_program, execute, certify, verify, SclError

PRE='(kārya f ((kartṛ Int) (karma Int)) Int (yoga kartṛ karma))'
def prog(*forms):return '(krama '+ ' '.join(forms)+')'
class SemanticCoreTests(unittest.TestCase):
    def test_named_roles_order_invariance(self):
        a=prog(PRE,'(darśaya (āhvāna f (kartṛ 2) (karma 3)))')
        b=prog(PRE,'(darśaya (āhvāna f (karma 3) (kartṛ 2)))')
        self.assertEqual(execute(a),execute(b));self.assertEqual(execute(a),[5])
    def test_values_and_branches(self): self.assertEqual(execute(prog('(mūlya x Int 4)','(darśaya (yadi satya (yoga x 3) (bhāga 1 0)))')),[7])
    def test_local_binding(self): self.assertEqual(execute(prog('(darśaya (sthāna x 5 (guṇana x x)))')),[25])
    def test_string(self):self.assertEqual(execute(prog('(darśaya (pāṭha "scl"))')),["scl"])
    def test_forward_function(self):self.assertEqual(execute(prog('(darśaya (āhvāna f (kartṛ 2) (karma 3)))',PRE)),[5])
    def test_no_external_language_needed(self):self.assertEqual(execute(prog('(darśaya 8)')),[8])
    def test_certificate(self):
        s=prog(PRE,'(darśaya (āhvāna f (kartṛ 2) (karma 3)))')
        c=json.loads(json.dumps(certify(s),ensure_ascii=False));self.assertTrue(verify(s,c))
        c['output'][0]=900;self.assertFalse(verify(s,c));self.assertFalse(verify(s+' ',certify(s)))
    def test_rejects(self):
        fragments=[
         '(darśaya x)', '(darśaya (yoga satya 1))','(darśaya (yadi 1 2 3))',
         '(darśaya (yadi satya 1 asatya))','(darśaya (bhāga 1 0 3))',
         '(darśaya (no_such_operator 1))', '(mūlya x Bool 2)',
         '(mūlya x Int 2) (mūlya x Int 3)',
         '(kārya f ((x Int) (x Int)) Int x)',
         '(kārya f ((x Int)) Bool x)',
         '(kārya f ((x Int)) Int (āhvāna f (x x)))',
         '(kārya f ((x Int)) Int (āhvāna g (y x))) (kārya g ((y Int)) Int (āhvāna f (x y)))',
         PRE+' (darśaya (āhvāna f (kartṛ 1)))',
         PRE+' (darśaya (āhvāna f (kartṛ 1) (kartṛ 2) (karma 3)))',
         PRE+' (darśaya (āhvāna f (kartṛ satya) (karma 3)))',
         PRE+' (darśaya (āhvāna f (kartṛ 1) (extra 2) (karma 3)))',
         '(darśaya (sthāna x 1 (sthāna x 2 x)))',
        ]
        for f in fragments:
            with self.subTest(f=f),self.assertRaises(SclError): compile_program(prog(f))
    def test_runtime_errors(self):
        for x in ['(bhāga 1 0)','(bhāga 3 2)','(yoga 9223372036854775807 1)','(vyavakalana -9223372036854775808 1)']:
            with self.subTest(x=x),self.assertRaises(SclError):execute(prog('(darśaya '+x+')'))
    def test_lexer_rejects_trailing(self):
        for s in ['(krama) (krama)', '(krama (darśaya 1)', '(krama) @']:
            with self.subTest(s=s),self.assertRaises(SclError):compile_program(s)
    def test_step_budget(self):
        from core080.language import run_ir
        with self.assertRaises(SclError):run_ir(compile_program(prog('(darśaya (yoga 2 3))')),steps=1)
if __name__=='__main__':unittest.main()
