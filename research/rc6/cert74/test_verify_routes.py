import unittest
from unittest.mock import patch
from verify_routes import verify

def fixture():
    old = {}
    new = {}
    for i in range(1613):
        key = ("present", str(i))
        old[key] = {"group": "present", "source_row": str(i), "status": "exact", "candidates": ["d"]}
        new[key] = dict(old[key], candidate_scope="cert73", unique_output_count=1,
                        exact_candidates=["d"], new_route_outputs=[])
    k = ("present", "0")
    old[k].update(status="matcher_gap", candidates=[])
    new[k].update(candidate_scope="vedic_lexical_or_secondary_candidate", new_route_outputs=["x"])
    return old, new

class RouteGate(unittest.TestCase):
    def evaluate(self, a, b):
        with patch("verify_routes.compare", return_value={}), patch("verify_routes.load", side_effect=[a,b]):
            return verify("before","after")

    def test_full_route_not_normative(self):
        a,b=fixture()
        result=self.evaluate(a,b)
        self.assertTrue(result["all_rows_have_outputs"])
        self.assertFalse(result["normative_certification"])
        self.assertFalse(result["production_authorization"])

    def test_no_empty_generated_output(self):
        a,b=fixture()
        b[("present","0")]["unique_output_count"]=0
        with self.assertRaisesRegex(ValueError,"empty"): self.evaluate(a,b)

    def test_reject_exact_without_trace(self):
        a,b=fixture()
        b[("present","0")]["exact_candidates"]=[]
        with self.assertRaisesRegex(ValueError,"inconsistent"): self.evaluate(a,b)

    def test_reject_expansion_outside_unmatched(self):
        a,b=fixture()
        b[("present","1")]["candidate_scope"]="edition_root_candidate"
        with self.assertRaisesRegex(ValueError,"outside"): self.evaluate(a,b)

    def test_mismatch_is_not_exact(self):
        a,b=fixture()
        b[("present","0")].update(status="mismatch", exact_candidates=[])
        self.assertEqual(self.evaluate(a,b)["exact_coverage"]["numerator"],1612)

    def test_missing_output_details(self):
        a,b=fixture()
        b[("present","0")]["new_route_outputs"]=[]
        with self.assertRaisesRegex(ValueError,"missing output"): self.evaluate(a,b)

if __name__=="__main__": unittest.main()
