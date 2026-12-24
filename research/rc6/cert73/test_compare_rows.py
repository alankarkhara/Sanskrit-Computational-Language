import unittest
from unittest.mock import patch
from compare_rows import compare

def fixture():
    return {("present", str(i)): {"group": "present", "source_row": str(i),
            "status": "exact", "candidates": ["root"]} for i in range(1613)}

class ComparisonTest(unittest.TestCase):
    def test_preserved(self):
        a = fixture()
        with patch("compare_rows.load", side_effect=[a, a]):
            self.assertEqual(compare("a", "b")["transitions"], {"exact->exact": 1613})

    def test_exact_regression(self):
        a, b = fixture(), fixture()
        b[("present", "0")]["status"] = "mismatch"
        with patch("compare_rows.load", side_effect=[a,b]), self.assertRaisesRegex(ValueError, "exact-match regression"):
            compare("a","b")

    def test_candidate_regression(self):
        a, b = fixture(), fixture()
        b[("present", "0")]["candidates"] = ["different"]
        with patch("compare_rows.load", side_effect=[a,b]), self.assertRaisesRegex(ValueError, "candidate removed"):
            compare("a","b")

    def test_denominator(self):
        a, b = fixture(), fixture()
        del b[("present", "0")]
        with patch("compare_rows.load", side_effect=[a,b]), self.assertRaisesRegex(ValueError, "denominator"):
            compare("a","b")

    def test_gap_to_mismatch_not_exact(self):
        a, b = fixture(), fixture()
        a[("present","0")].update(status="matcher_gap", candidates=[])
        b[("present","0")].update(status="mismatch")
        with patch("compare_rows.load", side_effect=[a,b]):
            self.assertEqual(compare("a","b")["transitions"]["matcher_gap->mismatch"], 1)

if __name__ == "__main__":
    unittest.main()
