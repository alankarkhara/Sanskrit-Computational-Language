import unittest
from copy import deepcopy
from demo_sequence import SOURCE, DOCS, POLICY
from core080.sequence104 import compile_sequence
from core080.plan_view import describe_plan

class PlanPreview(unittest.TestCase):
    def test_object_and_actor_specific_policy(self):
        a = compile_sequence(SOURCE,DOCS,"delivery","letterA")
        b = compile_sequence(SOURCE,DOCS,"delivery","letterB")
        self.assertTrue(describe_plan(a,DOCS,POLICY)["read"]["reader_object_in_read_policy"])
        self.assertFalse(describe_plan(b,DOCS,POLICY)["read"]["reader_object_in_read_policy"])
        wrong_actor = {"deliver":[["Rama","Sita","letterA"]],"read":[["Sita","letterA"]]}
        view = describe_plan(a,DOCS,wrong_actor)
        self.assertFalse(view["give"]["route_in_delivery_policy"])
        self.assertFalse(view["read"]["reader_object_in_read_policy"])

    def test_unresolved_or_altered(self):
        plan = compile_sequence(SOURCE,DOCS,"delivery","letterA")
        altered = deepcopy(plan)
        altered["read"]["object_id"]="letterB"
        for invalid in (altered,compile_sequence(SOURCE,DOCS,"delivery")):
            with self.assertRaises(ValueError):
                describe_plan(invalid,DOCS,POLICY)
