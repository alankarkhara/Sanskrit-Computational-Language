import unittest
from formal083 import audit
from core080.language import compile_program, parse, SclError
from core080.rules081 import compile_081
from core080.independent082 import check
from core080.rules081 import certify_081

class Formal083Tests(unittest.TestCase):
    def test_exhaustive_finite_audit(self):
        result=audit()
        self.assertEqual(result['observational_differences_high_fuel'],[])
        self.assertGreater(result['cases'],100)
        self.assertGreater(result['cases_with_rewrites'],50)
    def test_finite_fuel_is_not_preserved(self):
        result=audit()
        self.assertFalse(result['fuel_equivalence'])
    def test_reject_ambiguous_sequential_forms(self):
        for source in ('(krama) (krama)','(krama (darśaya 2)) tail','(krama (darśaya 2)'):
            with self.assertRaises(SclError):compile_program(source)
    def test_duplicate_and_missing_roles(self):
        pre='(krama (kārya f ((kartṛ Int)(karma Int)) Int (yoga kartṛ karma)) '
        for tail in ('(darśaya (āhvāna f (kartṛ 1)(kartṛ 2)))',
                     '(darśaya (āhvāna f (kartṛ 1)))'):
            with self.assertRaises(SclError):compile_program(pre+tail+')')
    def test_independent_checker_works_on_nested(self):
        source='(krama (darśaya (yoga 0 (yadi satya (guṇana 1 3) (bhāga 1 0)))))'
        self.assertTrue(check(source,certify_081(source)))
    def test_invalid_user_rewrite_is_rejected(self):
        with self.assertRaises(SclError):compile_081('(krama (darśaya 1))',{'rules':['mul-zero-left']})
if __name__=='__main__':unittest.main()
