"""Round-trip RC4 active/passive role binding without inferred authority."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import unittest

from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.paragraph_rc4 import approval, execute, parse_paragraph, replay, review
from grammar.clause_tam_rc4 import analyze_clause
from grammar.voice_person_rc4 import interpret


class ParagraphVoiceBridge(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads(Path("rc4_examples/snapshot_sanskrit.json").read_text())

    def task(self, clause, form="vākyam"):
        return parse_paragraph(f'(pariccheda voice (pada s ({form} "{clause}") '
                               '(kāla "2026-12-07T18:10:00Z")))')

    def review(self, source, answers=None, form="vākyam"):
        return review(self.task(source, form), self.snapshot, answers)

    def role_tuple(self, plan):
        self.assertEqual(plan["state"], "ready")
        s, = plan["steps"]
        return tuple(s[f] for f in ("actor", "verb", "object", "recipient", "effect", "at"))

    def test_free_word_order_and_voice_share_one_plan_projection(self):
        wanted = ("Rama", "read", "book01", None, "observe", 1796667000)
        for words in (("rāmaḥ", "pustakam", "paṭhati"), ("rāmeṇa", "pustakaṃ", "paṭhyate")):
            for order in permutations(words):
                with self.subTest(order=order):
                    plan = self.review(" ".join(order))
                    self.assertEqual(self.role_tuple(plan), wanted)
                    if words[-1] == "paṭhyate":
                        a = plan["steps"][0]["linguistic"]["analysis"]
                        self.assertEqual(a["finite_verb"]["voice"], "passive")
                        self.assertEqual(a["bindings"]["kartā"]["vibhakti"], "tṛtīyā")
                        self.assertEqual(a["bindings"]["karma"]["vibhakti"], "prathamā")
                        self.assertEqual(a["bindings"]["karma"]["surface"], "pustakaṃ")

    def test_passive_location_checked_as_location_not_actor(self):
        plan = self.review("gṛhe rāmeṇa pustakaṃ paṭhyate")
        self.assertEqual(plan["steps"][0]["linguistic"]["resolved_context"], {"location": "House"})

    def test_missing_actor_asks_in_either_voice(self):
        for clause in ("pustakam paṭhati", "pustakaṃ paṭhyate"):
            with self.subTest(clause=clause):
                first = self.review(clause)
                self.assertEqual((first["state"], first["key"], first["candidates"]),
                                 ("clarifying", "step.s.clause.actor", ["Rama", "Sita"]))
                self.assertNotIn("steps", first)
                plan = self.review(clause, {"step.s.clause.actor": "Rama"})
                self.assertEqual(self.role_tuple(plan)[0], "Rama")
                info = plan["steps"][0]["linguistic"]
                self.assertNotIn("kartā", info["analysis"]["bindings"])
                self.assertEqual(info["clarified_roles"], {"actor": "Rama"})

    def test_omitted_actor_with_one_candidate_still_asks(self):
        self.snapshot["people"] = ["Rama"]
        self.snapshot["clause_context"]["people"].pop("sītā")
        self.snapshot["grants"] = [["Rama", "read", "book01", None]]
        pick = self.review("pustakaṃ paṭhyate")
        self.assertEqual((pick["state"], pick["candidates"]), ("clarifying", ["Rama"]))

    def test_omitted_recipient_is_not_inferred_from_grant_or_single_choice(self):
        p = self.review("rāmaḥ phalam ānayati")
        self.assertEqual((p["state"], p["key"], p["candidates"]),
                         ("clarifying", "step.s.clause.recipient", ["Sita"]))
        with self.assertRaisesRegex(ValueError, "candidate set"):
            self.review("rāmaḥ phalam ānayati", {"step.s.clause.recipient": "Rama"})
        p = self.review("rāmaḥ phalam ānayati", {"step.s.clause.recipient": "Sita"})
        l = p["steps"][0]["linguistic"]
        self.assertNotIn("sampradāna", l["analysis"]["bindings"])
        self.assertEqual(l["clarified_roles"], {"recipient": "Sita"})

    def test_two_unexpressed_roles_ask_sequentially(self):
        p = self.review("phalam ānayati")
        self.assertEqual(p["key"], "step.s.clause.actor")
        p = self.review("phalam ānayati", {"step.s.clause.actor": "Rama"})
        self.assertEqual(p["key"], "step.s.clause.recipient")
        p = self.review("phalam ānayati", {"step.s.clause.actor": "Rama", "step.s.clause.recipient": "Sita"})
        self.assertEqual(self.role_tuple(p)[:5], ("Rama", "bring", "fruit01", "Sita", "transfer"))

    def test_selected_send_and_give_always_ask_for_missing_recipient(self):
        self.snapshot = json.loads(Path("rc4_examples/snapshot_workflow.json").read_text())
        self.snapshot["clause_context"]["predicates"]["dadāti"] = "send"
        for clause, form in (("rāmaḥ patram dadāti", "vākyam"),
                             ("rāmaḥ patram preṣayati", "vākyam"),
                             ("rāmaḥ patram preṣayatu", "ājñā")):
            with self.subTest(clause=clause):
                self.assertEqual(self.review(clause, form=form)["key"], "step.s.clause.recipient")
                result = self.review(clause, {"step.s.clause.recipient": "Sita"}, form=form)
                self.assertEqual(self.role_tuple(result)[:5], ("Rama", "send", "doc01", "Sita", "share"))

    def test_scope_cannot_supply_unexpressed_actor_without_confirmation(self):
        task = parse_paragraph('(pariccheda voice '
                               '(vyāpti only (lakṣya (sūcī s)) (kartā Rama)) '
                               '(pada s (vākyam "pustakaṃ paṭhyate") (kāla "2026-12-07T18:10:00Z")))')
        p = review(task, self.snapshot)
        self.assertEqual((p["state"], p["key"]), ("clarifying", "step.s.clause.actor"))

    def test_no_fallback_for_wrong_case_agreement_or_unsupported_voice(self):
        for clause in (
            "sītā pustakaṃ paṭhyate", "rāmeṇa pustake paṭhyate",
            "rāmeṇa pustakaṃ paṭhyete", "rāmeṇa pustakaṃ likhyate",
            "rāmeṇa dīpena pustakaṃ paṭhyate", "dīpena pustakaṃ paṭhyate",
            "pustakaṃ", "pustakam paṭhiṣyati",
        ):
            with self.subTest(clause=clause), self.assertRaises(ValueError):
                self.review(clause)
        with self.assertRaisesRegex(ValueError, "tense or mood"):
            self.review("rāmeṇa pustakaṃ paṭhyate", form="ājñā")

    def test_other_grammar_paths_stay_review_only(self):
        self.assertEqual(interpret("pustakaṃ paṭhyate")["executable_candidates"], [])
        with self.assertRaises(ValueError):
            analyze_clause("pustakaṃ paṭhyate")
        with self.assertRaisesRegex(ValueError, "second-person"):
            self.review("pustakam paṭhasi")

    def signatures(self, plan):
        # Deterministic public fixture keys; used only by the local simulator.
        a = Ed25519PrivateKey.from_private_bytes(b"A" * 32)
        r = Ed25519PrivateKey.from_private_bytes(b"R" * 32)
        return {"policy":sign(a,approval("policy",plan)), "actors":{"Rama":sign(r,approval("actor",plan,"Rama"))}}, {
            "Rama":pubkey(r)}, pubkey(a)

    def test_signed_replay_and_missing_grant_under_passive_workflow(self):
        task = self.task("pustakaṃ paṭhyate")
        answer = {"step.s.clause.actor": "Rama"}
        for grant in (True, False):
            with self.subTest(grant=grant):
                snapshot = deepcopy(self.snapshot)
                if not grant:
                    snapshot["grants"] = [g for g in snapshot["grants"] if g[1]!="read"]
                plan = review(task, snapshot, answer)
                proofs, keys, policy = self.signatures(plan)
                record = execute(task, snapshot, answer, proofs, keys, policy)
                self.assertTrue(replay(record, task, snapshot, answer, keys, policy))
                event, = record["events"]
                self.assertEqual(event["status"], "completed" if grant else "denied")
                self.assertEqual(event["evidence"], {"text":"Synthetic example"} if grant else None)

    def test_role_equivalence_does_not_transfer_existing_signatures(self):
        a = self.task("rāmaḥ pustakam paṭhati")
        b = self.task("rāmeṇa pustakaṃ paṭhyate")
        proofs, keys, policy = self.signatures(review(a,self.snapshot))
        with self.assertRaisesRegex(ValueError, "approval"):
            execute(b, self.snapshot, {}, proofs, keys, policy)


if __name__ == "__main__":
    unittest.main()
