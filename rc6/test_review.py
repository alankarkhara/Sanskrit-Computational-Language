import unittest
from dataclasses import replace

from rc6.review import Document, resolve, review


class DocumentReview(unittest.TestCase):
    def setUp(self):
        self.docs = [
            Document("p1", "Public clean draft", ("packet", "file"), "Tuesday", "3", ("new table",), "source:417"),
            Document("p2", "Internal annotated draft", ("packet", "file"), "Tuesday", "4", ("new table",), "source:418"),
            Document("p3", "Monday copy", ("packet",), "Monday", "2", (), "source:416"),
        ]
        self.source = "Use the packet from Tuesday for the reviewer handoff."
        self.args = dict(session="test", snapshot="snapshot-a")

    def run_review(self, source=None, docs=None):
        out = review(self.source if source is None else source, self.docs if docs is None else docs, **self.args)
        self.assertFalse(out["authorized"])
        self.assertFalse(out["executed"])
        return out

    def test_ambiguous_version_date(self):
        r = self.run_review()
        self.assertEqual(r["status"], "needs_confirmation")
        self.assertEqual([x["id"] for x in r["question"]["options"]], ["p1", "p2"])
        self.assertEqual(self.source[r["span"]["start"]:r["span"]["end"]], "packet from Tuesday")
        self.assertIsNone(r["selected"])

    def test_feature_collision(self):
        self.assertEqual(self.run_review("Please pull the packet with the new table and replace the review copy.")["status"], "needs_confirmation")

    def test_unique_version_is_not_confirmation(self):
        r = self.run_review("Please review the file version 3.")
        self.assertEqual((r["status"], r["selected"]["id"]), ("reference_candidate", "p1"))

    def test_no_evidence_match(self):
        self.assertEqual(self.run_review("Please review the file version 5.")["status"], "unverified_fallback")
        self.assertEqual(self.run_review(docs=[])["reason"], "catalog_unavailable")

    def test_no_broadening(self):
        for s in ("Use the signed packet from Tuesday.", "Use the latest packet.", "Use the packet from Tuesday morning.",
                  "Use the packet from Tuesday unless Maya sends another.", "Use the packet from Tuesday or the file version 3."):
            with self.subTest(s=s):
                self.assertEqual(self.run_review(s)["status"], "unverified_fallback")

    def test_duplicate_records_and_nonunique_labels(self):
        self.assertEqual(self.run_review(docs=self.docs + self.docs)["reason"], "catalog_unavailable")
        self.assertEqual(self.run_review(docs=[self.docs[0], replace(self.docs[1], label=self.docs[0].label)])["reason"],
                         "indistinguishable_options")

    def test_question_id_order_independent(self):
        self.assertEqual(self.run_review()["question"], self.run_review(docs=reversed(self.docs))["question"])

    def test_receipt_binds_session_snapshot_exact_source_and_catalog(self):
        question = self.run_review()["question"]
        # Mock host store only. This is not a production authentication implementation.
        trusted_store = {(self.args["session"], self.args["snapshot"], question["id"], "opaque-receipt"): "p2"}
        def lookup(receipt, session, snapshot, qid):
            return trusted_store.get((session, snapshot, qid, receipt))
        def check(source=self.source, docs=self.docs, receipt="opaque-receipt", **kw):
            r = resolve(source, docs, **{**self.args, **kw}, receipt=receipt, trusted_receipt_lookup=lookup)
            self.assertFalse(r["authorized"] or r["executed"])
            return r
        self.assertEqual(check()["selected"]["id"], "p2")
        for kwargs in (dict(source="Use the packet from Tuesday for filing."), dict(receipt=None),
                       dict(receipt="p2"), dict(session="other"), dict(snapshot="snapshot-b"),
                       dict(docs=[replace(self.docs[0], provenance="source:900"), *self.docs[1:]])):
            self.assertEqual(check(**kwargs)["status"], "needs_confirmation")

    def test_unknown_choice_cannot_resolve(self):
        r = resolve(self.source, self.docs, **self.args, receipt="r",
                    trusted_receipt_lookup=lambda *_: "p3")
        self.assertIsNone(r["selected"])


if __name__ == "__main__":
    unittest.main()
