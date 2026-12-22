import unittest

from rc6.panini_inventory import ROOT, ids_from_reference, inventory


class Inventory(unittest.TestCase):
    def test_frozen_registry_classes(self):
        r = inventory(ROOT / "docs/rc5/PANINIAN_RULE_REGISTER.csv")
        self.assertEqual(r["reference_rows"], 119)
        self.assertEqual(r["classifications"]["bounded_direct_operation"], 20)
        self.assertEqual(sum(r["classifications"].values()), 119)

    def test_hypothetical_reference_is_not_encoded_coverage(self):
        ids = ids_from_reference("PS_1,1.1 PS_1,1.11")
        r = inventory(ROOT / "docs/rc5/PANINIAN_RULE_REGISTER.csv", ids)
        self.assertEqual(r["edition_ids"], 2)
        self.assertEqual(r["reference_rows"], 119)

    def test_rejects_duplicate_reference_numbers(self):
        with self.assertRaises(ValueError):
            ids_from_reference("PS_1,1.1 PS_1,1.1")
