import itertools
import unittest
from demo_rc3 import example, verify
from core080.transfer103 import review, execute
from core080.grounded089 import Ed25519PrivateKey, pubkey, sign


class TransferTests(unittest.TestCase):
    def test_orders_and_roles(self):
        for giver, recipient, words in [
            ("Rama", "Sita", ["rāmaḥ", "sītāyai", "patraṃ"]),
            ("Sita", "Rama", ["sītā", "rāmāya", "patram"])
        ]:
            for order in itertools.permutations(words):
                with self.subTest(order=order):
                    k, p = review(" ".join((*order, "dadāti")), {"letter":"x"}, "t")
                    self.assertEqual((k.session.contract["requester"], p["recipient"]), (giver, recipient))
                    self.assertEqual(k.session.contract["object_id"], "letter")

    def test_clarify(self):
        e = example()
        self.assertEqual(e["pending"]["candidates"], ["letterA", "letterB"])
        self.assertEqual(e["pending"]["state"], "clarifying")
        with self.assertRaises(ValueError):
            review(e["packet"]["source"], e["documents"], "demo", "letterC")
        self.assertTrue(verify(e))

    def test_invalid(self):
        for sentence in ["rāmaḥ sītā patraṃ dadāti", "rāmaḥ sītāyai dadāti",
                         "rāmaḥ sītāyai patraṃ paṭhati", "rāmaḥ rāmāya patraṃ dadāti"]:
            with self.subTest(sentence=sentence), self.assertRaises(ValueError):
                review(sentence, {"letter":"x"}, "t")

    def test_denials(self):
        for change in ["grant", "owner", "route", "content", "recipient", "reused"]:
            e = example()
            box = {}
            if change in ("owner", "grant"):
                e["approvals"][change] = ""
            elif change == "route":
                e["allowed"] = []
            elif change == "content":
                e["documents"]["letterB"] += "!"
            elif change == "recipient":
                e["packet"]["recipient"] = "Rama"
            else:
                box.update(e["mailbox"])
            before = box.copy()
            with self.subTest(change=change), self.assertRaises(ValueError):
                execute(e["packet"], e["documents"], e["approvals"], e["owner_keys"],
                        e["authority_key"], e["allowed"], box)
            self.assertEqual(box, before)

    def test_reversed_authority(self):
        _, p = review("sītā patraṃ rāmāya dadāti", {"letter":"x"}, "swap")
        rama, sita, authority = [Ed25519PrivateKey.generate() for _ in range(3)]
        args = ({"Rama":pubkey(rama), "Sita":pubkey(sita)}, pubkey(authority),
                {("Sita","Rama","letter")}, {})
        signatures = {"grant":sign(authority, ["grant",p]), "owner":sign(rama, ["owner",p])}
        with self.assertRaises(ValueError):
            execute(p, {"letter":"x"}, signatures, *args)
        signatures["owner"] = sign(sita, ["owner",p])
        self.assertEqual(execute(p, {"letter":"x"}, signatures, *args)["receipt"]["recipient"], "Rama")

    def test_receipt_replay(self):
        e = example()
        e["result"]["receipt"]["recipient"] = "Rama"
        self.assertFalse(verify(e))
