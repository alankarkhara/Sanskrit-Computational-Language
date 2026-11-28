import unittest
from grammar.coverage065 import coverage, recognize, UnsupportedPremise
class Coverage065Tests(unittest.TestCase):
    def test_36_unique_implementations(self):
        self.assertEqual(len(coverage()),36)
    def test_each_case_positive_and_negative(self):
        for r in coverage():
            with self.subTest(r=r['id']):
                self.assertTrue(recognize(r['id'],{r['input_field']:r['positive_value']})['applicable'])
                self.assertFalse(recognize(r['id'],{r['input_field']:'__not_in_domain__'})['applicable'])
    def test_missing_feature_fails_closed(self):
        with self.assertRaises(UnsupportedPremise): recognize('1.1.1',{})
    def test_unknown_rule_fails_closed(self):
        with self.assertRaises(UnsupportedPremise): recognize('9.9.9',{'sound':'ā'})
    def test_reject_nonstring(self):
        with self.assertRaises(UnsupportedPremise): recognize('1.1.1',{'sound':3})
