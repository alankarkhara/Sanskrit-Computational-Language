import unittest
from rc5.e23_coverage import audit,native_hint
from rc5.e2 import manifest
class TestCoverage(unittest.TestCase):
    def test_counts(self):
        r=audit();self.assertEqual(r['coverage'],{'original_partial_adapter':60,'native_rc4_guard_projection':8,'not_integrated':72});self.assertEqual(len(r['rows']),140)
    def test_native(self):
        r=audit();self.assertTrue(all(x['exact_projection_match'] for x in r['rows'] if x['coverage']=='native_rc4_guard_projection'))
    def test_no_gold(self):
        for c in manifest():self.assertEqual(native_hint(c),native_hint(dict(c,expected={})))
