import unittest
from core080.rc3 import preview_request
from demo_sequence import DOCS, SOURCE

class ConditionalPreviewTests(unittest.TestCase):
    def test_cross_actor_and_cross_document(self):
        policy = {"deliver":[["Rama","Sita","letterA"],["Sita","Rama","letterB"]],
                  "read":[["Rama","letterA"],["Sita","letterB"]]}
        for oid, expected in (("letterA",("failed","blocked")),("letterB",("completed","denied"))):
            result = preview_request(SOURCE,DOCS,"delivery",policy=policy,choice=oid)
            self.assertEqual((result["delivery"],result["read"]),expected)
            self.assertEqual(result["state"],"conditional_preview")
            self.assertNotIn("receipt",result)

    def test_invalid_route(self):
        with self.assertRaises(ValueError):
            preview_request(SOURCE,DOCS,"delivery",choice="letterA",policy={"deliver":["bad"],"read":[]})

    def test_unresolved(self):
        r = preview_request(SOURCE,DOCS,"delivery",policy={"deliver":[],"read":[]})
        self.assertEqual(r,{"state":"clarifying","candidates":sorted(DOCS)})
