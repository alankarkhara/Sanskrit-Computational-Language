import unittest
from copy import deepcopy
from demo_sequence import DOCS, POLICY, Ed25519PrivateKey, pubkey, sign
from core080.rc3 import submit, verified_report


class EnglishReview(unittest.TestCase):
    source = "Give the letter to Rama, then read it."
    answers = [("giver", "Sita"), ("document", "letterB"), ("reader", "Rama")]

    def ask(self, source=None, answers=(), docs=DOCS):
        return submit(source or self.source, docs, "delivery", language="en", answers=answers)

    def test_progress(self):
        for i, (field, rule) in enumerate(zip(("giver", "document", "reader"),
                                              ("1.4.54", "1.4.49", "1.4.54"))):
            reply = self.ask(answers=self.answers[:i])
            self.assertEqual((reply["field"], reply["sutra"], len(reply["history"])), (field, rule, i))
            self.assertNotIn("plan", reply)
        self.assertEqual(self.ask(answers=self.answers)["bindings"]["document"], "letterB")

    def test_recipient(self):
        q = self.ask("Sita gives letterA, then the recipient reads it.")
        self.assertEqual((q["field"], q["sutra"]), ("recipient", "1.4.32"))

    def test_singleton_and_explicit_pronoun(self):
        review = self.ask("Sita gives the letter to Rama and then the recipient reads it.", docs={"A":"x"})
        self.assertEqual((review["history"], review["bindings"]["document"]), ([], "A"))
        self.assertEqual(self.ask("Sita gives letterA to Rama, then she reads it.")["field"], "reader")

    def test_conflicts_and_unknowns(self):
        for request in ("Sita gives letterC to Rama, then Rama reads it.",
                        "Sita gives letterA to Rama, then Sita reads it.",
                        "Sita gives letterA to Sita, then Sita reads it.", "Delete the letter."):
            self.assertEqual(self.ask(request)["field"], "request")
        for answers in ([("document","letterA")], [("giver","Bob")]):
            self.assertEqual(self.ask(answers=answers)["field"], "giver")
        with self.assertRaises(ValueError):
            self.ask(answers=self.answers+[("reader","Rama")])

    def test_repair_and_cancel(self):
        original = "Delete the letter."
        request = "Sita gives the letter to Rama, then the recipient reads it."
        turns = [("request",request), ("document","wrong"), ("document","letterA")]
        ready = self.ask(original, turns)
        self.assertEqual(ready["state"], "pending_approval")
        self.assertEqual(ready["source"], original)
        self.assertEqual(ready["active_source"], request)
        self.assertEqual(ready["turns"], [list(t) for t in turns])
        self.assertEqual(ready["bindings"]["document"], "letterA")
        for text in ("", "x"*4097, "Delete letterB"):
            self.assertEqual(self.ask(text or " ", [("cancel","cancel")])["state"], "cancelled")

    def test_every_role_combination(self):
        from itertools import product
        for giver, recipient, reader, oid in product(("Rama","Sita"), ("Rama","Sita"),
                                                     ("Rama","Sita"), DOCS):
            answers = [("giver",giver), ("document",oid), ("recipient",recipient), ("reader",reader)]
            result = self.ask("Give the letter, then read it.", answers)
            if giver == recipient or reader != recipient:
                self.assertEqual(result["field"], "request")
                self.assertNotIn("plan", result)
            else:
                self.assertEqual(result["state"], "pending_approval")
                self.assertEqual(result["bindings"], dict(answers))
                self.assertEqual(result["plan"]["read"]["object_id"], oid)

    def test_signed_english_replay(self):
        owner, authority = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
        for oid, expected in (("letterA","completed"), ("letterB","denied")):
            answers = [("giver","unknown"), ("giver","Sita"), ("document",oid), ("reader","Rama")]
            review = self.ask(answers=answers)
            plan = review["plan"]
            signatures = dict(english_review=sign(owner,["English review",review]),
                              owner=sign(owner,["owner",plan["give"]]), grant=sign(authority,["grant",plan["give"]]),
                              sequence=sign(owner,["sequence approval",plan]), policy=sign(authority,["sequence policy",plan,POLICY]))
            context = dict(source=self.source, documents=DOCS, task_id="delivery", language="en",
                           answers=answers, policy=POLICY, owner_keys={"Sita":pubkey(owner)}, authority=pubkey(authority))
            event = submit(**context, signatures=signatures)
            self.assertEqual(verified_report(event, **context)["read"], expected)
            changed = deepcopy(event)
            changed["english_review"]["history"][0]["answer"] = "Rama"
            self.assertEqual(verified_report(changed, **context), {"verification":"failed"})
